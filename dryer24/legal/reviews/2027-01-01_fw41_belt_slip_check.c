#define main main_orig
#include "test_drum_start.c"
#undef main
#include "drum_ilim.h"
static int bsl; /* 거꾸로 칸에서만 벨트 미끄럼 */
static void run(float s){ for(int i=0;i<(int)(s*10);i++){ if(bsl) belt = m.o.drum_dir!=2; step(); } }
int main(void){ t=1000; int bad2=0;
  for(int al=0;al<2;al++) for(int md=0;md<3;md++){ jam=0; bsl=0; boot(); alone=al; press(); uint32_t a; int d0;
    if(md==0){ belt=0; a=on_at[0]; go(1); d0=1; go(30);} 
    else if(md==1){ bsl=1; run(290); a=on_at[1]; d0=2; }
    else { go(60); belt=0; a=t; d0=1; go(30);} 
    int n0=att, ld=dirs[att-1]; uint32_t te=t_e; bsl=0; belt=1; go(600);
    int ok = m.o.err_detail==22 && ld==d0 && att==n0 && !m.o.drum_dir && !m.o.comp && !m.ds.cnt; bad2+=!ok;
    printf("alone %d 경우 %d: E%d %.1f초 뒤, 마지막 방향 %d, 그 뒤 600초 새 기동 %d, 재시도 %d %s\n",al,md,m.o.err_detail,(te-a)/1000.,ld,att-n0,m.ds.cnt,ok?"합격":"불합격");
    /* 사람이 문 열고 닫고 다시 시작 */
    door=0; go(3); door=1; go(2); int k=att; press(); go(20); printf("   문 열고 닫고 시작 누름: 새 기동 %d 방향 %d 오류 %d/%d\n",att-k, att>k?dirs[k]:0,m.o.error,m.o.err_detail); }
  /* 시간표가 앞 미끄럼과 무관 */
  float x=drum_ilim_soft(1.7f,250),y=drum_ilim_soft(1.7f,400); printf("전류 시간표 250ms %.2f 400ms %.3f\n",x,y);
  return bad2; }
