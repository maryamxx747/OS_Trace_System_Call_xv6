"""Run from the xv6 root under Linux with python3-pexpect installed."""
import re
import subprocess
import tempfile
from pathlib import Path

import pexpect


def check(condition, message):
    if not condition:
        raise RuntimeError(message)


def validate(output, size):
    echo, plain, boundary, invalid, missing, usage, cat = output
    pattern = r"(\d+): syscall (\w+) -> (-?\d+)\n"

    def calls(s):
        return [(int(pid), name, int(value))
                for pid, name, value in re.findall(pattern, s)]

    def clean(s):
        return re.sub(pattern, "", s).strip()

    check(clean(echo) == "hi" and plain.strip() == "hi", "echo output")
    seq = calls(echo)
    check([c[1:] for c in seq] == [('trace', 0), ('exec', 2), ('write', 2), ('write', 1)],
          "echo trace")
    seq = calls(boundary)
    parent, _, child = seq[1]
    check(child > 0 and child != parent and seq == [
        (parent, 'trace', 0), (parent, 'fork', child), (child, 'getpid', child),
        (parent, 'wait', child), (parent, 'getpid', parent)]
        and clean(boundary) == 'tracetest complete', "fork and isolation")
    seq = calls(invalid)
    pid = seq[0][0]
    check(seq == [(pid, 'trace', 0)] + [(pid, 'trace', -1), (pid, 'getpid', pid)] * 2,
          "trace state changed")
    check(clean(invalid).splitlines() == [
        f"enabled={state} trace({arg}) = -1" for state in (0, 1) for arg in (2, -1)],
        "invalid argument returns")
    check(('open', -1) in [c[1:] for c in calls(missing)]
          and clean(missing) == 'cat: cannot open nosuchfile', "failed open")
    check(usage.strip() == "usage: trace command [args...]", "usage")
    seq = [c[1:] for c in calls(cat)]
    expected = [('trace', 0), ('exec', 2), ('open', 3)]
    for offset in range(0, size, 512):
        length = min(size - offset, 512)
        expected.extend([('read', length), ('write', length)])
    check(seq == expected + [('read', 0), ('close', 0)], "README transfers")


def run(root, logs):
    commands = ['trace echo hi', 'echo hi', 'tracetest', 'tracefail',
                'trace cat nosuchfile', 'trace', 'trace cat README']
    with (logs / 'build.log').open('w') as log:
        def make(*args):
            subprocess.run(['make', *args], cwd=root, stdout=log,
                           stderr=subprocess.STDOUT, check=True)
        make('clean')
        make('-j4', 'kernel/kernel', 'fs.img')
        vm = pexpect.spawn('make', ['qemu', 'CPUS=1'], cwd=str(root),
                           encoding='utf8', timeout=60, echo=False)
        try:
            vm.expect_exact('$ ')
            (logs / 'boot.log').write_text(vm.before.replace('\r', ''))
            output = []
            for command in commands:
                vm.sendline(command)
                vm.expect_exact(command)
                vm.expect_exact('$ ')
                output.append(vm.before.replace('\r', '').lstrip('\n'))
            for i, indices in enumerate([[0, 1], [2], [3, 4, 5], [6]], 1):
                (logs / f'test{i}.log').write_text(''.join(
                    f'$ {commands[j]}\n{output[j]}' for j in indices))
            validate(output, (root / 'README').stat().st_size)
            print('PASS tests 1-4')
        finally:
            vm.send('\x01x')
            vm.expect(pexpect.EOF)
            vm.close()
            make('clean')


if __name__ == '__main__':
    logs = Path('logs')
    logs.mkdir(exist_ok=True)
    # Isolate make clean and normalize Windows checkout line endings.
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        for source in [Path('Makefile'), Path('README'), Path('mkfs/mkfs.c'),
                       *Path('kernel').glob('*'), *Path('user').glob('*')]:
            if source.suffix in {'.o', '.asm', '.sym', '.d'} or source.name == 'usys.S':
                continue
            if source.is_file() and (source.suffix or not source.parent.parts):
                (root / source).parent.mkdir(exist_ok=True)
                (root / source).write_bytes(source.read_bytes().replace(b'\r\n', b'\n'))
        run(root, logs)
