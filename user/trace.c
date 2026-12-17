#include "kernel/types.h"
#include "user/user.h"

int
main(int argc, char **argv)
{
  if (argc < 2) {
    fprintf(2, "usage: trace command [args...]\n");
    exit(1);
  }
  if (trace(1) < 0) {
    fprintf(2, "trace: cannot enable tracing\n");
    exit(1);
  }
  exec(argv[1], argv + 1);
  trace(0);
  fprintf(2, "trace: cannot execute %s\n", argv[1]);
  exit(1);
}
