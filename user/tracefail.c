#include "kernel/types.h"
#include "user/user.h"

// The host checks which getpid probes appear in the console log.
int
main(void)
{
  int invalid[] = {2, -1};
  int results[2][2];
  int failed = 0;

  for (int enabled = 0; enabled <= 1; enabled++) {
    if (trace(enabled) != 0)
      exit(1);
    for (int i = 0; i < 2; i++) {
      results[enabled][i] = trace(invalid[i]);
      getpid();
      if (results[enabled][i] != -1)
        failed = 1;
    }
  }
  if (trace(0) != 0)
    exit(1);
  for (int enabled = 0; enabled <= 1; enabled++)
    for (int i = 0; i < 2; i++)
      printf("enabled=%d trace(%d) = %d\n", enabled, invalid[i],
             results[enabled][i]);
  exit(failed);
}
