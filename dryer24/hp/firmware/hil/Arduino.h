// 펌웨어를 PC 에서 돌리기 위한 가짜 Arduino 헤더 + 건조기 물리 모델 (sim_dry.py 와 같은 식)
#pragma once
#include <stdint.h>
#include <stdio.h>
#include <math.h>
#define HIGH 1
#define LOW 0
#define OUTPUT 1
#define INPUT_PULLUP 2
struct Plant {
  double Q_m3h = 109, load = 4.0, X = 0.60, T = 22, Th = 22, Tamb = 22, RH = 0.5, eps = 0.8;
  double t = 0, E = 0, Tout = 22; bool hl = true; int hlTrips = 0; double maxTh = 0;
  int pin[40] = {0}; uint32_t ms = 0; bool btnPressedOnce = false;
  static double psat(double c) { return 610.94 * exp(17.625 * c / (c + 243.04)); }
  static double wsat(double c) { double p = fmin(psat(c), 0.95 * 101325); return 0.622 * p / (101325 - p); }
  static double aw(double x) { return 1 - exp(-pow(fmax(x, 0) / 0.05, 1.3)); }
  void step(double dt) {
    double ma = Q_m3h / 3600 * 1.16;
    double win = 0.622 * RH * psat(Tamb) / (101325 - RH * psat(Tamb));
    bool heat = pin[16] && pin[17] && pin[18] && hl;   // K1-b, K2, SSR, 하이리밋 직렬
    double Tt = Tamb + (heat ? 2200.0 / (ma * 1006) : 0);
    Th += (Tt - Th) * dt / 25.0;
    if (hl && Th >= 120) { hl = false; hlTrips++; } else if (!hl && Th <= 95) hl = true;
    if (!pin[16]) { Th += (Tamb - Th) * dt / 200.0; }
    Tout = Th - eps * (Th - T);
    double wout = fmin(win + eps * fmax(wsat(T) * aw(X) - win, 0), wsat(Tout));
    double mev = pin[16] ? ma * (wout - win) : 0;
    double Qin = pin[16] ? ma * (1006 + win * 1860) * (Th - Tout) : 0;
    double C = load * 1340 + load * X * 4186 + 7.5 * 500 + 2700;
    T += (Qin - mev * 2.4e6 - 4 * (T - Tamb)) / C * dt;
    X = fmax(X - mev / load * dt, 0);
    E += ((heat ? 2200 : 0) + (pin[16] ? 250 : 0)) * dt;
    if (Th > maxTh) maxTh = Th;
    t += dt;
  }
  int ntcAdc(double c, double r25) { double r = r25 * exp(3950 * (1 / (c + 273.15) - 1 / 298.15)); return (int)(4095 * r / (r + 10000)); }
};
inline Plant P;
inline void pinMode(int, int) {}
inline void digitalWrite(int p, int v) { P.pin[p] = v; }
inline int digitalRead(int p) {
  if (p == 27) return 0;                                    // 문 닫힘
  if (p == 26) { if (!P.btnPressedOnce && P.ms > 1000) { P.btnPressedOnce = true; return 0; } return 1; }
  return 1;
}
inline int analogRead(int p) {
  if (p == 34) return P.ntcAdc(P.Tout, 10000);
  if (p == 35) return P.ntcAdc(P.Th, 100000);
  if (p == 32) return (int)(4095 * fmin(1.0, 0.05 / fmax(P.X, 1e-3) * 0.8));   // 전극봉: X 0.05 에서 비율 0.8
  return 0;
}
inline void analogReadResolution(int) {}
inline uint32_t millis() { return P.ms; }
inline void delay(uint32_t d) { for (uint32_t i = 0; i < d; i += 100) { P.step(0.1); P.ms += 100; } }
inline void delayMicroseconds(uint32_t) {}
struct S { void begin(int) {} template <class... A> void printf(const char*, A...) {} };
inline S Serial;
#ifndef INPUT
#define INPUT 0x01
#endif
inline bool ledcAttach(int, unsigned, int) { return true; }
inline void ledcWrite(int, unsigned) {}
