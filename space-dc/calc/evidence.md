# 궤도 데이터센터 위성: 근거 표 (2026-12-24)

**성격 구분**: `비행측정` 궤도에서 잰 값 / `비행품` 비행한 하드웨어의 제원(측정 성능 아님) / `데이터시트` / `지상시험` / `회사주장` 비행으로 확인 안 됨 / `논문추정` / `언론·2차` / `규정` / `유도` 표의 값으로 내가 계산.
**읽는 법과 한계**: 문서는 웹 페이지 추출 도구로 읽었고 PDF 원본의 표와 그림은 직접 대조하지 못했다. 그래프에만 있는 값은 없다. 상세 설계에 쓰기 전 원문 표를 다시 확인할 것. 연도는 발행 또는 해당 사건 연도이며, 페이지에서 확인하지 못했으면 "미상".

## 1. 업계 현황 (2026년 말)

| 항목 | 값 | 성격 | 연도 | 출처 URL |
|---|---|---|---|---|
| Starcloud-1 질량/궤도 | 60 kg, 495×503 km, 45.4°, 2025-11-02 발사 (H100 1개) | 언론·2차 (Gunter, CelesTrak 인용) | 2025-26 | https://spacenexus.us/orbital-data-centers/starcloud.md |
| Starcloud-1 결과 | Gemma 추론, nanoGPT 학습. 외부 검증 없음. 오류율, 가동률, 온도는 미공개 | 회사주장 | 2025 | https://www.positioniseverything.net/nvidias-h100-has-reached-orbit-what-starcloud-1-actually-proved/ |
| Starcloud-1 방열 | 방열판이 약해 H100을 정격 출력으로 돌리지 못함 | 언론 (비행 결과 보도) | 2026 | https://spectrum.ieee.org/orbital-data-center-hype |
| Starcloud-1 부품 고장 | NVIDIA A6000 1개가 발사 중 고장 | 언론 (회사 발언) | 2026 | https://techcrunch.com/2026/03/30/starcloud-raises-170-million-series-ato-build-data-centers-in-space |
| Starcloud-2 | 위성 2기, 각 8 kW, 2027 라이드셰어. 2026-10에서 연기됨. 질량 미공개 | 회사주장 | 2026 | https://techcrunch.com/2026/08/21/starcloud-raises-200-million-for-orbital-data-centers-as-launch-options-dry-up/ |
| Starcloud-3 | 200 kW, 약 3 t (약 67 W/kg), Starship 전용 | 회사주장 | 2026 | https://techcrunch.com/2026/03/30/starcloud-raises-170-million-series-ato-build-data-centers-in-space |
| Google Suncatcher 시제기 발사 | 2026-10-01 Transporter-18, 교신 확인, "정상 동작" | 회사주장 (비행 중) | 2026 | https://blog.google/innovation-and-ai/models-and-research/google-research/project-suncatcher-prototype/ |
| Suncatcher 시제기 전력/연산 | 1 kW 발전, TPU 4개 중 한 번에 1개만, 약 20분씩 가동 | 언론 (비행 운용) | 2026 | https://techcrunch.com/2026/10/30/googles-first-data-center-satellite-is-online-and-writing-poetry/ |
| Suncatcher 시제기 열 한계 | 약 15분 가동 후 냉각을 위해 정지 (발사 전 설명) | 회사주장 | 2026 | https://lightreading.com/satellite/google-sets-first-test-launch-of-suncatcher-ai-orbital-data-center |
| Suncatcher 다음 단계 | 2027년 연결된 위성 2기, 최종 81기 클러스터 | 회사주장 | 2026 | https://www.datacenterdynamics.com/en/news/googles-project-suncatcher-runs-first-workload-on-orbital-tpu-but-company-admits-space-data-centers-cost-100x-more-than-terrestrial |
| Suncatcher 클러스터 | 650 km 여명-황혼 SSO, 반경 1 km, 81기, 이웃 간격 100-200 m | 논문추정 | 2025 | https://arxiv.org/html/2511.19468v1 |
| SpaceX AI1 연산 전력 | 평균 120 kW, 최대 150 kW | 회사주장 (미비행) | 2026 | https://new.spacex.com/spacexai/starmind |
| SpaceX AI1 크기/비출력 | 날개폭 70 m, 높이 20 m, 70 kW/t | 회사주장 | 2026 | https://new.spacex.com/spacexai/starmind |
| SpaceX AI1 질량 | 공식 질량 없음. 120-150 kW ÷ 70 kW/t = 1.7-2.1 t | 유도 | 2026 | https://new.spacex.com/spacexai/starmind |
| SpaceX AI1 방열판/궤도 | 최대 110 m² 전개식 액체 방열판, 이중 펌프 루프, 약 600 km | 회사주장 | 2026 | https://www.tomshardware.com/uk/tech-industry/spacex-details-its-ai1-compute-satellite |
| SpaceX AI1 태양전지 | 150 kW | 언론 | 2026 | https://fool.com/investing/2026/12/02/what-we-now-know-about-spacex-s-space-data-centers |
| SpaceX Starmind 허가 | FCC 2026-11-25, 최대 100만 기, 500-1,002 km 6개 층. 폐기 계획은 600 km 미만만 규정 충족 | 언론 (규제 결정) | 2026 | https://fool.com/investing/2026/12/02/what-we-now-know-about-spacex-s-space-data-centers |
| NVIDIA Kyber Galaxy | Vera Rubin NVL72의 우주용. 질량과 부피가 지상 랙의 1/3 목표, 3.6 EF NVFP4 추론, 2027 비행 목표. 전력, 질량, 냉각수 온도, 선량 미공개 | 회사주장 | 2026 | https://www.allaboutcircuits.com/news/nvidia-and-spacex-launch-space-computing-platform-for-orbital-data-centers/ |
| 중국 Three-Body / ADA Space | 12기 발사(2025), 2026-02 궤도 시험 완료 보도. 성능 수치는 원문 접근 실패로 미확인 | 언론·2차 (제목만 확인) | 2025-26 | https://en.people.cn/n3/2026/0214/c90000-20426402.html |
| Axiom ODC 노드 | 첫 2개 노드 2026-01 발사 보도. 전력, 질량 미확인 | 언론·2차 (제목만 확인) | 2026 | https://www.softwareseni.com/axiom-space-orbital-data-centre-nodes-the-first-commercial-launch-in-january-2026/ |

