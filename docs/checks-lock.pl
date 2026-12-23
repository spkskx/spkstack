use strict;
use warnings;
use Cwd qw(abs_path);
use Fcntl qw(:flock);
use POSIX qw(:signal_h :sys_wait_h setpgid strftime);

my $OUTER_RUN_VARIABLE = 'SPKSTACK_CHECKS_LOCK';
my $STOP_GRACE_SECONDS = 10;
my $KILL_GRACE_SECONDS = 5;
my $PROOF_SECONDS = 10;
my $RUN_ID_ARGUMENT = 'spkstack-checks-run=';
my $SHOW_RUN_ID = 'print "shown\n"; close(STDOUT); readline(STDIN)';
my %SIGNAL_NUMBER = (HUP => 1, INT => 2, TERM => 15);

sub refuse {
    my ($problem, $exit_code) = @_;
    print STDERR "checks-lock: $problem\n";
    exit($exit_code // 125);
}

sub pause {
    my ($seconds) = @_;
    select(undef, undef, undef, $seconds);
}

sub git_path {
    my ($flag) = @_;
    open(my $output, '-|', 'git', 'rev-parse', $flag) or refuse("cannot run git: $!");
    my $path = <$output> // '';
    close($output);
    chomp($path);
    refuse('not run: call it from inside a git checkout') unless length $path;
    return $path;
}

sub new_run_id {
    open(my $random, '<:raw', '/dev/urandom') or return undef;
    (read($random, my $bytes, 8) // 0) == 8 or return undef;
    return unpack('H*', $bytes);
}

sub run_command {
    no warnings 'exec';
    exec { $ARGV[0] } @ARGV or refuse("cannot run $ARGV[0]: $!", 127);
}

sub read_holder {
    my ($lock_path) = @_;
    open(my $file, '<', $lock_path) or return '';
    my $holder = <$file> // '';
    return $holder =~ s/\n\z// ? $holder : '';
}

sub output_within {
    my ($handle, $seconds) = @_;
    my $deadline = time + $seconds;
    my $output = '';
    binmode($handle);
    while ((my $left = $deadline - time) > 0) {
        vec(my $readable = '', fileno($handle), 1) = 1;
        last unless select($readable, undef, undef, $left) > 0;
        last unless sysread($handle, $output, 65536, length $output);
    }
    return $output;
}

sub is_ancestor_showing_run_id {
    my ($ancestor, $run_id) = @_;
    no warnings 'exec';
    my $ps = open(my $processes, '-|', 'ps', '-A', '-ww', '-o', 'pid=', '-o', 'ppid=', '-o', 'args=') or return 0;
    my $listing = output_within($processes, $PROOF_SECONDS);
    kill('KILL', $ps);
    close($processes);
    my (%parent_of, $shown);
    for my $process (split /\n/, $listing) {
        my ($pid, $parent, $arguments) = $process =~ /\A\s*(\d+)\s+(\d+)\s+(.*)/ or next;
        $parent_of{$pid} = $parent;
        $shown ||= $parent == $ancestor && $arguments =~ / \Q$RUN_ID_ARGUMENT$run_id\E\s*\z/;
    }
    return 0 unless $shown;
    my $pid = $$;
    while ($pid = delete $parent_of{$pid}) {
        return 1 if $pid == $ancestor;
    }
    return 0;
}

sub started_inside {
    my ($holder) = @_;
    return 1 if $holder eq ($ENV{$OUTER_RUN_VARIABLE} // '');
    my ($run_id, $pid) = $holder =~ /\(run ([0-9a-f]{16}), pid (\d+)\)\z/ or return 0;
    return is_ancestor_showing_run_id($pid, $run_id);
}

sub wait_for_lock {
    my ($lock, $lock_path) = @_;
    my $started = time;
    my $announced = '';
    until (flock($lock, LOCK_EX | LOCK_NB)) {
        refuse("not run: cannot lock $lock_path: $!") unless $!{EWOULDBLOCK};
        my $holder = read_holder($lock_path);
        if (length $holder && $holder ne $announced) {
            run_command() if started_inside($holder);
            print STDERR "checks-lock: waiting, held by $holder\n";
            print STDERR "checks-lock: if that run started this call and waits for it, stop this call and pass $OUTER_RUN_VARIABLE on to it\n";
            $announced = $holder;
        }
        pause(0.2);
    }
    printf STDERR "checks-lock: waited %d s, starting\n", time - $started if length $announced;
}

sub show_run_id {
    my ($run_id) = @_;
    pipe(my $holder_ended, my $holder_lives) or return;
    pipe(my $shown, my $show) or return;
    my $display = fork // return;
    if (!$display) {
        no warnings 'exec';
        setpgid(0, 0);
        open(my $discarded, '>', '/dev/null') or POSIX::_exit(1);
        POSIX::dup2(fileno($holder_ended), 0) or POSIX::_exit(1);
        POSIX::dup2(fileno($show), 1) or POSIX::_exit(1);
        POSIX::dup2(fileno($discarded), 2) or POSIX::_exit(1);
        exec { $^X } $^X, '-e', $SHOW_RUN_ID, "$RUN_ID_ARGUMENT$run_id" or POSIX::_exit(1);
    }
    close($show);
    output_within($shown, $PROOF_SECONDS);
    return ($display, $holder_lives);
}

sub group_ends_within {
    my ($group, $seconds) = @_;
    my $deadline = time + $seconds;
    while (time < $deadline) {
        waitpid($group, WNOHANG);
        return 1 unless kill(0, -$group);
        pause(0.05);
    }
    return 0;
}

sub stop_group {
    my ($group, $signal) = @_;
    kill($signal, -$group);
    return if group_ends_within($group, $STOP_GRACE_SECONDS);
    kill('KILL', -$group);
    group_ends_within($group, $KILL_GRACE_SECONDS);
}

sub stop_command_when_holder_dies {
    my ($announcements) = @_;
    my $command = <$announcements>;
    return unless defined $command;
    chomp($command);
    readline($announcements);
    stop_group($command, 'TERM');
}

refuse('usage: perl checks-lock.pl <command> [<argument>...]') unless @ARGV;

my $lock_path = abs_path(git_path('--git-common-dir')) . '/spkstack-checks.lock';
my $worktree = git_path('--show-toplevel');

$SIG{$_} = 'DEFAULT' for qw(INT TERM);
open(my $lock, '+>>', $lock_path) or refuse("not run: cannot open $lock_path: $!");
wait_for_lock($lock, $lock_path);

my $run_id = new_run_id();
my $proof = defined $run_id ? "run $run_id, " : '';
my $this_run = "$worktree since " . strftime('%Y-%m-%d %H:%M:%S', localtime) . " (${proof}pid $$)";
truncate($lock, 0);
syswrite($lock, "$this_run\n") or refuse("not run: cannot write $lock_path: $!");

my $interrupt;
my @stop_signals = grep { ($SIG{$_} // '') ne 'IGNORE' } keys %SIGNAL_NUMBER;
my $blocked = POSIX::SigSet->new(map { $SIGNAL_NUMBER{$_} } @stop_signals);
sigprocmask(SIG_BLOCK, $blocked);
$SIG{$_} = sub { $interrupt //= $_[0] } for @stop_signals;
$SIG{CHLD} = sub { };

pipe(my $announcements, my $announce) or refuse("not run: cannot open a pipe: $!");

my ($display, $holder_lives) = defined $run_id ? show_run_id($run_id) : ();

sub end_display {
    return unless $display;
    kill('KILL', $display);
    waitpid($display, 0);
    undef $display;
}

sub fork_or_drop_display {
    my $child = fork;
    return $child if defined $child;
    end_display();
    return fork // refuse("not run: cannot fork: $!");
}

my $watchdog = fork_or_drop_display();
if (!$watchdog) {
    setpgid(0, 0);
    close($announce);
    undef $holder_lives;
    stop_command_when_holder_dies($announcements);
    truncate($lock, 0);
    POSIX::_exit(0);
}
setpgid($watchdog, $watchdog);

my $command = fork_or_drop_display();
if (!$command) {
    setpgid(0, 0);
    syswrite($announce, "$$\n");
    $SIG{$_} = 'DEFAULT' for @stop_signals, 'CHLD';
    sigprocmask(SIG_UNBLOCK, $blocked);
    open(STDIN, '<', '/dev/null') if -t STDIN;
    $ENV{$OUTER_RUN_VARIABLE} = $this_run;
    run_command();
}
setpgid($command, $command);
close($announcements);
sigprocmask(SIG_UNBLOCK, $blocked);

my $status;
until (defined $status || $interrupt) {
    if (waitpid($command, WNOHANG) == $command) {
        $status = $?;
    } else {
        pause(0.1);
    }
}
stop_group($command, $interrupt) if $interrupt;

truncate($lock, 0);
kill('KILL', $watchdog);
waitpid($watchdog, 0);
end_display();

exit(128 + $SIGNAL_NUMBER{$interrupt}) if $interrupt;
exit($status & 127 ? 128 + ($status & 127) : $status >> 8);
