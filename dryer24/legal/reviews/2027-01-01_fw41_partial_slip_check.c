// 법률 61절: 벨트가 조금씩 미끄러질 때 세우기만 하는지 (41판 초안 10). 준비: sed 로 test_drum_start.c 의 w 줄을 정·역 비율로 바꾼 /tmp/tds_slip.c 를 만든 뒤 빌드
// sed 's/w = belt ? rot : 0;/w = rot * (m.o.drum_dir == 2 ? sR : sF);/; s/static int (\*jam)(void);/static float sF = 1, sR = 1; static int (*jam)(void);/' test_drum_start.c > /tmp/tds_slip.c
#define main main_orig
#include "/tmp/tds_slip.c"
#undef main
int main(void){ int b=0; t=1000; struct{float f,r;const char*n;int want;}C[]={{1,1,"정상",0},{.8f,.8f,"둘 다 80 %",22},{.7f,.7f,"둘 다 70 %",22},{1,.7f,"거꾸로만 70 %",22},{.7f,1,"정회전만 70 %",22},{.9f,.9f,"90 %",0},{.5f,.5f,"신호 절반",0}};
  for(int al=0;al<2;al++) for(int i=0;i<7;i++){ jam=0; sF=sR=1; boot(); alone=al; press(); sF=C[i].f; sR=C[i].r; go(2400); int n1=att; int ok; 
   /* 정상 차례: 1,2,1,2.. 와 칸 길이가 미끄럼 때문에 안 바뀌는지 */
   int seq=1; for(int k=0;k<att&&k<40;k++) seq&=dirs[k]==(k&1?2:1); for(int k=0;k+1<att&&k<39;k++){ const uint32_t L=off_at[k]-on_at[k]; seq&= L+400u>=(k&1?30000u:240000u) && L<=(k&1?30400u:240400u); }
   uint32_t te=t_e; go(600); ok = C[i].want? m.o.err_detail==22&&att==n1&&!m.o.drum_dir&&!m.o.comp : !m.o.err_detail; ok&=seq&&!m.ds.cnt; b+=!ok;
   printf("%s혼자 %d %-14s E%d %.0f초, 칸 %d, 차례·길이 그대로 %d, 세운 뒤 새 기동 %d, note %d %s\n",ok?"합격 ":"불합격 ",al,C[i].n,m.o.err_detail,te?(te-on_at[0])/1000.:0.,n1,seq,att-n1,m.d.note,C[i].want||1?"":""); }
  return b; }
