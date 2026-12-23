import os
import random
import re
import signal
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
SCRIPT = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else REPO / "docs" / "checks-lock.pl"
OUTER_RUN_VARIABLE = "SPKSTACK_CHECKS_LOCK"
RACE_FIXTURES = 8
ROUNDS_PER_FIXTURE = 25
WAITERS = 4

STAMPED = 'echo "$1 start $(date +%T)"; sleep "$2"; echo "$1 end $(date +%T)"'
SECTION = """
echo $$ > "$1/inside.$$"
for other in "$1"/inside.*; do
  pid=${other##*.}
  if [ "$pid" != $$ ] && kill -0 "$pid" 2>/dev/null; then echo "$$ overlaps $pid" >> "$1/overlaps"; fi
done
echo $$ >> "$1/entered"
sleep "$2"
rm "$1/inside.$$"
"""


def git(cwd, *args):
    identity = ["-c", "user.name=fixture", "-c", "user.email=fixture@example.com"]
    subprocess.run(["git", *identity, *args], cwd=cwd, check=True, capture_output=True)


class Fixture:
    def __init__(self, parent, name):
        self.root = Path(parent, name)
        self.main = self.root / "main checkout"
        self.main.mkdir(parents=True)
        git(self.main, "init", "-q")
        git(self.main, "commit", "-q", "--allow-empty", "-m", "start")
        self.linked = [self.root / "work trees" / str(number) for number in (1, 2)]
        for path in self.linked:
            git(self.main, "worktree", "add", "-q", "--detach", str(path))

    def start(self, cwd, *command, wrapper=None):
        wrapper = ["perl", str(SCRIPT)] if wrapper is None else wrapper
        return subprocess.Popen(
            [*wrapper, *map(str, command)],
            cwd=cwd,
            text=True,
            stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            start_new_session=True,
        )

    def run(self, cwd, *command):
        process = self.start(cwd, *command)
        out, err = process.communicate(timeout=60)
        return process.returncode, out, err


def alive(pid):
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    return True


def read_pids(path, count):
    deadline = time.time() + 10
    while time.time() < deadline:
        pids = [int(line) for line in path.read_text().split()] if path.exists() else []
        if len(pids) == count:
            return pids
        time.sleep(0.02)
    raise AssertionError(f"{path.name} never listed {count} processes")


def wait_until_waiting(process):
    line = process.stderr.readline()
    assert "waiting" in line, line
    return line


def show(label, text):
    for line in text.splitlines():
        print(f"    {label} | {line}")


def command_succeeds(fixture):
    code, out, _ = fixture.run(fixture.linked[0], "printf", "[%s]", "two words", "$HOME")
    show("out", out)
    assert (code, out) == (0, "[two words][$HOME]")


def exit_code_is_passed_through(fixture):
    codes = {
        "exit 7": fixture.run(fixture.linked[0], "sh", "-c", "exit 7")[0],
        "killed by SIGSEGV": fixture.run(fixture.linked[0], "sh", "-c", "kill -SEGV $$")[0],
        "no such command": fixture.run(fixture.linked[0], "no-such-command")[0],
        "exit 0 afterwards": fixture.run(fixture.linked[1], "true")[0],
    }
    print("   ", codes)
    assert list(codes.values()) == [7, 139, 127, 0]


def signal_stops_the_command(fixture):
    for name, expected in (("INT", 130), ("TERM", 143), ("HUP", 129)):
        pids_file = fixture.root / f"pids.{name}"
        script = 'sleep 60 & echo $$ > "$1.tmp"; echo $! >> "$1.tmp"; mv "$1.tmp" "$1"; wait'
        holder = fixture.start(fixture.linked[0], "sh", "-c", script, "sh", pids_file)
        pids = read_pids(pids_file, 2)
        holder.send_signal(getattr(signal, f"SIG{name}"))
        holder.communicate(timeout=20)
        survivors = [pid for pid in pids if alive(pid)]
        started = time.time()
        next_code = fixture.run(fixture.linked[1], "true")[0]
        waited = time.time() - started
        print(f"    {name}: exit {holder.returncode}, survivors {survivors}, next run {next_code} in {waited:.1f} s")
        assert (holder.returncode, survivors, next_code) == (expected, [], 0)
        assert waited < 5