## 2. 태양전지판

| 항목 | 값 | 성격 | 연도 | 출처 URL |
|---|---|---|---|---|
| Spectrolab XTJ Prime 효율 | 30.7 % BOL, Vmp 2.406 V, Jmp 17.5 mA/cm² | 데이터시트 | 미상 | https://www.spectrolab.com/photovoltaics/XTJ-Prime_Data_Sheet.pdf |
| XTJ Prime 온도계수 | Vmp −6.3 mV/°C, Voc −5.6 mV/°C, Jmp +5.0 µA/cm²/°C | 데이터시트 | 미상 | 위와 같음 |
| XTJ Prime 출력 온도계수 | 약 −0.23 %/°C (상대) = −6.3/2406 + 0.005/17.5 | 유도 | - | 위와 같음 |
| XTJ Prime 잔존율 (1 MeV e⁻, AIAA) | 1e14: 0.94 / 5e14: 0.88 / 1e15: 0.85 | 데이터시트 (지상 조사) | 미상 | 위와 같음 |
| XTJ Prime 셀 질량 | 50-84 mg/cm² (0.50-0.84 kg/m²) | 데이터시트 | 미상 | 위와 같음 |
| Azur 4G32 효율 (셀/CIC) | BOL 31.1/30.7 %, 5e14 29.6/29.1 %, 1e15 29.0/28.6 % | 데이터시트 | 미상 | https://www.azurspace.com/media/uploads/file_links/file/bdb_00010896-01-00_4g32-advanced_8x8_qrmHxeq.pdf |
| Azur 4G32 온도계수/질량 | Vmp −8.6 mV/°C BOL; CIC ≤140 mg/cm² (1.4 kg/m²); 흡수율 ≤0.91 | 데이터시트 | 미상 | 위와 같음 |
| 실리콘 AM0 효율 | BOL 19-20 % (지상용 PV), LEO 조사 후 PERC 10-14 % | 지상시험 / 발표자료 | 2022 | https://spw.aerospace.org/files/2022/05/2022-13_3_SLT1_R.-Cariou_CEA-LITEN_Charts.pdf |
| LEO 등가 선량 | 5e14 e/cm² (1 MeV)가 LEO 3-5년에 해당 | 논문추정 | 2026 | https://authors.library.caltech.edu/records/1gt13-w0519 |
| 실리콘 조사 열화 | 적분 EQE: p-PERC −27.5 %, n-TOPCon −33.3 % (해당 선량은 초록에 불명확) | 지상시험 | 2026 | 위와 같음 |
| 실리콘 vs III-V 잔존율 | Si 50-80 %, III-V 80-90 % (1e15) | 논문 인용 | 미상 | https://repository.tudelft.nl/file/File_3f7c8896-97ac-43e1-a48a-bfdd0fa7d694 |
| ROSA 제품군 비출력 | 3.3 kW/36 kg (92 W/kg), 5.3/42.7 (124), 12.9/160 (81), 17.6/180 (98), 28/331 (85), 37/521 (71) | 데이터시트 (W/kg는 유도) | 미상 | https://rdw.com/product-archive/power/rosa/ |
| ROSA SunStone (iROSA급) | 28 kW BOL, 331 kg, 길이 19.4 m | 데이터시트 | 미상 | 위와 같음 |
| iROSA 비행 출력 | 날개당 20+ kW (10년 보증 성격) | 회사주장 (비행품) | 미상 | 위와 같음 |
| ROSA/MegaFlex 20 kW 시험 날개 | 13.6×6.3 m (약 233 W/m² 유도); 목표 >100 W/kg EOL; 당시 대형 GEO 60 W/kg | 지상시험 / 목표 | 미상 | https://discovery.larc.nasa.gov/pdf_files/02-AdvSolrArry-CMercer-2.pdf |
| 대형 날개 강성/강도 | 전개 >0.05 Hz (목표 0.1 Hz), 전개 강도 0.005 g (목표 0.1 g), 수납 >25 Hz, 20 g | 목표/현 수준 | 미상 | 위와 같음 |
| 강성 패널 면밀도 (Rocket Lab StarRay) | 전개기구 포함 5.4-10.4 kg/m² (T-Star), 4.3-4.5 (L-Star) | 데이터시트 | 미상 | https://rocketlabusa.com/assets/Uploads/RL-SolAero-Data-Sheet-StarRay.pdf |
| StarRay 패널 출력 | 0.8×1.9 m에서 457 W = 약 300 W/m² BOL | 데이터시트 (유도) | 미상 | 위와 같음 |
| Starlink V2 mini (Optimized) | 575 kg, 약 28 kW, 약 105 m². 셀 효율 22 %, 패킹 90 %는 저자 가정 | 논문추정 | 2025 | https://arxiv.org/html/2511.19468v1 |
| Starlink V2 mini / V3 (다른 추정) | V2 mini 800 kg, 100 m², 40 kW / V3 2,000 kg, 250 m², 100 kW. 30 % 셀 가정이라 위 값과 충돌 | 논문추정 | 2026 | https://arxiv.org/pdf/2607.14172 |
| Starlink V3 공식 | 출력은 V2의 약 2배, 블랭킷 19 m×4 구간. 질량, kW, 면적은 SpaceX 미공개 | 언론·2차 | 2026 | https://cheatsheets.davidveksler.com/starlink-satellite-anatomy.html |
| 시스템 PV 비출력 범위 | 30-165 W/kg, 기본 100 W/kg | 논문추정 | 2026 | https://arxiv.org/pdf/2604.27197 |
| 아크 개시 한계 | −75 V까지 낮아질 수 있음. 55 V 초과 시스템이 지침 대상 | 규정 (NASA 핸드북) | 2024 재확인 | https://standards.nasa.gov/sites/default/files/standards/NASA/A/0/NASA-HDBK-4006A-Revalidated-01-26-2024.pdf |
| 아크 안전 전압 | 스트링 55 V 미만에서는 LEO 개시 아크 관측 없음. 75 V 초과는 셀 가장자리 완전 봉지 필요 | NASA 기술문서 | 2005 | https://ntrs.nasa.gov/api/citations/20050182910/downloads/20050182910.pdf |
| 지속 아크 조건 | 인접 셀 전위차 >40 V 이면서 전류 ≥0.5 A | NASA 기술문서 | 2005 | 위와 같음 |
| 스냅오버(누설) | Ge 코팅 블랭킷은 약 125 V, Kapton-H는 300-400 V부터 급증 | 지상시험 | 2024 재확인 | NASA-HDBK-4006A (위) |
| 극궤도 | 4006A는 위도 ±50° 이내만 다룸. 고경사 궤도는 28 V 계통도 자기폭풍 때 아크 이력. NASA-HDBK-4002 적용 | 규정 | 2024 재확인 | NASA-HDBK-4006A (위) |
| 버스 전압 | 현 수준 32-105 V, 목표 160-300 V | NASA 발표자료 | 미상 | https://discovery.larc.nasa.gov/pdf_files/02-AdvSolrArry-CMercer-2.pdf |

