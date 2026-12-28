#include "hp_main.h"
#include <string.h>
#include <math.h>
float hm_course_rpm(uint8_t program) { (void)program; return HM_DRUM_RPM; }
void hp_main_init(HpMain* m, uint8_t prog) { memset(m, 0, sizeof *m); hp_init(&m->c, prog); drum_hall_init(&m->d); }   // 전원 켤 때 첫 tick 에 켜고 (깨움), 안정 뒤 읽음. 30 s 뒤 대기면 끔
void hp_tick(HpMain* m, HpIn* in, const HpMainIn* mi) {
  uint32_t t = in->t_ms;
  // 홀 전원 끄기는 전장 door_power.c (app_step 바깥, 꺼진 동안 hp_tick 을 부르지 않음). hp_ctrl 은 door2 = 254 (모름) 도 받음
  // 1) 드럼: 지난 tick 에 낸 방향 (문 열림·15 V 차단 중에는 0)
  uint8_t dir = (in->door_closed && door2_closed(in->door_closed, in->door2) && mi->drive_15v) ? m->o.drum_dir : 0;
  uint8_t hall = drum_hall_step(&m->d, t, dir, mi->drum_rpm > 1.0f ? mi->drum_rpm : hm_course_rpm(m->c.program), mi->new_edge, mi->edge_ms, mi->motor_ok);
  // 2) 송풍기: 송풍 지령 중 RL78 이 읽은 회전수가 0 (모름 0 과 구분 못 하므로 지령이 3 s 넘게 이어질 때만)
  if (in->fan_rpm > 0.0f) m->fan_seen = 1;   // 회전수를 한 번이라도 받은 뒤에만 0 을 멈춤으로 본다 (0 = 모름)
  if (m->fan_seen && m->o.fan_pct && mi->drive_15v && in->fan_rpm <= 0.0f) { if (!m->t_fan0) m->t_fan0 = t ? t : 1; else if (t - m->t_fan0 >= HM_FAN_DEAD_MS) m->fan_dead = 1; }
  else m->t_fan0 = 0;
  // 3) 우선순위: 송풍기 25 (모두 끔) > 칩 고장 > 홀 판정
  uint8_t f = m->fan_dead ? ERRD_BLOWER : (mi->chip_fault == ERRD_BLOWER ? ERRD_BLOWER : (mi->chip_fault ? mi->chip_fault : hall));
  in->mot_fault = f;
  hp_step(&m->c, in, &m->o);
  // 4) 고장이 풀리면 (서비스·새 시작) 홀·송풍 판정도 새로
  if (m->last_err && !m->o.error) { drum_hall_init(&m->d); m->fan_dead = 0; m->t_fan0 = 0; m->fan_seen = 0; }
  m->last_err = m->o.error;
}