def command_that_ignores_term_is_killed(fixture):
    pids_file = fixture.root / "stubborn"
    script = 'trap "" TERM; echo $$ > "$1"; while :; do sleep 1; done'
    holder = fixture.start(fixture.linked[0], "sh", "-c", script, "sh", pids_file)
    pid = read_pids(pids_file, 1)[0]
    started = time.time()
    holder.terminate()
    holder.communicate(timeout=30)
    print(f"    exit {holder.returncode} after {time.time() - started:.0f} s, command alive: {alive(pid)}")
    assert holder.returncode == 143 and not alive(pid)


def signal_stops_a_waiter(fixture):
    holder = fixture.start(fixture.linked[0], "sleep", "3")
    time.sleep(0.5)
    for name in ("INT", "TERM"):
        marker = fixture.root / "waiter-ran"
        waiter = fixture.start(fixture.linked[1], "touch", marker)
        wait_until_waiting(waiter)
        waiter.send_signal(getattr(signal, f"SIG{name}"))
        waiter.communicate(timeout=2)
        print(f"    {name}: waiter ended with {waiter.returncode}, its command ran: {marker.exists()}")
        assert waiter.returncode == -getattr(signal, f"SIG{name}") and not marker.exists()
    assert holder.wait(timeout=10) == 0


def killed_holder_is_taken_over(fixture):
    pids_file = fixture.root / "holder-command"
    script = 'echo "first start $(date +%T)"; echo $$ > "$1"; sleep 60; echo "first end"'
    holder = fixture.start(fixture.linked[0], "sh", "-c", script, "sh", pids_file)
    pid = read_pids(pids_file, 1)[0]
    probe = 'kill -0 "$3" 2>/dev/null && echo "first command still alive"; ' + STAMPED
    waiter = fixture.start(fixture.linked[1], "sh", "-c", probe, "sh", "second", "1", pid)
    message = wait_until_waiting(waiter)
    holder.kill()
    show("first", holder.communicate(timeout=20)[0] + f"killed with -9 at {time.strftime('%T')}")
    out, err = waiter.communicate(timeout=20)
    show("second", message + err + out)
    assert waiter.returncode == 0
    assert re.fullmatch(r"second start \S+\nsecond end \S+\n", out)


def two_worktrees_take_turns(fixture):
    runs = [
        fixture.start(path, "sh", "-c", STAMPED, "sh", f"worktree-{path.name}", "3") for path in fixture.linked
    ]
    results = [(path, *run.communicate(timeout=30)) for path, run in zip(fixture.linked, runs)]
    for path, out, err in results:
        show(f"worktree {path.name}", err + out)
    waiting = [result for result in results if "waiting" in result[2]]
    assert len(waiting) == 1
    second = waiting[0]
    first = next(result for result in results if result is not second)
    assert second[2].count("waiting") == 1
    since = re.search(r"held by (.+) since (\d{4}-\d\d-\d\d \d\d:\d\d:\d\d) ", second[2])
    assert since and Path(since[1]) == first[0].resolve()
    first_end = re.search(r"end (\S+)", first[1])[1]
    second_start = re.search(r"start (\S+)", second[1])[1]
    assert second_start >= first_end


def main_checkout_shares_the_lock(fixture):
    subfolder = fixture.main / "sub folder"
    subfolder.mkdir()
    for holder_path, waiter_path in ((subfolder, fixture.linked[0]), (fixture.linked[0], subfolder)):
        holder = fixture.start(holder_path, "sleep", "2")
        time.sleep(0.7)
        waiter = fixture.start(waiter_path, "true")
        message = wait_until_waiting(waiter)
        show("waiter", message)
        expected = fixture.main if holder_path == subfolder else holder_path
        assert f"held by {expected.resolve()} since" in message
        assert holder.wait(timeout=10) == 0
        waiter.communicate(timeout=10)
        assert waiter.returncode == 0


def nested_call_runs_at_once(fixture):
    code, out, err = fixture.run(fixture.linked[0], "perl", SCRIPT, "sh", "-c", "echo inner; exit 5")
    show("nested", err + out)
    assert (code, out, err) == (5, "inner\n", "")


def finish_or_stop(process, seconds):
    try:
        out, err = process.communicate(timeout=seconds)
    except subprocess.TimeoutExpired:
        process.terminate()
        out, err = process.communicate(timeout=20)
        show("stopped", err + out)
        raise
    return process.returncode, out, err