## 3. 방열판과 열 루프

| 항목 | 값 | 성격 | 연도 | 출처 URL |
|---|---|---|---|---|
| ISS EATCS 능력 | 70 kW (루프당 35 kW), 방열판 6장 | 비행품 (설계 능력) | 2021 게시 | https://www.nasa.gov/wp-content/uploads/2021/02/473486main_iss_atcs_overview.pdf |
| EATCS 방열판 1장 | 23.3×3.4 m, 1,122.6 kg | 비행품 | 2021 게시 | 위와 같음 |
| EATCS 면밀도/열유속 | 14.2 kg/m², 147 W/m² (투영면적 475 m²), 10.4 W/kg | 유도 | - | 위와 같음 |
| EATCS 암모니아 공급 온도 | 2.8 °C | 비행품 (운용값) | 2021 게시 | 위와 같음 |
| ISS PVR | 13.6×3.12 m, 740.7 kg, 최대 14 kW | 비행품 | 2021 게시 | 위와 같음 |
| PVR 면밀도/열유속 | 17.5 kg/m², 330 W/m² (투영), 18.9 W/kg | 유도 | - | 위와 같음 |
| ISS 방열판 미소운석 | 모든 방열판에 충돌 흔적. EATCS/PVTCS 누설을 일으킨 사례는 없음 | 비행측정 | 2026 | https://ntrs.nasa.gov/api/citations/20260002946/downloads/ICES_Paper-Radiator%20Face%20Sheet%20Draft_R11.pdf |
| 상용 전개 방열판 (Airbus DPR) | 장당 최대 2.4 kW, 4×1 m = 600 W/m² 투영 (유도). 인증 시험 단계 자료 | 데이터시트급 (2016 시험) | 2016 | https://resilience.esa.int/archives/news/new-heat-dissipater-keeps-satellites-cool-space |
| 전개 방열판 비질량 | 현 수준 ≥20 kg/kW (50 W/kg), 연구 목표 <15 kg/kW | 논문 | 미상 | https://repository.tudelft.nl/file/File_20587acc-cca7-444e-8b11-825ab72d7c5f?preview=1 |
| 면밀도 목표 | 2-4 kg/m² (NASA 원자력 전기추진 목표, 미달성) | 목표 | 2013 | https://ntrs.nasa.gov/api/citations/20130001608/downloads/20130001608.pdf |
| 궤도 DC 논문 가정 | 2-10 kg/m², 기본 5 kg/m², 12.5 kg/kW; 환경 열부하 150 W/m² | 논문추정 | 2026 | https://arxiv.org/pdf/2604.27197 |
| 궤도 DC 논문 가정 2 | 방열판 15 t/MW, 2,500 m²/MW (약 6 kg/m² 유도) | 논문추정 | 2026 | https://arxiv.org/pdf/2608.27499 |
| 낙관 시나리오 | 3.6 kg/m², 585 W/m² @25 °C / 2.4 kg/m², 830 W/m² @45 °C (양면 기준) | 논문추정 | 2026 | https://www.forethought.org/research/will-we-really-put-data-centers-in-space |
| AI1 요구 열유속 | 120 kW/110 m² = 1,091 W/m². 110 m²가 투영면적(양면 방사)이면 ε 0.9에서 약 48 °C, 면당 환경열 100 W/m²를 더하면 약 62 °C. 110 m²가 총 방사면적이면 약 109 °C가 필요 | 유도 | 2026 | https://www.tomshardware.com/uk/tech-industry/spacex-details-its-ai1-compute-satellite |
| Musk 방열 주장 | 방열 1,300 W/m², 태양전지 250 W/m². 한 면이면 약 126 °C, 양면이면 약 63 °C (환경열 제외) | 회사주장 / 온도는 유도 | 2026 | https://wccftech.com/elon-musk-defends-space-ai-satellites-asserts-they-will-emit-1300-m²-in-heat-for-rapid-cooling/ |
| H100 방열 면적 | 700 W에 60 °C에서 약 1.4 m²; 40 kW 랙에 약 80 m² | 언론 계산 | 2026 | https://spectrum.ieee.org/orbital-data-center-hype |
| AZ-93 태양 흡수율 | 0.147-0.152 → 0.149-0.159 (MISSE, 1-4년) | 비행측정 | 2016 | https://ntrs.nasa.gov/api/citations/20160011320/downloads/20160011320.pdf |
| Z-93 태양 흡수율 | 0.14 → 0.14-0.15 | 비행측정 | 2008 | https://ntrs.nasa.gov/api/citations/20080031037/downloads/20080031037.pdf |
| AZ-93 / Z-93 방사율 | 0.91로 흔히 쓰이나 읽은 문서에 없음 | unverified | - | - |
| OSR 흡수율 BOL | 0.08 (Thales CMX). EOL, 방사율은 unverified | 데이터시트 | 미상 | https://nasa.gov/smallsat-institute/sst-soa/thermal-control |
| 비행한 단상 펌프 루프 | Gemini, Skylab, Soyuz, ISS(물 4 °C, 17 °C), Tiangong; MER 최대 2,150 W | 비행품 | 2022 | https://frontiersin.org/journals/materials/articles/10.3389/fmats.2022.907858/full |
| 비행한 2상 펌프 루프 | 적용 사례가 적음. AMS-02(CO₂)가 대표 | 비행품 | 2022 | 위와 같음 |
| Galden HT55 물성 | 1,650 kg/m³, 1,240 J/kgK, 0.065 W/mK, 7.3e-4 Pa·s | 논문 | 미상 | https://repository.tudelft.nl/file/File_20587acc-cca7-444e-8b11-825ab72d7c5f?preview=1 |
| GB300 NVL72 냉각수 | 입구 최대 45 °C. 유량 25 °C 59 / 35 °C 89 / 40 °C 119 / 45 °C 177 LPM, 45 °C 압력손실 18.4 psi | 데이터시트 | 2025-26 | https://lenovopress.lenovo.com/lp2357 |
| Vera Rubin NVL72 냉각수 | 공급 17-45 °C, 액체 96 % / 공기 4 % | 데이터시트 | 2026 | https://lenovopress.lenovo.com/lp2527.pdf |
| H100/H200 온도 한계 | GPU 최대 운용 85 °C, 감속 87 °C, 정지 90 °C; HBM 감속 약 95 °C | 언론·2차 (개인 기술 글) | 2026 | https://manishklach.github.io/writings/why-hbm-thermal-throttling-is-silent.html |

