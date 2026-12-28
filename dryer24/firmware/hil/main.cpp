// 펌웨어(dryer24.ino) 를 물리 모델에 연결해 끝까지 돌리는 HIL(가상 하드웨어) 시험
#include "Arduino.h"
#include "../dryer24/dryer24.ino"
#include <stdlib.h>
int main(int argc, char** argv) {
  if (argc > 1) P.Q_m3h = atof(argv[1]);
  if (argc > 2) P.load = atof(argv[2]);
  setup();
  FILE* f = fopen(argc > 3 ? argv[3] : "hil_trace.csv", "w");
  fprintf(f, "min,heater_out_C,exhaust_C,laundry_C,X,ssr,motor\n");
  int k = 0;
  while (P.t < 200 * 60) {
    loop();
    if (++k % 25 == 0) fprintf(f, "%.2f,%.1f,%.1f,%.1f,%.4f,%d,%d\n", P.t / 60, P.Th, P.Tout, P.T, P.X, P.pin[18], P.pin[16]);
    if (st == DONE || st == FAULT) break;
  }
  fclose(f);
  printf("{\"Q_m3h\":%.0f,\"load_kg\":%.1f,\"state\":\"%s\",\"time_min\":%.1f,\"final_X\":%.3f,\"energy_kWh\":%.2f,"
         "\"max_heater_out_C\":%.1f,\"exhaust_cycles\":%d,\"vent_warnings\":%d,\"highlimit_trips\":%d}\n",
         P.Q_m3h, P.load, st == DONE ? "DONE" : (st == FAULT ? "FAULT" : "RUNNING"), P.t / 60, P.X, P.E / 3.6e6, P.maxTh,
         cycles, ventWarn, P.hlTrips);
}