def nested_call_without_the_variable_runs_at_once(fixture):
    inner = ["perl", SCRIPT, "sh", "-c", "echo inner; exit 5"]
    other_repo = Fixture(fixture.root, "other repo")
    ways = {
        "variable unset": ["env", "-u", OUTER_RUN_VARIABLE, *inner],
        "environment cleared": ["env", "-i", f"PATH={os.environ['PATH']}", *inner],
        "from another worktree": [
            "sh", "-c", f'cd "$1" && shift && unset {OUTER_RUN_VARIABLE} && "$@"; exit $?', "sh", fixture.main, *inner,
        ],
        "through a run of another repo": [
            "sh", "-c", 'cd "$1" && perl "$2" sh -c \'cd "$1" && shift && "$@"; exit $?\' sh "$3" perl "$2" sh -c "$4"; exit $?',
            "sh", other_repo.main, SCRIPT, fixture.linked[0], "echo inner; exit 5",
        ],
    }
    stuck = []
    for way, command in ways.items():
        try:
            code, out, err = finish_or_stop(fixture.start(fixture.linked[0], *command), 10)
        except subprocess.TimeoutExpired:
            print(f"    {way}: still waiting after 10 s")
            stuck.append(way)
            continue
        print(f"    {way}: exit {code}, {err + out}", end="")
        assert (code, out, err) == (5, "inner\n", "")
    assert not stuck, f"waited on its own outer run: {', '.join(stuck)}"


SCRIPT_WAYS = {
    "script on stdin": 'script=$1; shift; perl - "$@" < "$script"',
    "script from a pipe on stdin": 'script=$1; shift; cat "$script" | perl - "$@"',
    "script from a pipe in /dev/fd": 'script=$1; shift; cat "$script" | perl /dev/fd/3 "$@" 3<&0 </dev/null',
}


def script_that_can_be_read_only_once_runs_the_command(fixture):
    nested = f'unset {OUTER_RUN_VARIABLE}; perl "$1" sh -c "echo nested; exit 4"; echo "nested exit $?"; exit 3'
    wrong = []
    for way, start in SCRIPT_WAYS.items():
        code, out, err = finish_or_stop(
            fixture.start(fixture.linked[0], "sh", "-c", nested, "sh", SCRIPT, wrapper=["sh", "-c", start, "sh", str(SCRIPT)]),
            10,
        )
        print(f"    {way}: exit {code}, {(err + out).splitlines()}")
        if (code, out, err) != (3, "nested\nnested exit 4\n", ""):
            wrong.append(way)
    assert not wrong, f"did not run the command under the lock: {', '.join(wrong)}"


BREAK_PROOF = r"""
package BreakProof;
use strict;
use warnings;
use Errno qw(EACCES EAGAIN EMFILE);
my ($fault, $which) = (split(/=/, $ENV{BREAK_PROOF}), 0);
delete $ENV{BREAK_PROOF};
my ($forks, $pipes) = (0, 0);
$^X = $which if $fault eq 'perl';
sub reached { open(my $file, '>>', "$INC{'BreakProof.pm'}.reached"); print $file "$fault\n"; }
no warnings 'once';
*CORE::GLOBAL::open = sub (*;$@) {
    my ($handle, $mode, @rest) = @_;
    if ($fault eq 'open' && @rest && $rest[0] eq $which) { reached(); $! = EACCES; return 0; }
    if ($fault eq 'empty' && @rest && $rest[0] eq $which) { reached(); @rest = ('/dev/null'); }
    return CORE::open($_[0], $mode, @rest);
};
*CORE::GLOBAL::fork = sub () {
    if ($fault eq 'fork' && ++$forks == $which) { reached(); $! = EAGAIN; return undef; }
    return CORE::fork();
};
*CORE::GLOBAL::pipe = sub (**) {
    if ($fault eq 'pipe' && ++$pipes == $which) { reached(); $! = EMFILE; return 0; }
    return CORE::pipe($_[0], $_[1]);
};
1;
"""
RUN_WITH_NESTED_WAITER = """
echo ran
env -u "$1" perl "$2" touch "$3.nested-ran" 2> "$3.err" &
turns=0
while [ $turns -lt 100 ] && ! grep -q "$1" "$3.err"; do sleep 0.1; turns=$((turns + 1)); done
kill $!
exit 3
"""