## 4. 연산 탑재체와 방사선

| 항목 | 값 | 성격 | 연도 | 출처 URL |
|---|---|---|---|---|
| GB300 NVL72 전력 | TDP 132 kW, 첨두 EDPp 155-192 kW (HPE 문서 간 차이) | 데이터시트 | 미상 | https://www.hpe.com/us/en/collaterals/collateral.a50009244enw.html |
| GB300 NVL72 전력 (Lenovo) | TDP 135 kW, 첨두 155 kW | 데이터시트 | 2025-26 | https://lenovopress.lenovo.com/lp2357 |
| GB300 NVL72 만재 질량 | 약 3,300 lb = 1,497 kg (다른 HPE 문서 3,245 lb = 1,472 kg) | 데이터시트 | 미상 | https://www.hpe.com/us/en/collaterals/collateral.a50009244enw.html |
| GB300 랙 비질량 | 약 11.3 kg/kW (1,497/132) | 유도 | - | 위와 같음 |
| 빈 랙 프레임 | 185 kg. 만재 질량이 아님 | 데이터시트 | 2025-26 | https://lenovopress.lenovo.com/lp2357 |
| 트레이 질량 | 연산 29 kg, NVLink 스위치 17 kg. 18+9개 합 675 kg (유도) | 데이터시트 | 2026 | https://lenovopress.lenovo.com/lp2527.pdf |
| 연산 트레이 1개 전력 | 상한 약 7.3 kW (132 kW/18, 스위치와 손실 포함) | 유도 | - | HPE (위) |
| GB300 연산 성능 | GPU당 FP4 18 PF (희소), 랙 약 1.3 EF | 데이터시트 (합은 유도) | 2025-26 | https://lenovopress.lenovo.com/lp2357 |
| Vera Rubin NVL72 전력 | MaxQ 187 kW, MaxP 227 kW | 데이터시트 | 2026 | https://lenovopress.lenovo.com/lp2527.pdf |
| Vera Rubin NVL72 성능 | NVFP4 추론 3,600 PF (희소), 학습 2,520 PF (밀집), HBM4 20.7 TB | 데이터시트 | 2026 | https://www.nvidia.com/en-eu/data-center/vera-rubin-nvl72/ |
| 랙 직류 전압 | 54 V DC | 데이터시트 | 2026 | https://docs.nvidia.com/dgx/dgxvr-user-guide/hardware.html |
| TPU 시험 빔 / 필요 선량 | 67 MeV 양성자; 5년 750 rad(Si), 차폐 10 mm Al 등가, 약 150 rad/년 | 지상시험 / 논문추정 | 2025 | https://arxiv.org/html/2511.19468v1 |
| TPU TID 결과 | HBM 이상 2 krad부터, 칩 1개는 15 krad까지 영구 고장 없음 | 지상시험 | 2025 | 위와 같음 |
| HBM 정정불가 오류 | 약 44-50 rad당 1건 → 칩당 연 약 3건, 72칩이면 약 1.7일마다 1건 | 지상시험 / 빈도는 유도 | 2025 | 위와 같음 |
| 호스트 CPU/RAM 기능 중단 | CPU 약 450 rad, RAM 약 400 rad당 1건 | 지상시험 | 2025 | 위와 같음 |
| 실측 선량률 (Shields-1, 500 km, 85°) | Al 4.65 mm 90.9, 6.24 mm 84.3, 11.1 mm 73.6, 22.2 mm 70.0 rad/년 | 비행측정 (17일 누적 환산) | 2022 | https://ntrs.nasa.gov/api/citations/20220013680/downloads/Shields-1_PLEO_Dosimetry_Measurements_09062022_final_rev2.pdf |
| 얇은 차폐 설계값 | LEO 550-600 km 5년 3-6 krad (설계 범위, 모델 계산 아님) | 논문추정 | 2026 | https://arxiv.org/pdf/2604.27197 |
| 연산 카트리지 고장률 | 0.12/년; 펌프 0.04; 방열 패널 천공 0.001; MW당 총 70건/년 | 논문추정 | 2026 | https://arxiv.org/pdf/2608.27499 |
| 지상 GPU 고장률 | 사람 손이 필요한 고장 연 3-6 %; 우주 예비율 20 % 가정 | 분석가 추정 | 2026 | https://newsletter.semianalysis.com/p/to-boldly-go-the-case-for-space-datacenters |

