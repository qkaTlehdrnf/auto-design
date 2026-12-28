#include "rl78_boot.h"
void rl78_boot(App* a, AppNv* nv, const NvIo* io, uint32_t unit, uint8_t program, uint8_t region) {
  anv_boot(nv, io, unit);
  app_init(a, program);
  app_set_nv(nv);
  app_set_region(a, region);
}