def run_without_a_proof_still_runs_the_command(fixture):
    (fixture.root / "BreakProof.pm").write_text(BREAK_PROOF)
    reached = fixture.root / "BreakProof.pm.reached"
    hangs = fixture.root / "hangs"
    hangs.write_text(f"#!/bin/sh\necho > '{reached}'\nexec sleep 60\n")
    hangs.chmod(0o755)
    faults = {
        "/dev/urandom cannot be opened": "open=/dev/urandom",
        "/dev/urandom gives nothing": "empty=/dev/urandom",
        "first pipe of the display fails": "pipe=2",
        "second pipe of the display fails": "pipe=3",
        "fork of the display fails": "fork=1",
        "display cannot open /dev/null": "open=/dev/null",
        "display cannot run perl": "perl=/no/such/perl",
        "display never answers": f"perl={hangs}",
        "watchdog has no process left beside the display": "fork=2",
        "command has no process left beside the display": "fork=3",
    }
    wrong = []
    for number, (what, fault) in enumerate(faults.items()):
        reached.unlink(missing_ok=True)
        files = fixture.root / str(number)
        wrapper = ["env", f"BREAK_PROOF={fault}", "perl", f"-I{fixture.root}", "-MBreakProof", str(SCRIPT)]
        run = fixture.start(
            fixture.linked[0], "sh", "-c", RUN_WITH_NESTED_WAITER, "sh", OUTER_RUN_VARIABLE, SCRIPT, files,
            wrapper=wrapper,
        )
        code, out, err = finish_or_stop(run, 40)
        message = Path(f"{files}.err")
        waited = message.exists() and "waiting, held by" in message.read_text() and OUTER_RUN_VARIABLE in message.read_text()
        skipped = Path(f"{files}.nested-ran").exists()
        happened = reached.exists() or fault == "perl=/no/such/perl"
        print(f"    {what}: exit {code}, {(err + out).splitlines()}, nested call waited with the message: {waited}")
        if (code, out, err, waited, skipped, happened) != (3, "ran\n", "", True, False, True):
            wrong.append(what)
    assert not wrong, f"did not fall back to a run without a proof: {', '.join(wrong)}"


def waiter_whose_ps_fails_or_hangs_takes_its_turn(fixture):
    for what, body in (("fails", "exit 1"), ("hangs", "exec sleep 60")):
        tools = fixture.root / what
        tools.mkdir()
        (tools / "ps").write_text(f'#!/bin/sh\necho > "{tools}/called"\n{body}\n')
        (tools / "ps").chmod(0o755)
        holder = fixture.start(fixture.linked[0], "sleep", "2")
        time.sleep(0.7)
        path = f"PATH={tools}:{os.environ['PATH']}"
        waiter = fixture.start(fixture.linked[1], "echo", "ran", wrapper=["env", path, "perl", str(SCRIPT)])
        started = time.time()
        code, out, err = finish_or_stop(waiter, 30)
        print(f"    ps {what}: exit {code} after {time.time() - started:.0f} s")
        show(what, err + out)
        assert holder.wait(timeout=10) == 0
        holder.communicate()
        assert (tools / "called").exists() and (code, out) == (0, "ran\n") and OUTER_RUN_VARIABLE in err


def children_of(pid):
    return list(map(int, subprocess.run(["pgrep", "-P", str(pid)], capture_output=True, text=True).stdout.split()))


def no_helper_outlives_the_run(fixture):
    for name in ("KILL", "TERM"):
        pids_file = fixture.root / f"command.{name}"
        holder = fixture.start(fixture.linked[0], "sh", "-c", 'echo $$ > "$1"; exec sleep 60', "sh", pids_file)
        read_pids(pids_file, 1)
        children = children_of(holder.pid)
        holder.send_signal(getattr(signal, f"SIG{name}"))
        holder.communicate(timeout=20)
        deadline = time.time() + 5
        while time.time() < deadline and any(map(alive, children)):
            time.sleep(0.05)
        survivors = [pid for pid in children if alive(pid)]
        print(f"    {name}: {len(children)} child processes, {len(survivors)} survivors")
        assert len(children) >= 2 and not survivors


def unrelated_call_waits_when_the_holder_pid_is_one_of_its_parents(fixture):
    lock = fixture.main / ".git" / "spkstack-checks.lock"
    skipped = []
    for whose, pid in (("first process", 1), ("another parent", os.getpid())):
        go, ran = fixture.root / f"go.{pid}", fixture.root / f"ran.{pid}"
        holder = fixture.start(
            fixture.linked[0], "sh", "-c", 'echo held; while [ ! -e "$1" ]; do sleep 0.05; done', "sh", go
        )
        assert holder.stdout.readline() == "held\n"
        line, replaced = re.subn(r"pid \d+\)$", f"pid {pid})", lock.read_text().rstrip("\n"))
        assert replaced == 1, line
        lock.write_text(f"{line}\n")
        other = fixture.start(fixture.linked[1], "touch", ran)
        try:
            other.wait(timeout=2)
        except subprocess.TimeoutExpired:
            pass
        ran_early = ran.exists()
        go.touch()
        assert holder.wait(timeout=20) == 0
        holder.communicate()
        _, err = other.communicate(timeout=20)
        print(f"    {whose}: ran while the lock was held: {ran_early}")
        show(whose, err)
        assert other.returncode == 0 and ran.exists()
        if ran_early or "waiting, held by" not in err:
            skipped.append(whose)
    assert not skipped, f"skipped the lock of a foreign run whose pid is its {', '.join(skipped)}"


