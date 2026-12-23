use strict;
use warnings;
use Cwd qw(abs_path);
use Fcntl qw(:flock);
use POSIX qw(:signal_h :sys_wait_h setpgid strftime);

my $OUTER_RUN_VARIABLE = 'SPKSTACK_CHECKS_LOCK';
my $STOP_GRACE_SECONDS = 10;
my $KILL_GRACE_SECONDS = 5;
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
    open(my $random, '<:raw', '/dev/urandom') or refuse("not run: cannot open /dev/urandom: $!");
    (read($random, my $bytes, 8) // 0) == 8 or refuse('not run: cannot read /dev/urandom');
    return unpack('H*', $bytes);
}

sub restart_with_run_id {
    my $run_id = new_run_id();
    exec { $^X } $^X, $0, "--run=$run_id", @ARGV or refuse("not run: cannot start $^X: $!");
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

sub is_ancestor {
    my ($ancestor) = @_;
    no warnings 'exec';
    open(my $processes, '-|', 'ps', '-A', '-o', 'pid=', '-o', 'ppid=') or return 0;
    my %parent_of = map { split } <$processes>;
    close($processes);
    my $pid = $$;
    while ($pid = delete $parent_of{$pid}) {
        return 1 if $pid == $ancestor;
    }
    return 0;
}

sub has_run_id {
    my ($pid, $run_id) = @_;
    no warnings 'exec';
    open(my $arguments, '-|', 'ps', '-ww', '-o', 'args=', '-p', $pid) or return 0;
    my $found = grep { / --run=\Q$run_id\E / } <$arguments>;
    close($arguments);
    return $found;
}

sub started_inside {
    my ($holder) = @_;
    return 1 if $holder eq ($ENV{$OUTER_RUN_VARIABLE} // '');
    my ($run_id, $pid) = $holder =~ /\(run ([0-9a-f]{16}), pid (\d+)\)\z/ or return 0;
    return is_ancestor($pid) && has_run_id($pid, $run_id);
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

my ($run_id) = ($ARGV[0] // '') =~ /\A--run=([0-9a-f]{16})\z/;
shift @ARGV if $run_id;
refuse('usage: perl checks-lock.pl <command> [<argument>...]') unless @ARGV;
restart_with_run_id() unless $run_id;

my $lock_path = abs_path(git_path('--git-common-dir')) . '/spkstack-checks.lock';
my $worktree = git_path('--show-toplevel');

$SIG{$_} = 'DEFAULT' for qw(INT TERM);
open(my $lock, '+>>', $lock_path) or refuse("not run: cannot open $lock_path: $!");
wait_for_lock($lock, $lock_path);

my $this_run = "$worktree since " . strftime('%Y-%m-%d %H:%M:%S', localtime) . " (run $run_id, pid $$)";
truncate($lock, 0);
syswrite($lock, "$this_run\n") or refuse("not run: cannot write $lock_path: $!");

my $interrupt;
my @stop_signals = grep { ($SIG{$_} // '') ne 'IGNORE' } keys %SIGNAL_NUMBER;
my $blocked = POSIX::SigSet->new(map { $SIGNAL_NUMBER{$_} } @stop_signals);
sigprocmask(SIG_BLOCK, $blocked);
$SIG{$_} = sub { $interrupt //= $_[0] } for @stop_signals;
$SIG{CHLD} = sub { };

pipe(my $announcements, my $announce) or refuse("not run: cannot open a pipe: $!");

my $watchdog = fork // refuse("not run: cannot fork: $!");
if (!$watchdog) {
    setpgid(0, 0);
    close($announce);
    stop_command_when_holder_dies($announcements);
    truncate($lock, 0);
    POSIX::_exit(0);
}
setpgid($watchdog, $watchdog);

my $command = fork // refuse("not run: cannot fork: $!");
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

exit(128 + $SIGNAL_NUMBER{$interrupt}) if $interrupt;
exit($status & 127 ? 128 + ($status & 127) : $status >> 8);
