# 12-25 QA (나): 린트 필터 리드 스위치 횟수 (뺀 뒤 2회 경고, 4회 송풍만), 운전 끝 알림
import ctypes as C, os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hil_hp as H
rcnt = C.c_uint8  # runs_since_filter_out 은 HpLog 끝, hil_rpm_seq 의 HpLog 정의를 씀
from hil_rpm_seq import HpLog
L = HpLog.in_dll(H.lib, "hp_log"); L.runs_since_filter_out = 0; L.reed_fault = 0
plan = [True, False, False, False, False, False, True, False]   # True = 기동 전에 필터를 뺐다 꽂음
rows = []
for k, rem in enumerate(plan):
    if rem: L.runs_since_filter_out = 0; L.reed_seen_out = 1   # 기동 전에 뺐다 꽂음 (스위치가 0 을 읽은 것과 같음)
    r = H.run(f"L{k+1}", load=3.5, dt=6.0, filter_in=1)
    rows.append(dict(run=k + 1, removed=rem, warn_at_start=r["warn_lint_start"], blow_only=r["blow_only"], comp_ran=r["comp_starts_any"], end=r["end_state"], runs_since=L.runs_since_filter_out))
    print(rows[-1], flush=True)
r = H.run("필터 빠진 채 기동", load=3.5, dt=6.0, filter_in=0)
rows.append(dict(run="no filter", end=r["end_state"], comp_ran=r["comp_starts_any"], warn=r["warn_lint_start"])); print(rows[-1])
L.reed_fault = 0
r = H.run("운전 중 빠짐으로 읽힘 (스위치 고장)", load=3.5, dt=6.0, filter_in=1, removed_before=False, reed_drop_at=20)
rows.append(dict(run="reed fault", end=r["end_state"], reed_fault=L.reed_fault)); print(rows[-1])
r = H.run("고장 뒤 다음 기동", load=3.5, dt=6.0, filter_in=1)
rows.append(dict(run="after fault", end=r["end_state"], warn_at_start=r["warn_lint_start"], blow_only=r["blow_only"])); print(rows[-1])
json.dump(rows, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "hil_lint_seq.json"), "w"), indent=1, ensure_ascii=False)