DETACH = """
perl -MPOSIX -e 'exit if fork; POSIX::setsid(); exec @ARGV' env -u "$1" perl "$2" touch "$3/ran" 2> "$3/err"
while [ ! -e "$3/go" ]; do sleep 0.05; done
"""


def detached_call_without_the_variable_says_why_it_waits(fixture):
    run = fixture.start(
        fixture.linked[0], "sh", "-c", DETACH, "sh", OUTER_RUN_VARIABLE, SCRIPT, fixture.root
    )
    err = fixture.root / "err"
    deadline = time.time() + 5
    while time.time() < deadline and not (err.exists() and OUTER_RUN_VARIABLE in err.read_text()):
        time.sleep(0.05)
    message = err.read_text()
    ran_early = (fixture.root / "ran").exists()
    (fixture.root / "go").touch()
    assert run.wait(timeout=20) == 0
    run.communicate()
    show("detached", message)
    deadline = time.time() + 10
    while time.time() < deadline and not (fixture.root / "ran").exists():
        time.sleep(0.05)
    assert "waiting, held by" in message and OUTER_RUN_VARIABLE in message
    assert not ran_early and (fixture.root / "ran").exists()


LEFTOVER = """
echo $$ > "$1/pid"
for turn in 1 2; do
  while [ ! -e "$1/go$turn" ]; do sleep 0.05; done
  perl "$2" sh -c "$3" sh "$1/log" "leftover$turn" 2> "$1/leftover$turn.err"
done
"""
LOGGED = 'echo "$2 start" >> "$1"; sleep 1.5; echo "$2 end" >> "$1"'
LEAVE_BEHIND = """
perl -MPOSIX -e 'POSIX::setsid(); exec @ARGV' sh -c "$1" sh "$2" "$3" "$4" >/dev/null 2>&1 &
while [ ! -s "$2/pid" ]; do sleep 0.05; done
echo $$ > "$2/command"
sleep "$5"
"""


def wait_for_line(path, line):
    deadline = time.time() + 10
    while time.time() < deadline:
        if path.exists() and line in path.read_text().splitlines():
            return
        time.sleep(0.02)
    raise AssertionError(f"{path.name} never showed {line}")


def let_finish(run):
    assert run.wait(timeout=20) == 0


def kill_script(run):
    run.kill()
    run.wait(timeout=20)


def kill_script_and_children(run):
    for pid in [run.pid, *children_of(run.pid)]:
        os.kill(pid, signal.SIGKILL)
    run.wait(timeout=20)


def leftover_of_an_ended_run_takes_its_turn(fixture):
    for end, seconds in ((let_finish, "0"), (kill_script, "60"), (kill_script_and_children, "60")):
        folder = fixture.root / end.__name__
        folder.mkdir()
        log = folder / "log"
        run = fixture.start(
            fixture.linked[0], "sh", "-c", LEAVE_BEHIND, "sh", LEFTOVER, folder, SCRIPT, LOGGED, seconds
        )
        read_pids(folder / "command", 1)
        end(run)
        run.communicate()
        (folder / "go1").touch()
        wait_for_line(log, "leftover1 start")
        other = fixture.start(fixture.linked[1], "sh", "-c", LOGGED, "sh", log, "other")
        wait_for_line(log, "other start")
        (folder / "go2").touch()
        other.communicate(timeout=20)
        wait_for_line(log, "leftover2 end")
        order = log.read_text().splitlines()
        print(f"    {end.__name__}: {', '.join(order)}")
        assert order == [f"{name} {edge}" for name in ("leftover1", "other", "leftover2") for edge in ("start", "end")]


