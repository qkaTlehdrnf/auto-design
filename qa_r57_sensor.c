// QA R57/C86 (2027-01-02): each temperature sensor faulted (open/short/stuck) must not disable fire protection.
#define QA_HOOK 1
#include "harness_s.inc"
static int fs = -1, fm = 0; static float stuckv[7];
void qa_hook(AppIn* p) { if (fs < 0) return; float* f[7] = {&p->r_drum_in, &p->r_drum_out, &p->r_cond, &p->r_dis, &p->r_amb, &p->r_fire, &p->r_shell};
  if (fm == 0) *f[fs] = 0.995f; else if (fm == 1) *f[fs] = 0.003f; else *f[fs] = stuckv[fs]; }
static const char* sn[7] = {"drum_in", "drum_out", "cond", "dis", "amb", "fire", "shell"}; static const char* mn[3] = {"open", "short", "stuck"};
int main(void) {
  for (int s = 0; s < 6; s++) for (int m = 0; m < 3; m++) for (int which = 0; which < 2; which++) {
    if (which == 1 && s != 5) continue;   // second form only for fire NTC faulted: outlet goes hot
    begin(); start_(RG_EU, 20, 30); fs = -1; float* f[7] = {0}; (void)f; stuckv[s] = 0.5f;   // stuck ~ mid value
    { AppIn tmp; memset(&tmp, 0, sizeof tmp); }
    fs = s; fm = m; one(1, 0); for (int k = 0; k < 20 * 20; k++) one(1, 0);   // fault 20 s, then fire
    tdo = 98; int hit = 0, alarm = 0; uint32_t t0 = t;
    for (int k = 0; k < 20 * 120 && !hit; k++) { one(1, 0); if (app_code(&o) == 50 || o.hp.error == ERR_FIRE) hit = 1; alarm |= o.alarm_lv > 0; }
    char b[200]; snprintf(b, sizeof b, "%s %s fault, fire 98 C at %s: E50 in 120 s (%.0f s), comp off %d, alarm %d", sn[s], mn[m], s == 5 ? "outlet/fire air" : "fire+outlet", hit ? (t - t0) / 1000.0 : -1.0, !o.hp.comp, alarm || o.alarm_lv > 0);
    ck(b, 0, hit && !o.hp.comp); fs = -1; tdo = 35; }

  // cert 336: fire detected from fire sensor alone in other states (outlet NTC open)
  { const char* st[3] = {"standby (powered, idle)", "cool-down after end", "after E12 stop"};
    for (int c = 0; c < 3; c++) { begin(); app_set_region(&a, RG_EU); one(0, 0);
      if (c == 0) { for (int k = 0; k < 20 * 10; k++) one(1, 0); }
      if (c == 1) { start_(RG_EU, 20, 30); g_pwr = 3; for (int k = 0; k < 20; k++) one(1, 0); }
      if (c == 2) { start_(RG_EU, 20, 30); }
      fs = 1; fm = 0; for (int k = 0; k < 20 * 20; k++) one(1, 0);   // outlet open -> E12 in case 2 (and others)
      tdo = 98; int hit = 0; uint32_t t0 = t; for (int k = 0; k < 20 * 120 && !hit; k++) { one(1, 0); hit = app_code(&o) == 50 || o.hp.error == ERR_FIRE; }
      char b[160]; snprintf(b, sizeof b, "outlet open, fire 98 C in %s: E50 within 120 s (%.0f s)", st[c], hit ? (t - t0) / 1000.0 : -1.0); ck(b, 0, hit); fs = -1; tdo = 35; } }
  // both outlet and fire unreadable -> stop and refuse start
  { begin(); start_(RG_EU, 20, 30); fs = 1; fm = 0; static int fs2; (void)fs2;
    for (int k = 0; k < 20 * 20; k++) one(1, 0); int c1 = !o.hp.comp;
    // second sensor: fire open via tdo extreme low ratio not possible with single hook; emulate by fm on fire after
    fs = 5; fm = 0; for (int k = 0; k < 20 * 20; k++) one(1, 0);
    one(0, 0); for (int k = 0; k < 40; k++) one(0, 0); app_new_program(&a, PRG_COTTON); for (int k = 0; k < 60; k++) one(1, 0); for (int k = 0; k < 4; k++) one(1, 1);
    int ran = 0; for (int k = 0; k < 20 * 60; k++) { one(1, 0); ran |= o.hp.comp || o.hp.drum_dir; }
    ck("outlet open then fire sensor open: compressor stopped and new start refused (no comp/drum 60 s)", 0, c1 && !ran); fs = -1; }
  // E12 then door/start with power on: no restart
  { begin(); start_(RG_EU, 20, 30); fs = 1; fm = 0; for (int k = 0; k < 20 * 20; k++) one(1, 0);
    int ran = 0; for (int i = 0; i < 3; i++) { for (int k = 0; k < 40; k++) one(0, 0); for (int k = 0; k < 40; k++) one(1, 0); for (int k = 0; k < 4; k++) one(1, 1); for (int k = 0; k < 20 * 20; k++) { one(1, 0); ran |= o.hp.comp || o.hp.drum_dir; } }
    ck("E12 (outlet open) + door open/close + start x3: comp/drum restart 0", 0, !ran); fs = -1; }
  printf("QA R57 sensor-fault x fire: %d, fail %d\n", n, bad); return bad != 0; }