## 5. 궤도, 환경, 통신, 배터리

| 항목 | 값 | 성격 | 연도 | 출처 URL |
|---|---|---|---|---|
| 여명-황혼 식, 550 km | 연 97일, 최대 21.7분, 424 h/년 | 논문추정 (원통 그림자 해석) | 2026 | https://arxiv.org/pdf/2611.19726 |
| 여명-황혼 식, 600 km | 연 92일, 최대 20.7분, 379 h/년 (4.3 %) | 논문추정 | 2026 | 위와 같음 |
| 여명-황혼 식, 650 km | 연 87일, 최대 19.7분, 338 h/년 (3.9 %) | 논문추정 | 2026 | 위와 같음 |
| 여명-황혼 식, 800 km | 연 74일, 최대 16.9분, 234 h/년 (2.7 %) | 논문추정 | 2026 | 위와 같음 |
| 무식 고도 | 고정 평면은 약 1,400 km 이상에서만 식이 없음 | 논문추정 | 2026 | 위와 같음 |
| Hinode (680 km, 18:00) | 5월 초-8월 초 87일, 최대 20분 | 비행품 공개값 (2차 인용) | 2026 | 위와 같음 |
| PROBA-2 (725 km, 06:00) | 11-1월 약 80일, 최대 18분 | 비행품 공개값 (2차 인용) | 2026 | 위와 같음 |
| 원자산소 (ISS 400 km) | 평균 5.23e13 atoms/cm²·s (램 방향, 태양주기 평균) | 모델 (NASA 핸드북) | 2022 | https://standards.nasa.gov/sites/default/files/standards/NASA/Baseline-w/CHANGE-2/2/2022-12-16-NASA-HDBK-6024_w-Chg-2_Reval-Final.pdf |
| 원자산소 600-800 km | unverified (NRLMSIS로 계산 권장) | unverified | - | - |
| 잔해 총수 | >10 cm 5.4만, 1-10 cm 120만, 1 mm-1 cm 1.3억 (2024-08 기준) | 모델/관측 | 2026 | https://www.sdo.esoc.esa.int/publications/Space_Environment_Report_I10R0_20260501.pdf |
| 충돌 확률 (LEO, 10 m², 10년) | >1 cm 1/100-1/1,000; 1-10 mm 약 1회; 0.1-1 mm 100-1,000회 | 모델 (오래됨) | 1995 | https://www.nationalacademies.org/read/4765/chapter/7 |
| 잔해 밀도 봉우리 | 약 900 km | 논문 | 2022 | https://web3.arxiv.org/pdf/2210.16179 |
| 고도별 수명 | 600 km "여러 해", 800-1,000 km "수십 년" (정성) | 논문추정 | 2025 | https://arxiv.org/pdf/2508.19549 |
| FCC 폐기 규정 | 2,000 km 미만, 임무 종료 후 5년 이내 재진입 | 규정 | 2022 | https://docs.fcc.gov/public/attachments/FCC-22-74A1_Rcd.pdf |
| ESA 폐기 규정 | 폐기 성공 확률 ≥0.9 (0.93-0.95로 상향 검토), 5년 규칙 | 규정 | 미상 | https://indico.esa.int/event/644/contributions/12249/attachments/7583/14671/SDM_compliance_evolution.pdf |
| Starlink 레이저 | V2 mini 3개 × 최대 200 Gbps; V3 6개 × 400 Gbps | 회사주장 (비행품, 2차 정리) | 2026 | https://cheatsheets.davidveksler.com/starlink-satellite-anatomy.html |
| TESAT SCOT80 | 2.5/10 Gbps, 11.9 kg, 60-80 W, 8,000 km | 데이터시트 | 미상 | https://satnow.com/products/laser-communication-terminals/tesat-spacecom-gmbh-co-kg/155-1423-scot80 |
| TESAT SCOT135 | 2.5-100 Gbps, 28 kg | 언론·2차 | 미상 | https://spaceambition.substack.com/p/optical-terminals |
| Mynaric CONDOR Mk3 | 2.5 Gbps (10까지 확장), 6,500 km. 질량 unverified | 데이터시트 | 미상 | https://www.satnow.com/products/laser-communication-terminals/mynaric/155-1475-condor-mk3 |
| Saft 배터리 (VES180SA 2P20S) | 배터리 수준 약 118 Wh/kg (6,830 Wh/57.8 kg); 셀 156 | 지상시험 (비행형) | 2011 | https://adsabs.harvard.edu/pdf/2011ESASP.690E..17C |
| LEO 방전심도 | 수명시험 20-30 % DoD, >20,000회 | 지상시험 | 2025 | https://spw.aerospace.org/files/2025/07/1_ES2_C.-Ma_Presentation.pdf |
| ISS 리튬이온 ORU | 약 15 kWh, 최대 430 lb (195 kg) → 약 77 Wh/kg. 같은 문서에 85 lb라는 상충 값이 있음 | 비행품 (유도, 불확실) | 2017 | https://ntrs.nasa.gov/api/citations/20170004112/downloads/20170004112.pdf |

