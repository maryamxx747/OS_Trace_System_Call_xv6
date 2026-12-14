# CS-333 Operating Systems: Semester Project (xv6)

**Module 01: `trace` system call**

| | |
|---|---|
| Section | <A / B / C> |
| Group ID | <e.g. Gp-A1> |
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
| **xv6 commit ID** | `<paste output of: git log -1>` |
| Host OS | Windows <10/11> with WSL2 |
| Linux distribution | Ubuntu <run: lsb_release -a> |
| RISC-V GCC | riscv64-linux-gnu-gcc 15.2.0 |
| QEMU | <run: qemu-system-riscv64 --version> |
| Git | 2.53.0 |

## 3. Build and run

```bash
git clone https://github.com/maryamxx747/OS_Trace_System_Call_xv6.git
cd OS_Trace_System_Call_xv6
make clean
make qemu CPUS=1
```

- `CPUS=1` is used for all tests so that trace lines from different processes do not interleave.
- To exit QEMU, press **Ctrl-a**, then **x**.
- Run `make clean` before packaging. The submitted source builds cleanly from a fresh clone.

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
| `Makefile` | Added `_trace` and `_tracetest` to `UPROGS` |

## 6. Usage

Trace a command:
```
$ trace echo hi
```

Example output (PIDs vary from run to run):
```
3: syscall trace -> 0
3: syscall exec -> 2
3: syscall write -> 1
hi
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

Expected and actual output for each test, with analysis, is in the PDF report. Logs are in `<logs/ folder, if you add one>`.

## 8. Known behaviour and limitations

- Turning tracing **on** prints `trace -> 0` for the trace call itself. Turning it **off** prints nothing for that call, because tracing is already off when the line would be printed.
- `exit` never prints a line, because it never returns.
- Only the return value is printed, not the arguments.
- Trace output goes to the console, so it is mixed with the program's own output and adds delay.
- With more than one CPU, trace lines from different processes can interleave.
- No locking is needed for `traced`, because only the owning process reads and writes it.

## 9. Contributions

| Member | Implementation | Testing | Analysis | Documentation |
|---|---|---|---|---|
| Arham Fatima |  |  |  |  |
| Zainab Hashmi |  |  |  |  |
| Maryam Nor Hassan | Repository setup, kernel part (syscall number, `struct proc` flag, `sys_trace`, dispatch hook, `fork` inheritance) | Test 1 | Dispatch path | Design, changed files and functions |

## 10. References and AI-use declaration

**References**
- xv6-riscv source: https://github.com/mit-pdos/xv6-riscv
- xv6 book: https://github.com/mit-pdos/xv6-riscv-book

