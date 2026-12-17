# CS-333 Operating Systems: Semester Project (xv6)

**Module 01: `trace` system call**

| | |
|---|---|
| Section | B |
| Group ID | Gp-B14 |
| Module | 01 (trace system call) |
| Course | CS-333 Operating Systems, Fall 2026, BSCS-14 |
| Instructor | Engr Taufique-ur-Rehman |

## Group members

| Name | CMS ID |
|---|---|
| Arham Fatima | 524569 |
| Zainab Hashmi | 501868 |
| Maryam Nor Hassan | 534344 |

## 1. Overview

This project adds a per-process system call tracer to xv6-RISC-V, similar in spirit to Linux's `strace`. When tracing is enabled for a process, the kernel prints one line for every system call that process makes, showing the **PID**, the **system call name** and the **return value**. Tracing is **off by default**.

## 2. Environment

| Item | Value |
|---|---|
| xv6 source | https://github.com/mit-pdos/xv6-riscv |
| **xv6 commit ID** | ` fa2ddcb7ca87a77af579380a6eafd5aff163b44f` |
| Host OS | Windows with WSL2 |
| Linux distribution | Ubuntu 26.04.1 |
| RISC-V GCC | riscv64-linux-gnu-gcc 15.2.0 |
| QEMU | 10.2.1 |


## 3. Build and run

```bash
cd Gp-B14_Module01_Trace  # after extracting the submission ZIP
make clean
make qemu CPUS=1
```

- `CPUS=1` is used for all tests to reduce scheduling variation.
- To exit QEMU, press **Ctrl-a**, then **x**.
- Run `make clean` before packaging. The submitted source builds cleanly from the submission archive.

## 4. Design

- `trace(1)` enables tracing for the calling process; `trace(0)` disables it.
- Any other argument returns `-1` and leaves the setting unchanged.
- Tracing is **off by default** (the flag is set to 0 in `allocproc()` and reset in `freeproc()`).
- A child process **inherits** the flag from its parent on `fork()`. The flag is kept across `exec()`. This is what makes `trace <cmd>` useful, because the shell-style command runs the target program with tracing already on.
- The flag is stored in `struct proc`, so each process has its own setting (per-process isolation). Tracing one process does not affect any other.
- The trace line is printed in `syscall()` **after** the handler returns, because the return value only exists at that point.
- Output format: `<pid>: syscall <name> -> <return value>`

## 5. Files changed

### Kernel

| File | Change |
|---|---|
| `kernel/syscall.h` | Added `SYS_trace` |
| `kernel/proc.h` | Added `int traced;` to `struct proc` |
| `kernel/proc.c` | `allocproc()` and `freeproc()` reset `traced` to 0; `fork()` copies it to the child |
| `kernel/sysproc.c` | Added `sys_trace()` |
| `kernel/syscall.c` | Declared `sys_trace`, added it to `syscalls[]`, added `syscall_names[]`, added the trace print in `syscall()` |

### User space

| File | Change |
|---|---|
| `user/user.h` | Declared `int trace(int);` |
| `user/usys.pl` | Added `entry("trace");` |
| `user/trace.c` | New command: `trace <cmd> [args]` |
| `user/tracetest.c` | New test program |
| `Makefile` | Added `_trace` and `_tracetest` plus `_tracefail` to `UPROGS` |

## 6. Usage

Run `tracefail` inside xv6 for the invalid argument probes (user/tracefail.c).

Trace a command:
```
$ trace echo hi
```

Example output (PIDs vary from run to run):
```
3: syscall trace -> 0
3: syscall exec -> 2
hi3: syscall write -> 2

3: syscall write -> 1
```

Run the test program:
```
$ tracetest
```

Running `trace` with no command prints a usage message.

## 7. Tests

| # | Test | What it checks |
|---|---|---|
| 1 | Normal operation: `trace echo hi`, then `echo hi` alone | Trace lines appear when on; none when off (default) |
| 2 | Boundary: `tracetest` | On/off switching, child inheritance, isolation from other processes |
| 3 | Invalid input and failure: `trace(2)`, `trace(-1)`, `trace cat nosuchfile`, `trace` with no argument | Returns `-1`, failed `open` traced as `-1`, usage message |
| 4 | Two syscalls: `trace cat README` | `open`, `read`, `write` and `close` lines appear |

Run python3 test_trace.py in Linux with python3-pexpect, make, native GCC, Perl, bc, RISC-V GCC and QEMU installed. It builds a temporary source copy, runs seven commands, checks the console output and runs make clean. The logs directory contains build.log, boot.log and test1.log through test4.log. Rebuild the report after any changes to the tested code.

| Test | Observed | Result |
|---|---|---|
| 1 | Two writes (2 and 1 bytes), then plain hi without traces | PASS |
| 2 | Child inherited tracing, disabling it left parent tracing active | PASS |
| 3 | Four rejections, two visible probes, open returned -1 and usage appeared | PASS |
| 4 | 2441 bytes read and written, EOF and successful close | PASS |

## 8. Known behaviour and limitations


- Turning tracing **on** prints `trace -> 0` for the trace call itself. Turning it **off** prints nothing for that call, because tracing is already off when the line would be printed.
- `exit` never prints a line, because it never returns.
- Only the return value is printed, not the arguments.
- Trace output goes to the console, so it is mixed with the program's own output and adds delay.
- With more than one CPU, trace lines from different processes can interleave.
- No locking is needed for `traced`, because only the owning process reads and writes it.

## 9. Contributions

| Member | Role and evidence |
|---|---|
| Maryam Nor Hassan | Repository setup, kernel design, Test 1 and dispatch analysis per original README |
| Arham Fatima | Individual work unspecified in supplied checkout |
| Zainab Hashmi (zainab-hashmii) | Member 3, failure tests, log collection, results, limitations, report and packaging with Codex |

## 10. References and AI-use declaration

OpenAI Codex generated the missing kernel and user-space trace implementation from the README, wrote tests and automation, ran QEMU, analyzed the logs and assembled the report and archive. Results apply to this local version. The original checkout at 93511aa contained the design but no tracer.

- https://github.com/mit-pdos/xv6-riscv
- https://github.com/mit-pdos/xv6-riscv-book
