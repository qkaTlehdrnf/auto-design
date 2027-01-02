#define QA_HOOK 1
#include "harness_s.inc"
static int fs=-1; static float fv;
void qa_hook(AppIn*p){ if(fs==1)p->r_drum_out=fv; if(fs==5)p->r_fire=fv; }
int main(void){ float V[]={.99f,.995f,1.0f,.999f,.01f,.003f,.001f,0.f};
 for(int s=1;s<6;s+=4)for(int i=0;i<8;i++)for(int w=0;w<2;w++){ begin();fs=-1;start_(RG_EU,20,30);if(w)for(int k=0;k<20*900;k++)one(1,0);fs=s;fv=V[i];int k=0;int c0=o.hp.comp,st=a.m.c.state;for(;k<20*200&&!app_code(&o)&&o.hp.error==0;k++)one(1,0);
 printf("%s %.3f w%d: comp %d st %d -> %.2f s code %d err %d comp %d dr_out %f\n",s==1?"out":"fire",fv,w,c0,st,k*.05,app_code(&o),o.hp.error,o.hp.comp,ntc_out_c(fv));}
}
