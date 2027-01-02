// 41판 초안 37: 저장되는 E12 와 메뉴 22 온도 센서 데움 확인. 전원·모터·안전 회로 모형은 test_svcmenu.c 것
#include "svc_menu.h"
#include "app_nv.h"
static void wh(AppIn* in, SvmIn* k);
#define svm_pre(m, a, in, k, e) (wh(in, k), svm_pre(m, a, in, k, e))
#define main main_sm
#include "test_svcmenu.c"
#undef main
#undef svm_pre
static float w_off, w_hot; static int w_br, w_pick, w_rm, w_dry;   // w_off: 식은 채 화재 센서 어긋남, w_hot: 화재 센서 값을 바로 줌, w_br 1 출구 2 화재 끊김
static void wh(AppIn* in, SvmIn* k) { if (w_dry) in->moist_pct = -1.f; if (w_off) in->r_fire = inv(tamb + w_off, 0); if (w_hot) in->r_fire = inv(w_hot, 0); if (w_rm) in->r_amb = inv(tamb - 8, 0); if (w_br == 1) in->r_drum_out = .99f; if (w_br == 2) in->r_fire = .99f; k->warm_pick = (uint8_t)w_pick; w_pick = 0; }
#define V(i, o, f) {i, o, f, 12.5f, 16, 40.8f, 54.7f}
static const float OK_[7] = V(50, 44, 43), FL[7] = V(50, 44, 30), OL[7] = V(50, 30, 44), BL[7] = V(50, 30, 30), RL[7] = V(33, 25, 31), NH[7] = V(30, 29, 29), EDG[7] = V(50, 39.8f, 39.6f), EDB[7] = V(50, 44, 37.4f);
static void e12(void) { begin(RG_KR); T = OK_; safe_log.ntc_lock = 1; go(1000, 1, 0); open_close(); }
static void warm(const float* x) { T = x; if (!safe_log.ntc_lock) open_close(); go(300, 1, 1); go(200, 1, 0); for (int i = 0; i < 2400 && S.busy; i++) go(1000, 1, 0); }

static void rep_(const char* s){printf("%-52s 다음 %d 도는 것 %d 압축기 %d 결과 %d/%d E12 %d E31 %d 번호 %d 냉매점검 %d 남음 %d\n",s,S.next,S.item,o.hp.comp,S.warm,S.warm_why,safe_log.ntc_lock,hp_log.refc,app_code(&o),hp_log.refrig_res,M.g.need_refrig);}
static void e31(int n12){begin(RG_KR);T=OK_;hp_log.refc=2;safe_log.ntc_lock=n12;hp_refc_fail(&a.m.c);go(2000,1,0);open_close();menu(1);rep_("  메뉴 연 뒤");go(1000,0,0);go(6000,0,1);go(500,0,0);go(1500,1,0);rep_("  문 연 채 시작 5초 뒤");}
int main(void){t=1000;rxfirst=loose=0;
printf("A. E31 만\n");e31(0);go(300,1,1);go(200,1,0);rep_("  시작");go(120000,1,0);rep_("  2분");for(int i=0;i<2400&&S.busy;i++)go(1000,1,0);rep_("  끝");
printf("B. E31 + 저장된 E12\n");e31(1);for(int j=0;j<14;j++){go(300,1,1);go(300,1,0);char b[40];sprintf(b,"  누름 %d",j+1);rep_(b);if(o.hp.comp||S.item){go(120000,1,0);rep_("    2분");for(int i=0;i<2400&&S.busy;i++)go(1000,1,0);rep_("    끝");break;}}
printf("C. E12 저장, 데움이 안 됨 (압축기·냉매 고장 꼴)\n");e12();menu(1);warm(NH);rep_("  22 끝");for(int j=0;j<12;j++){go(300,1,1);go(300,1,0);if(S.item||j==11)rep_("  다음 누름");if(S.item==22||S.item)break;}
return 0;}