## 6. 추진과 자세제어

| 항목 | 값 | 성격 | 연도 | 출처 URL |
|---|---|---|---|---|
| Starlink V2 mini 아르곤 홀 | 170 mN, 2,500 s, 4.2 kW, 2.1 kg, 효율 50 % (값끼리 일치 확인) | 회사주장 (비행품) | 2023 | https://teslanorth.com/2023/02/26/spacex-unveils-starlink-v2-mini-satellites-with-step-forward-improvements |
| SPT-140 | 280 mN, 1,800 s, 0.9-4.5 kW, 8.5 kg (PPU 제외) | 데이터시트급 (2차, Psyche 비행) | 2026 열람 | https://en.wikipedia.org/wiki/SPT-140 |
| Honeywell HR-14/16 | 75 Nms 10.6 kg; 100 Nms 12.0 kg; 0.4 Nm | 데이터시트 조사 | 2011 | https://discovery.larc.nasa.gov/PDF_FILES/ATR-2011(5389)-2_ReactionWheelSurvey.pdf |
| Collins RSI 68-170 | 68 Nms, 0.17 Nm, 8.9 kg | 데이터시트 조사 | 2011 | 위와 같음 |
| Airbus CMG 15-45S | 15 Nms, 45 Nm, 18.4 kg, 25 W | 데이터시트 | 미상 | https://mediaassets.airbus.com/pm_38_552_552265-6ea2jjqceq.pdf?dl=true |

## 7. 발사

| 항목 | 값 | 성격 | 연도 | 출처 URL |
|---|---|---|---|---|
| Falcon 9 SSO 공식 능력 | unverified (이용자 안내서는 문의 요구) | unverified | - | - |
| Falcon 9 극궤도 실적 하한 | V2 mini 24기, 드론십 회수. 기당 575 kg면 13.8 t. 투입 고도는 낮은 대기 궤도일 수 있음 | 유도 (비행 실적) | 2025 | https://spaceflightnow.com/2025/07/18/live-coverage-spacex-to-launch-24-starlink-satellites-into-polar-orbit-on-falcon-9-rocket-from-california/ |
| 페어링 외형 | 외경 5.2 m, 높이 13.2 m (연장형 18.7 m) | 데이터시트 | 2025 | https://www.spacex.com/media/falcon-users-guide-2025-05-09.pdf |
| 페어링 사용 치수 | 직경 4.6 m, 원통부 36.1 ft (11.0 m). 출처의 mm 표기는 오기(1100 mm)라 원문 재확인 필요 | 데이터시트 (2차 게재) | 미상 | https://aiaa.org/vehicle-guide/vehicles/falcon/payload-accommodations |
| 준정적 하중 (>1,800 kg) | 축 +6.0/−2.0 g, 횡 ±2.0 g (한계 하중) | 데이터시트 | 2025 | https://www.spacex.com/media/falcon-users-guide-2025-05-09.pdf |
| 최소 고유진동수 | 횡 >10 Hz, 축 >25 Hz, 2차 구조 >35 Hz | 데이터시트 | 2025 | 위와 같음 |
| 정현파 (>1,800 kg) | 축 0.5-0.9 g, 횡 0.5-0.6 g (5-100 Hz) | 데이터시트 | 2025 | 위와 같음 |
| 음향 | 전체 약 131.4 dB (60 % 충전, P95/50); 125 Hz 126.1 dB | 데이터시트 (2차, 구판일 수 있음) | 미상 | https://aiaa.org/vehicle-guide/vehicles/falcon/payload-accommodations |
| 충격 | SRS 100 Hz 30 g, 1-10 kHz 1,000 g | 데이터시트 (2차) | 미상 | 위와 같음 |
| 어댑터 한도 | 1,575 mm PAF 10,885 kg까지 | 데이터시트 | 2025 | https://www.spacex.com/media/falcon-users-guide-2025-05-09.pdf |
| Falcon 9 전용 가격 | 7,400만 달러. 6 t만 실으면 12,300 $/kg, 13.8 t면 5,400 $/kg (유도) | 언론·2차 (공시가) | 2026 | https://spacenexus.us/guide/space-launch-cost-comparison.md |
| 소모형 최대 기준 단가 | 7,400만/22.8 t = 3,246 $/kg | 유도 (출처 계산) | 2026 | 위와 같음 |
| 라이드셰어 SSO | 7,000 $/kg (2026), 7,500 $/kg (2027), 최소 50 kg | 언론·2차 (공시가) | 2026 | 위와 같음 |
| Starship | 공시가 없음. 2026-09 첫 위성(V3 26기) 투입 | 언론 | 2026 | https://www.lightreading.com/satellite/starship-reaches-orbit-releases-26-high-capacity-v3-starlink-satellites |

