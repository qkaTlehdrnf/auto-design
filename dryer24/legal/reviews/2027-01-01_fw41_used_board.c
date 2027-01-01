// 법률 49절: 초안 4 의 test_lps.c main 에서 '저항으로 상태 가르기' 바로 앞에 끼워 넣고 -DHP_10KG -DLG48 -DWAITMS=2000 으로 묶음 (파일 목록은 test_all.sh 의 test_lps 줄)
#ifdef LG48
  { NvBoard b; for (int c = 0; c < 2; c++) { fresh(); go(1100, 1, 0); say("X"); go(1500, 1, 0); memset(&b, 0, sizeof b); b.region = c ? RG_NA : RG_EU; b.inv = b.region ^ 0xFF; strcpy(b.sn, "HD10OLD00001"); b.need_inv = 0xFF; nv_save(&IO, NV_BOARD, 1, &b, sizeof b); reboot(); app_set_region(&a, anv_region(&IO)); menu(1); go(1000, 0, 0); go(4000,0,0);
    printf("중고 기판 (%s, 잠금 정상) 을 230 V 영국 제품에: rg_mis %d\n", c ? "북미" : "유럽", a.rg_mis); rgp = 3; go(50, 0, 0); printf("  지역 영국 고르기: 답 %d (1 = 거절, 2 = 되물음)\n", M.rg_res); rgp = 3; rgs = 1; go(50, 0, 0); printf("  저장: 답 %d, 지역 %d\n", M.rg_res, anv_region(&IO)); go(1100,1,0); say("X"); go(1500,1,0); menu(1); go(1000,0,0); { const char* r = say("SERIAL HD10NEW00001"); printf("  일련번호 바꾸기: %s\n", r); }
     } }
  { fresh(); const int s = run_open(); printf("열림 %d초에 E31\n", s); rl = 2200; go(190000, 1, 0); int f = o.hp.aux_fan, c = o.hp.comp; uint32_t z = t; 
    #define EV(x) { if (o.hp.aux_fan != f || o.hp.comp != c) { f = o.hp.aux_fan; c = o.hp.comp; printf("  %s: %.1f초, 보조 팬 %d 압축기 %d\n", x, (t - z) / 1000., f, c); } }
    #define G(ms, d, b, x) for (int i_ = 0; i_ < (ms) / 50; i_++) { step(1, d, b); EV(x) }
    menu(1); item(SI_REFRIG_TEST); EV("메뉴") printf("  전: 팬 %d, 단계 %d, 단추 %d\n", f, M.g.level, M.p_up); G(6000, 0, 1, "검지기 확인 (문 열고 시작 5초)") printf("  쉼 %d 팬 %d\n", M.paused, o.hp.aux_fan); G(1000, 0, 0, "손 뗌") G(1000,1,0,"문 닫음") G(WAITMS, 1, 0, "문 닫고 기다림") G(300, 1, 1, "기사가 시작 누름") G(300000, 1, 0, "누른 뒤") }
  return 0;
#endif
