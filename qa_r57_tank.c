#include "tank_h.inc"
static int pm_, cm_; static void ob(float s) { for (int k = 0; k < s * 20; k++) { go(.05f); pm_ += o.hp.pump; cm_ += o.hp.comp; } }
static void pressb(void) { st = 1; ob(.3f); st = 0; ob(.3f); }
static void probe(const char* nm) { char b[200]; pm_ = cm_ = 0; smp = 1; ob(60); snprintf(b, sizeof b, "R57 %s: hold 60 s with sump high: no pump/comp (pump %d comp %d, state %d code %u)", nm, pm_, cm_, o.hp.state, app_code(&o)); ck(b, !pm_ && !cm_);
  pm_ = cm_ = 0; for (int i = 0; i < 3; i++) { pressb(); ob(20); } snprintf(b, sizeof b, "R57 %s: start x3: no pump/comp (pump %d comp %d, state %d)", nm, pm_, cm_, o.hp.state); ck(b, !pm_ && !cm_);
  pm_ = cm_ = 0; D = 0; ob(2); D = 1; ob(2); pressb(); ob(30); snprintf(b, sizeof b, "R57 %s: door + start: no pump/comp (pump %d comp %d)", nm, pm_, cm_); ck(b, !pm_ && !cm_);
  power(); pm_ = cm_ = 0; smp = 1; pressb(); ob(60); snprintf(b, sizeof b, "R57 %s: power cycle + start: no pump/comp (pump %d comp %d, state %d code %u tank %d)", nm, pm_, cm_, o.hp.state, app_code(&o), o.tank); ck(b, !pm_ && !cm_);
  smp = 0; g_fix1 = -1; out_ = 1; ob(3); out_ = 0; zm = 812; f1 = 0; ob(3); pressb(); ob(60); snprintf(b, sizeof b, "R57 %s: tank emptied + reinserted + start: runs (state %d code %u)", nm, o.hp.state, app_code(&o)); ck(b, run_()); }
int main(void) {
  begin(); zm = 820; go(3); pumps(14); ck("count H02: magnet stuck low, 14 pumps -> full", o.tank == 1 || o.hp.state == ST_PAUSE_TANK); probe("count H02 (magnet stuck)");
  begin(); zm = 818.6; go(3); f1 = 3; { int k = 0; while (run_() && k < 40) { zm += 1.0; pumps(1); k++; } printf("upper hall stuck mid: stopped after %d pumps, zm %.1f\n", k, zm); } ck("upper hall stuck mid: stops before overflow (z<834.5)", !run_() && zm < 834.5); probe("upper hall stuck");
  for (double z0 = 819.0; z0 < 825.0; z0 += 1.5) { begin(); zm = 812; go(2); for (double z = 812; z < z0; z += 1) { zm = z; pumps(1); } g_fix1 = V1(zm); int k = 0; while (run_() && k < 40) { zm += 1.0; pumps(1); k++; } char b[160]; snprintf(b, sizeof b, "upper hall frozen at value from z%.1f: stopped after %d pumps at z%.1f (code %u)", z0, k, zm, app_code(&o)); ck(b, !run_() && zm < 834.5); probe("upper hall frozen"); }
  begin(); zm = 826.2; go(2); ck("normal full H02", o.hp.state == ST_PAUSE_TANK); probe("normal full");
  printf("QA R57 tank: %d, fail %d\n", n, bad); return bad != 0; }