## 8. 경제성과 비판

| 항목 | 값 | 성격 | 연도 | 출처 URL |
|---|---|---|---|---|
| Google 자체 평가 | 지상보다 "최대 100배 비싸다" | 회사 발언 | 2026 | https://www.datacenterdynamics.com/en/news/googles-project-suncatcher-runs-first-workload-on-orbital-tpu-but-company-admits-space-data-centers-cost-100x-more-than-terrestrial |
| 발사 포함 전력 단가 (Google) | 3,600 $/kg에서 14,700 $/kW/년, 200 $/kg에서 810. 지상 570-3,000 | 논문추정 | 2025 | https://arxiv.org/html/2511.19468v1 |
| B300 GPU 시간당 비용 | 우주 8.64 $ vs 지상 2.37 $ (TCO); 산출 기준 4배 초과, 동등은 2040년경 | 분석가 추정 | 2026 | https://newsletter.semianalysis.com/p/to-boldly-go-the-case-for-space-datacenters |
| 30.5 kW B300 묶음 설비비 | 우주 3.1M$ vs 지상 0.382M$ (IT 제외, 약 8배) | 분석가 추정 | 2026 | 위와 같음 |
| Wood Mackenzie | 1 GW에 약 1,700억 달러, 지상의 3배 초과, 발사와 위성이 60 % | 분석가 추정 | 2026 | https://www.woodmac.com/press-releases/wood-mackenzie-orbital-data-centres-cost-three-times-more-than-terrestrial-alternatives-as-global-power-demand-heads-for-3700-twh/ |
| BCG | 현재 2.5-3배, 5-10년 뒤 현실안 1.5-1.8배; 100 kW 위성에 방열판 약 400 m² | 분석가 추정 | 2026 | https://web-assets.bcg.com/pdf-src/prod-live/space-based-data-centers-cost-outlook.pdf |
| 손익분기 (발사+제작) | 40 kg/kW 기준 ≤250/500/1,000 $/kg (지상 설비비 10/20/40 k$/kW) | 논문추정 | 2026 | https://arxiv.org/pdf/2604.27197 |
| 손익분기 (Forethought) | 약 100 $/kg | 논문추정 | 2026 | https://www.forethought.org/research/will-we-really-put-data-centers-in-space |
| 손익분기 (Starcloud) | 약 500 $/kg에서 0.05 $/kWh | 회사주장 | 2026 | https://techcrunch.com/2026/03/30/starcloud-raises-170-million-series-ato-build-data-centers-in-space |
| 전체 비질량 추정 | 34-59 kg/kW (기본), 정비 포함 49-75 kg/kW | 논문추정 | 2026 | https://arxiv.org/pdf/2608.27499 |
| 대규모 학습 | 레이저 토러스망은 지상보다 2-3자릿수 느림, 비용 100배 이상. 단일 위성 추론은 가능해 보임 | 논문추정 | 2026 | https://arxiv.org/pdf/2607.14172 |

## 설계에 불리한 사실 (상위 10)

1. **비행 실적은 약 1 kW 수준이다.** Suncatcher 시제기는 TPU 1개를 약 20분씩만 돌리고, Starcloud-1은 방열 부족으로 H100을 정격으로 못 돌렸다. 100 kW급은 비행한 적이 없다.
2. **비행한 대형 방열판은 무겁다.** ISS는 14-17 kg/m², 10-19 W/kg이다. 100 kW에 그대로 쓰면 5-10 t이라 위성 전체보다 무겁다. 논문의 2-6 kg/m²는 비행으로 확인되지 않았다.
3. **AI1의 110 m²는 여유가 없다.** 약 1,090 W/m²가 필요해 양면이 모두 우주를 보고 표면 평균이 약 60 °C여야 한다. BCG는 100 kW에 약 400 m²를 잡았다.
4. **냉각수 입구 한계는 45 °C다.** 방열판 출구가 45 °C 이하여야 하므로 표면 평균은 유량과 온도차로 겨우 올릴 수 있다. 45 °C 입구에서는 유량이 25 °C 때의 3배(177 LPM)로 늘어 펌프 전력도 커진다.
5. **여명-황혼 궤도에도 식이 있다.** 600 km에서 연 92일, 최대 20.7분. 100 kW를 그대로 유지하려면 34.5 kWh가 필요하고, 118 Wh/kg, DoD 40 %면 배터리만 약 730 kg이다(유도).
6. **지상 랙은 그대로 못 싣는다.** GB300 NVL72는 만재 약 1.5 t, 11.3 kg/kW다. 우주용 1/3 질량은 목표일 뿐이다.
7. **메모리 오류가 잦다.** 시험값을 환산하면 72칩에서 HBM 정정불가 오류가 약 1.7일마다 1건이다. 이는 10 mm Al 등가 차폐를 전제로 한다.
8. **고전압과 LEO 플라즈마가 충돌한다.** 55 V 미만은 안전하지만 100 kW에서 1,800 A가 넘는다(유도). 75 V 초과면 전지판 가장자리 봉지가 필요하고, 극궤도 오로라 대전은 별도 검증이 필요하다.
9. **5년 폐기 규정이 고도를 묶는다.** SpaceX조차 600 km 미만에서만 규정을 충족했다. 650-800 km는 추진 폐기와 0.9 이상의 성공 확률이 필요하다.
10. **경제성이 없다.** 현재 비용은 지상의 2.5-4배(분석가)에서 최대 100배(Google 발언)이다. 손익분기는 100-500 $/kg인데 현재 공시가는 라이드셰어 7,000 $/kg이다.