def daemon_left_behind_does_not_hold(fixture):
    pids_file = fixture.root / "daemon"
    script = 'sleep 30 >/dev/null 2>&1 & echo $! > "$1"'
    assert fixture.run(fixture.linked[0], "sh", "-c", script, "sh", pids_file)[0] == 0
    daemon = read_pids(pids_file, 1)[0]
    daemon_alive = alive(daemon)
    started = time.time()
    code = fixture.run(fixture.linked[1], "true")[0]
    waited = time.time() - started
    if alive(daemon):
        os.kill(daemon, signal.SIGKILL)
    print(f"    daemon alive: {daemon_alive}, next run exit {code} in {waited:.1f} s")
    assert daemon_alive and code == 0 and waited < 5


def refuses_where_it_cannot_lock(fixture):
    marker = fixture.root / "ran-without-lock"
    outside = fixture.run(fixture.root, "touch", marker)
    lock = fixture.main / ".git" / "spkstack-checks.lock"
    lock.touch()
    lock.chmod(0o400)
    read_only = fixture.run(fixture.main, "touch", marker)
    lock.chmod(0o600)
    show("outside git", outside[2])
    show("read-only", read_only[2])
    assert (outside[0], read_only[0], marker.exists()) == (125, 125, False)


def race(fixture, rounds, wrapper=None):
    paths = [fixture.main, *fixture.linked]
    section = fixture.root / "section"
    section.mkdir()
    for _ in range(rounds):
        holder = fixture.start(paths[0], "sh", "-c", SECTION, "sh", section, "5", wrapper=wrapper)
        waiters = [
            fixture.start(random.choice(paths), "sh", "-c", SECTION, "sh", section, "0.02", wrapper=wrapper)
            for _ in range(WAITERS)
        ]
        time.sleep(random.uniform(0, 0.3))
        random.choice([os.kill, os.killpg])(holder.pid, signal.SIGKILL)
        holder.communicate(timeout=60)
        for waiter in waiters:
            waiter.communicate(timeout=60)
            assert waiter.returncode == 0
    overlaps = section / "overlaps"
    entered = len((section / "entered").read_text().split())
    return entered, len(overlaps.read_text().splitlines()) if overlaps.exists() else 0


def waiters_never_overlap(fixture):
    fixtures = [Fixture(fixture.root, f"race {number}") for number in range(RACE_FIXTURES)]
    with ThreadPoolExecutor(RACE_FIXTURES) as pool:
        results = list(pool.map(lambda each: race(each, ROUNDS_PER_FIXTURE), fixtures))
    entered = sum(result[0] for result in results)
    overlaps = sum(result[1] for result in results)
    rounds = RACE_FIXTURES * ROUNDS_PER_FIXTURE
    print(f"    {rounds} rounds, holder or its process group killed with -9 at a random moment, {WAITERS} waiters each")
    print(f"    {entered} critical sections entered, {overlaps} overlaps")
    assert entered >= rounds * WAITERS and overlaps == 0


def race_check_sees_overlaps_without_a_lock(fixture):
    entered, overlaps = race(Fixture(fixture.root, "no lock"), 3, wrapper=["env"])
    print(f"    same race without the script: {entered} entered, {overlaps} overlaps")
    assert overlaps > 0


TESTS = [
    command_succeeds,
    exit_code_is_passed_through,
    signal_stops_the_command,
    command_that_ignores_term_is_killed,
    signal_stops_a_waiter,
    two_worktrees_take_turns,
    killed_holder_is_taken_over,
    main_checkout_shares_the_lock,
    nested_call_runs_at_once,
    nested_call_without_the_variable_runs_at_once,
    script_that_can_be_read_only_once_runs_the_command,
    run_without_a_proof_still_runs_the_command,
    waiter_whose_ps_fails_or_hangs_takes_its_turn,
    no_helper_outlives_the_run,
    unrelated_call_waits_when_the_holder_pid_is_one_of_its_parents,
    detached_call_without_the_variable_says_why_it_waits,
    leftover_of_an_ended_run_takes_its_turn,
    daemon_left_behind_does_not_hold,
    refuses_where_it_cannot_lock,
    waiters_never_overlap,
    race_check_sees_overlaps_without_a_lock,
]


def main():
    failed = 0
    with tempfile.TemporaryDirectory(prefix="checks lock ") as folder:
        for test in TESTS:
            print(test.__name__)
            try:
                test(Fixture(folder, test.__name__))
                print("  ok")
            except (AssertionError, subprocess.TimeoutExpired) as problem:
                failed += 1
                print(f"  FAILED {type(problem).__name__} {problem}")
    print(f"{len(TESTS) - failed} passed, {failed} failed, on {os.uname().sysname} {os.uname().release}")
    sys.exit(1 if failed else 0)


main()
