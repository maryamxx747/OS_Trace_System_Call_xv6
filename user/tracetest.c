#include "kernel/types.h"
#include "user/user.h"

int
main(void)
{
  int status;
  if (trace(1) != 0)
    exit(1);
  int child = fork();
  if (child < 0)
    exit(1);
  if (child == 0) {
    getpid();
    if (trace(0) != 0)
      exit(1);
    getpid();
    exit(0);
  }
  if (wait(&status) != child || status != 0)
    exit(1);
  getpid();
  if (trace(0) != 0)
    exit(1);
  getpid();
  printf("tracetest complete\n");
  exit(0);
}