## 미확인

- 원자산소 플럭스와 대기 밀도(항력)의 600-800 km 수치, 고도별 자연 감쇠 수명: 표를 찾지 못함. NRLMSIS와 DRAMA로 계산 필요.
- 고도별 1 mm / 1 cm 잔해 플럭스: 그래프에만 있음. ORDEM 3.2 또는 MASTER 실행 필요. 방열판 천공 확률의 핵심 입력.
- AZ-93 / Z-93의 비행 후 방사율, OSR의 EOL 흡수율과 방사율.
- 상용 위성 전개 방열판의 실측 kg/m², HFE 계열 냉각재의 비행 실적.
- Kyber Galaxy의 kW, kg, 냉각수 온도, 선량 한계. Vera Rubin NVL72 지상 랙의 만재 질량. Blackwell/Rubin 접합 온도 한계.
- 연산 트레이 1개의 정격 전력(7.3 kW는 나눗셈 값).
- 실리콘 셀의 온도계수, Starlink 셀 효율, Starlink 전지판과 방열판의 공식 제원. V2 mini 출력은 28 kW와 40 kW로 갈림.
- UltraFlex의 비행 W/kg, 전지판의 궤도 운용 온도 실측.
- iROSA의 폭과 면밀도: 제품표에 전개 폭이 없음.
- Mynaric, Skyloom, Starlink 레이저 단말의 질량과 전력.
- Falcon 9의 공식 SSO 탑재량, 2025판 안내서의 음향 표와 페어링 정적 포락선 도면.
- Three-Body와 Axiom 노드의 전력, 질량, 시험 결과: 제목 수준만 확인.
- Starcloud-1과 Suncatcher의 궤도 오류율: 미공개.
- Suncatcher 발사일은 Google 글과 후속 보도가 2026-10-01로 일치. 한 기사 추출본에는 "3월 1일"로 나와 채택하지 않음.

## 추가 (r4)

| 항목 | 값 | 성격 | 출처 URL |
|---|---|---|---|
| GB300 NVL72 랙 질량 (Lenovo) | 약 1,580 kg | 설정 안내서 | https://pubs.lenovo.com/gb300-nvl72/gb300-nvl72_system_configuration_guide.pdf |
| 랙 서버 비동작 충격 | 35 G, 속도 변화 136~152 in/s, 6면 | 데이터시트 | https://pubs.lenovo.com/sr665/shock_spec |
| 랙 서버 비동작 진동 | 1.04 Grms, 2~200 Hz | 데이터시트 | https://pubs.lenovo.com/sr650-v2/environment_specifications |
| 엣지 서버 충격/진동 | 25 G 10 ms, 1.31 Grms 5~500 Hz | 데이터시트 | https://pubs.lenovo.com/se455-v3/server_specifications_vibration |
| 하니컴 판 충격 감쇠 | 9인치 기준 y = -21.87 ln(x) + 147.42 (%), x 인치, 48인치까지 | 시험 | https://ntrs.nasa.gov/api/citations/20150016428/downloads/20150016428.pdf |
| 이음 충격 감소 | 각형 이음 30~60%, 리벳 맞대기 0% | 시험 지침 | https://ntrs.nasa.gov/api/citations/19710008430/downloads/19710008430.pdf |
| 재진입 피해 면적 경험식 | AC = 0.05627 M^0.7563 (m2, kg) | 논문 | https://iris.cnr.it/retrieve/d79b9736-9415-4f01-960b-8372b2df6b2b/Pardini-Anselmo_The%20risk_ActaAstronautica_2026.pdf |
| Falcon 연결면 | 볼트 1,575/2,624/3,117 mm, 클램프밴드 937/1,194/1,666 mm | 안내서 | https://www.spacex.com/media/falcon-users-guide-2025-05-09.pdf |

## 5차에서 추가
| 항목 | 값 | 종류 | 연도 | 출처 |
| --- | --- | --- | --- | --- |
| GB300 NVL72 열 비율 | 액체 약 90%, 공기 약 10%. 연산 트레이 공기 10~35 °C | 제조사 문서 | 2025-26 | https://lenovopress.lenovo.com/lp2357 |
| GB300 NVL72 물 유량과 온도 | 위 냉각수 행의 유량 표 원문 | 데이터시트 | 2025-26 | https://pubs.lenovo.com/gb300-nvl72/server_specifications_environmental |
| 방향별 우주쓰레기 플럭스 | 705 km, ORDEM 3.0, 표 1. debris/mmod.py 입력 | 학회 논문 | 2019 | https://www.hou.usra.edu/meetings/orbitaldebris2019/orbital2019paper/pdf/6058.pdf |
