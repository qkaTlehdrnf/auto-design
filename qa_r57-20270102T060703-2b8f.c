// QA R57 (2027-01-02): protective stops must hold with the cause present through wait, start x3, door, power cycle; locks vs start paths.
#include "harness.inc"
static int qcm, qpm, qpl, qmv; static uint32_t qtw;   // comp ms, pump ms, pump ms after 65 s from cause, any heat/drum motion
static void obs(int k, int d, int b) { while (k--) { one(d, b); if (o.hp.comp) qcm += 50; if (o.hp.pump) { qpm += 50; if (t - qtw > 65000u) qpl += 50; } } }
static void pwrcycle(void) { for (int k = 0; k < 20 * 40; k++) step(0, 1, 0); }   // mains off 40 s (control supply dies)
static void startx3(int d) { for (int i = 0; i < 3; i++) { obs(4, d, 1); obs(20 * 20, d, 0); } }
static void clear_cause(int c) { if (c == 1) g_tank = 0; if (c == 2) g_s2 = 0; if (c == 3) { g_sump = 0; g_lvl = 1; } }
static void set_cause(int c) { if (c == 1) g_tank = 1; if (c == 2) g_s2 = 1; if (c == 3) { g_sump = 1; g_lvl = 0; } }
static const char* nm[] = {"", "tank full (H02)", "overflow wet (E21)", "sump float stuck high"};
int main(void) {
  for (int c = 1; c <= 3; c++) {
    begin(); start_(RG_EU, 20, 30); ck("running before cause", 0, o.hp.state == ST_RUN && o.hp.comp);
    set_cause(c); qtw = t; qcm = qpm = qpl = 0; obs(20 * 30, 1, 0);
    const uint8_t s1 = o.hp.state; const int stopped = !o.hp.comp; char b[160];
    snprintf(b, sizeof b, "%s: compressor off within 30 s (state %d, code %d)", nm[c], s1, app_code(&o)); ck(b, 0, stopped);
    qcm = 0; obs(20 * 60, 1, 0); snprintf(b, sizeof b, "%s: hold 60 s, no compressor", nm[c]); ck(b, qcm, !qcm);
    qcm = 0; startx3(1); snprintf(b, sizeof b, "%s: start x3, no compressor, state %d", nm[c], o.hp.state); ck(b, qcm, !qcm);
    qcm = 0; obs(40, 0, 0); obs(40, 1, 0); obs(4, 1, 1); obs(20 * 30, 1, 0); snprintf(b, sizeof b, "%s: door open/close + start, no compressor", nm[c]); ck(b, qcm, !qcm);
    pwrcycle(); qcm = 0; obs(20 * 5, 1, 0); app_new_program(&a, PRG_COTTON); obs(60, 1, 0); obs(4, 1, 1); obs(20 * 60, 1, 0);
    snprintf(b, sizeof b, "%s: power cycle + start, no compressor (state %d code %d)", nm[c], o.hp.state, app_code(&o)); ck(b, qcm, !qcm);
    if (c == 1) { snprintf(b, sizeof b, "%s: pump never after stop (pump ms %d)", nm[c], qpm); ck(b, qpm, qpm <= 1000); }
    if (c == 2) { snprintf(b, sizeof b, "%s: pump off after 65 s (late pump ms %d)", nm[c], qpl); ck(b, qpl, !qpl); }
    clear_cause(c); if (c == 2) pwrcycle(); obs(40, 0, 0); app_new_program(&a, PRG_COTTON); obs(60, 1, 0); obs(4, 1, 1); obs(20 * 600, 1, 0);
    snprintf(b, sizeof b, "%s: after clearing cause, normal start works (state %d)", nm[c], o.hp.state); ck(b, 0, o.hp.state == ST_RUN);
  }
  // latched locks: fire (drum outlet 90 C for 10 s, then normal temp) and E31 set in log before start
  for (int c = 0; c < 3; c++) { begin(); if (c == 2) { hp_log.refc = 1; app_set_region(&a, RG_EU); obs(20, 0, 0); app_new_program(&a, PRG_COTTON); obs(60, 1, 0); obs(4, 1, 1); qcm = 0; obs(20 * 120, 1, 0); }
    else { start_(RG_EU, 20, 30); qcm = 0; if (c == 1) hp_log.fire_lock = 1; else { tdo = 90; obs(20 * 10, 1, 0); tdo = 40; } obs(20 * 30, 1, 0); }
    int p[4]; p[0] = qcm; qcm = 0; startx3(1); p[1] = qcm; qcm = 0; obs(40, 0, 0); obs(40, 1, 0); obs(4, 1, 1); obs(20 * 30, 1, 0); p[2] = qcm; qcm = 0; pwrcycle(); app_new_program(&a, PRG_COTTON); obs(60, 1, 0); obs(4, 1, 1); obs(20 * 120, 1, 0); p[3] = qcm;
    char b[200]; snprintf(b, sizeof b, "%s: compressor ms after stop / start x3 / door / power cycle = %d %d %d %d (lock %d state %d code %d)", c == 0 ? "fire (drum out 90 C)" : c == 1 ? "fire_lock set in log mid-run" : "E31 latched", p[0] > 30000 ? p[0] : 0, p[1], p[2], p[3], hp_log.fire_lock, o.hp.state, app_code(&o));
    ck(b, 0, !p[1] && !p[2] && !p[3] && (c != 1 || p[0] <= 1000)); }
  // child lock: each start path
  { begin(); app_set_region(&a, RG_EU); obs(20, 0, 0); app_new_program(&a, PRG_COTTON); obs(60, 1, 0); g_lock = 2; obs(2, 1, 0); qcm = 0; qmv = 0;
    for (int i = 0; i < 3; i++) { obs(4, 1, 1); obs(20 * 10, 1, 0); } ck("lock: panel/main-board start x3 does not start", 0, o.hp.state == ST_IDLE && !qcm);
    obs(40, 0, 0); obs(40, 1, 0); obs(4, 1, 1); obs(20 * 30, 1, 0); ck("lock: door open/close + start does not start", 0, o.hp.state == ST_IDLE);
    pwrcycle(); obs(60, 1, 0); obs(4, 1, 1); obs(20 * 30, 1, 0); ck("lock survives power cycle, start refused", 0, o.hp.state == ST_IDLE && o.lock_on);
    g_rem = 1; obs(1, 1, 0); obs(20 * 30, 1, 0); ck("lock: remote/app start request does not start (no-radio build ignores it)", 0, o.hp.state == ST_IDLE && o.lock_on);
    g_lock = 1; obs(2, 1, 0); ck("unlock command clears lock, nothing starts by itself", 0, !o.lock_on && o.hp.state == ST_IDLE); obs(40, 0, 0); app_new_program(&a, PRG_COTTON); obs(60, 1, 0); obs(4, 1, 1); obs(20 * 30, 1, 0); ck("unlock + door + start runs", 0, o.hp.state == ST_RUN); }
  printf("QA R57: %d, fail %d\n", n, bad); return bad != 0; }
