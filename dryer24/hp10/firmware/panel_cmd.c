#include "panel_cmd.h"
#include "selftest_gate.h"
// 본체 시작 버튼을 누르고 기다리는 중 (held) 이면, 사람이 원격을 허용한 때가 아니고서는 누른 내용 (코스, 시간, 예약) 을 바꾸지 못함. 바꾸려면 정지부터 (인증 12-27 권고 5)
static uint8_t locked(const PanelCtx* x) { return x->held && !x->remote_armed; }
uint8_t panel_cmd_ok(const PanelCtx* x, uint8_t cmd, const uint8_t* d, uint8_t len) {
  if (len && !d) return 0;
  switch (cmd) {
    case PC_STATUS: case PC_STOP: return len == 0u;
    case PC_COURSE: return len == 1u && x->idle && !locked(x) && x->st_level == STL_NONE && d[0] < x->courses;
    case PC_REMOTE_START: return len == 0u && x->idle && x->remote_armed && x->st_level == STL_NONE;
    case PC_SCHEDULE: return len == 2u && x->idle && !locked(x) && x->sched_armed && x->st_level == STL_NONE && (uint16_t)(d[0] | d[1] << 8) >= 1u && (uint16_t)(d[0] | d[1] << 8) <= 1440u;   /* 인증 12-27: 예약 허용은 원격 허용과 따로, 0분 거절 */   // 분, 24 h 까지
    case PC_LOG_READ: return len == 2u;
    case PC_CAL_COPY: return len == 36u && x->cal_waiting;           // 사본 32 + 짝 표식 4 (preheat_lock). 내용은 cal_sync 가 번호·CRC·범위로 다시 거름
    case PC_SERVICE_ITEM: if (len != 1u || !x->idle || d[0] == 0u || d[0] >= SI_END || stg_moves(d[0])) return 0;   // 움직이는 시험은 본체 시작 버튼으로만 (QA 12-26)
      return d[0] <= SI_LAST_FREE ? x->st_level >= STL_GENERAL : x->st_level == STL_REFRIG;   // 값을 바꾸는 항목은 T20 안 서비스 버튼까지
    case PC_TIMED: return len == 2u && x->idle && !locked(x) && x->st_level == STL_NONE && (uint16_t)(d[0] | d[1] << 8) <= 360u;   // RL78 이 hp_set_timed 로 최대 시간과 E19 상한까지 다시 자름
    case PC_MORE_DRY: return len == 1u && d[0] <= 1u && x->idle && !locked(x) && x->st_level == STL_NONE;   // 더 마름 0/1 (hp_more_dry)
    case PC_HOSE: return len == 1u && d[0] <= 1u && ((x->hose_ok && !locked(x) && x->st_level == STL_NONE) || (x->idle && x->st_level >= STL_GENERAL));   // 배수 호스 맞춤 0/1: 운전 중이 아니고 문이 닫혔을 때, 또는 서비스 모드
    case PC_CREASE: return len == 1u && x->st_level == STL_NONE && (d[0] == 0u || (d[0] == 1u && x->idle && !locked(x)));
    default: return 0;
  }
}
