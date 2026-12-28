# QA department rules (dryer24, 자동 설계) — export 2026-12-26

Source: QA thread ledgers qa.checklist.json / qa.casebook.json. Fields: id, rule, origin case(s), how verified, retire when, status.

Status: confirmed = born from a verified failure and the check method is proven; provisional = contains a number QA set without a source.

## R01
- Rule: Never cantilever a load-bearing axle off a thin flat panel; check where the panel itself is held (fasteners.json) before blaming the bracket.
- Origin: C01 (2026-12-19, structure): Front bulkhead 1.0 mm flat plate carried cantilever roller axles (42 mm)
- How verified: Read fasteners.json for the panel holding the axle; FEA of panel+bracket with real fixings.
- Retire when: the design no longer has the feature the rule covers, or a stricter rule fully contains it (record the merge in the changelog).
- Status: confirmed

## R02
- Rule: Every custom part must be one solid (parts.json solids==1) unless it is an intentional assembly.
- Origin: C02 (2026-12-19, CAD): hinge_frame_leaf knuckles were separate solids not joined to the plate
- How verified: parts.json solids==1 per custom part (script check).
- Retire when: the design no longer has the feature the rule covers, or a stricter rule fully contains it (record the merge in the changelog).
- Status: confirmed

## R03
- Rule: Rotating parts: evaluate stress RANGE around the ring (loads fixed in space) against IIW FAT; keep holes/edges >=30-40 mm from stiffener edges.
- Origin: C03 (2026-12-19, fatigue): Drum rear head 1.0 mm with Ø100 hub: rotating bending; C04 (2026-12-19, fatigue): Hole ring placed right outside a stiffener edge (r120 vs spider r110)
- How verified: Rotating-frame FE, stress range per node vs IIW FAT class; hole-to-stiffener distance from CAD.
- Retire when: the design no longer has the feature the rule covers, or a stricter rule fully contains it (record the merge in the changelog).
- Status: confirmed

## R05
- Rule: Any coil or filter must be sealed on all 4 sides of its face; measure bypass at the coil EXIT plane in CFD (2 mm mesh or finer for 4-6 mm gaps).
- Origin: C06 (2026-12-19, air path): Coil 150 mm tall in a 222 mm duct: 42 % of air bypassed the evaporator
- How verified: CFD with <=2 mm cells at gaps; bypass fraction read at the coil exit plane.
- Retire when: the design no longer has the feature the rule covers, or a stricter rule fully contains it (record the merge in the changelog).
- Status: confirmed

## R06
- Rule: Leak = humid air out + room air in; never count leaked vapour as condensed.
- Origin: C07 (2026-12-20, model): Leak modelled as room air mixed at the drum inlet (dry air exhausted)
- How verified: Mass balance in the drying model: leaked vapour leaves the loop, never added to condensate.
- Retire when: the design no longer has the feature the rule covers, or a stricter rule fully contains it (record the merge in the changelog).
- Status: confirmed

## R07
- Rule: Each independent load case in CalculiX uses OP=NEW and its reaction sum is checked against the applied load.
- Origin: C08 (2026-12-20, model): Successive *STATIC steps without OP=NEW carried the previous gravity load
- How verified: Each CalculiX load case OP=NEW; reaction sum vs applied load within 1 %.
- Retire when: the design no longer has the feature the rule covers, or a stricter rule fully contains it (record the merge in the changelog).
- Status: confirmed

## R08
- Rule: Flat moulded covers: specify cavity/core coolant ΔT ≤3 K and check gasket flatness with the real screw pattern.
- Origin: C09 (2026-12-20, warpage): Flat 3 mm PP-T20 cover with 10 K cavity/core mould ΔT
- How verified: Mould spec sheet ΔT<=3 K; gasket flatness FE with actual screw pattern.
- Retire when: the design no longer has the feature the rule covers, or a stricter rule fully contains it (record the merge in the changelog).
- Status: provisional — 3 K is QA estimate

## R09
- Rule: Support parts are modelled with their computed stiffness, not as fixed boundaries.
- Origin: C10 (2026-12-20, model): Rear bulkhead leg modelled as fixed support
- How verified: Support stiffness computed (FE or hand) and entered as springs; compare with fixed-boundary result.
- Retire when: the design no longer has the feature the rule covers, or a stricter rule fully contains it (record the merge in the changelog).
- Status: confirmed

## R10
- Rule: Cosmetic (A-surface) or transparent parts: one gate, or gates placed so weld lines fall off the visible face; verify with the fill-front estimate.
- Origin: C11 (2026-12-21, cosmetic): 3 gates on painted ABS door front / 4 gates on clear PC bowl
- How verified: Fill-front estimate shows weld lines off the A-surface.
- Retire when: the design no longer has the feature the rule covers, or a stricter rule fully contains it (record the merge in the changelog).
- Status: confirmed

## R11
- Rule: Thin-panel dent/oil-can: nonlinear geometry + plasticity with unload; linear only for screening.
- Origin: C12 (2026-12-21, model): Linear FE for thin-panel dent check
- How verified: Nonlinear geometry + plasticity with unload step; residual dent reported.
- Retire when: the design no longer has the feature the rule covers, or a stricter rule fully contains it (record the merge in the changelog).
- Status: confirmed

## R12
- Rule: Before reporting a performance number, diff the model inputs (coil geometry, compressor, SH/SC, charge, airflow) against the latest CAD/design parameter list; state the CAD package time stamp used.
- Origin: C13 (2026-12-21, model): QA drying model still used the old coil geometry (7 tubes x 278 mm, Ø7 condenser) and default SH 5 K after the design moved to 3x8 / 4x7 Ø5 / 256 mm and a capillary giving SH 9.8 K; C25 (2026-12-23, refrigerant charge): Charge cut to 114 g for UL 3xLFL estimated by hand (-7 % dehum, 159 min)
- How verified: Diff of model inputs vs latest CAD parameter list; CAD time stamp in the report.
- Retire when: the design no longer has the feature the rule covers, or a stricter rule fully contains it (record the merge in the changelog).
- Status: confirmed

## R13
- Rule: A pass/fail limit for a gradual-degradation item (seal wear, gasket set, fouling) is set from a sensitivity sweep of the customer/label metric on the chosen design, at the end-of-life point, never by analogy or a round number.
- Origin: C14 (2026-12-21, criterion): Leak pass limit 'end-of-life leak <= 5 %' was agreed before a leak sensitivity sweep on the chosen option; C15 (2026-12-21, model): Leak was a bare fraction in the drying model; design asked for gap/perimeter/pressure
- How verified: Sensitivity sweep of the label/customer metric at end of life sets the limit.
- Retire when: the design no longer has the feature the rule covers, or a stricter rule fully contains it (record the merge in the changelog).
- Status: confirmed

## R14
- Rule: Before claiming a pressure/leak benefit from a vent or seal, solve the loop leak network with every opening at its own loop pressure and real areas (incl. hose friction); check water-seal head against the worst suction (clogged filter, max rpm) with 1.5x margin.
- Origin: C16 (2026-12-21, leak network): Design assumed the overflow hose set the loop reference (drum +250-300 Pa) and added a Ø8 vent + 12 mm water seal to cut felt dP to 25 Pa
- How verified: Leak network solve with every opening at its loop pressure; water-seal head vs worst suction.
- Retire when: the design no longer has the feature the rule covers, or a stricter rule fully contains it (record the merge in the changelog).
- Status: confirmed

## R15
- Rule: Any water level setting (pump stop, float, seal) is checked against every floor/window height it connects to: no stagnant water in the air path after the cycle.
- Origin: C17 (2026-12-21, standing water): Pump stop level z47 set to keep the seal
- How verified: Water level vs every connected floor/window height from CAD; post-cycle standing water check.
- Retire when: the design no longer has the feature the rule covers, or a stricter rule fully contains it (record the merge in the changelog).
- Status: confirmed

## R16
- Rule: Point ties (spot welds, single-node equations, rigid patches) give singular peaks: report stress with an exclusion-radius sweep (0, nugget radius, 10 mm) and judge at the nugget radius, never the raw node peak.
- Origin: C18 (2026-12-22, FEA post): Rear panel 3 g peak 250-266 MPa (rev12 and rev13) reported by the part-max post
- How verified: Stress reported at exclusion radii 0 / nugget / 10 mm; judged at nugget radius.
- Retire when: the design no longer has the feature the rule covers, or a stricter rule fully contains it (record the merge in the changelog).
- Status: confirmed

## R17
- Rule: Before imposing a new modal band criterion, run the accepted baseline under the same criterion; judge local modes by effective mass and measured response, and for uncertain joints (contact) run both bounds (ties only / bonded).
- Origin: C19 (2026-12-22, criterion): QA condition 'no mode within 96.6 Hz +-15 %' set for the HP pallet before checking the accepted baseline
- How verified: Baseline design run under the new criterion first; effective mass per mode; tie-only vs bonded bounds.
- Retire when: the design no longer has the feature the rule covers, or a stricter rule fully contains it (record the merge in the changelog).
- Status: confirmed

## R18
- Rule: Any fastener change on metal panels: re-check protective earth path (<=0.1 ohm) and keep one bare-metal earth screw per accessible panel.
- Origin: C20 (2026-12-22, safety): Screws replaced by sheet-metal tabs on painted/PCM top and front panels (assembly-time saving)
- How verified: Earth path resistance <=0.1 ohm per panel; one bare-metal earth screw per accessible panel.
- Retire when: the design no longer has the feature the rule covers, or a stricter rule fully contains it (record the merge in the changelog).
- Status: provisional — 0.1 ohm per common practice, clause text unchecked

## R19
- Rule: Flammable refrigerant: map every arcing component (relays, switches, brushes) against the leak zone (heavier-than-air gas pools low); use non-sparking/sealed parts or move them, then verify by leak simulation.
- Origin: C21 (2026-12-22, safety): ebox with arcing relays on the base pan of an R290 appliance
- How verified: Map arcing parts vs leak zone; leak dispersion simulation; sealed/non-sparking parts list.
- Retire when: the design no longer has the feature the rule covers, or a stricter rule fully contains it (record the merge in the changelog).
- Status: confirmed

## R20
- Rule: Run the drying model at the highest rated ambient (43 C for tropical, 35 C otherwise) and check condensing pressure against the HP switch with margin and its reset type.
- Origin: C22 (2026-12-22, performance limit): High-ambient run (43 C) never checked before; HP switch 26 bar is manual-reset
- How verified: Drying model at highest rated ambient; condensing pressure margin to HP switch and its reset type.
- Retire when: the design no longer has the feature the rule covers, or a stricter rule fully contains it (record the merge in the changelog).
- Status: confirmed

## R21
- Rule: A-surface faces on deep/thick-varying moldings: evaluate face flatness by warpage FE against the flush spec; separate cosmetic covers when the structural part cannot meet it.
- Origin: C23 (2026-12-22, appearance): Plinth filter front face is an A-surface on a deep PP cassette
- How verified: Warpage FE of A-surface vs flush spec.
- Retire when: the design no longer has the feature the rule covers, or a stricter rule fully contains it (record the merge in the changelog).
- Status: confirmed

## R22
- Rule: When a sales region is added, list that region's mandatory safety tests (e.g. UL 2158 fire containment, GFCI leakage, closet installs) and map every polymer/fuel part and the refrigerant module against them before design freeze. Also, before design freeze, map the basic standard's product-wide requirements that apply in every region (e.g. IP rating) against the design, not only region add-ons.
- Origin: C24 (2026-12-23, market safety): North America target added late; UL 2158 fire-containment tests (drum load fire / base lint fire, static+dynamic, 7 h) never considered; C52 (2026-12-26, certification / water ingress): Certification found the 2-11 requirement 'dryers at least IPX4' (CB report, 2nd-hand) with no whole-product review on record.
- How verified: Region test list mapped to every polymer/fuel part and the refrigerant module before freeze.
- Retire when: the design no longer has the feature the rule covers, or a stricter rule fully contains it (record the merge in the changelog).
- Status: confirmed

## R23
- Rule: Variable-speed drives: check 1x and 2x (and 3x for single rotary) of every allowed running speed from the inverter frequency table against all modes with meff >= 5 % and all pipe modes. Model screening: every dwell point >= 5 % away; the main long-dwell point (eco run, >= 30 % of cycle time) >= 10 % away; final acceptance of every dwell point by a prototype accelerometer sweep against the vibration/noise limit; skip bands are firmware parameters set from that sweep. (merged R35; 12-26: 5 % vs 10 % made explicit)
- Origin: C26 (2026-12-24, inverter vibration): Skip band set from 1x only (57-64 Hz)
- How verified: 1x/2x(/3x) of every allowed inverter speed vs all modes with meff>=5 % and pipe modes (>=5 % separation).
- Retire when: the design no longer has the feature the rule covers, or a stricter rule fully contains it (record the merge in the changelog).
- Status: confirmed

## R24
- Rule: Power electronics heat: compute the full thermal chain (Rjc + interface + spreading + sink-to-air) at the hottest rated ambient; a thin steel sheet is not a heatsink.
- Origin: C27 (2026-12-24, thermal): IPM heat-spread into the 1.2 mm steel base pan (1.5 K/W block target)
- How verified: Full thermal chain Rjc+interface+spreading+sink-to-air at the hottest ambient.
- Retire when: the design no longer has the feature the rule covers, or a stricter rule fully contains it (record the merge in the changelog).
- Status: confirmed

## R30
- Rule: When a script reads mode shapes or results from solver output, check the block header (step, mode number, eigenvalue) matches what you think you are reading.
- Origin: C33 (2026-12-25, QA tool bug (own)): QA imperf.py took the first DISP block of a *BUCKLE .frd as mode 1
- How verified: Script asserts the .frd block header (step, mode, eigenvalue) before reading.
- Retire when: the design no longer has the feature the rule covers, or a stricter rule fully contains it (record the merge in the changelog).
- Status: confirmed

## R31
- Rule: Never select or wait on processes by a pattern that also appears in the selecting command (ps|grep, pgrep -f, pkill -f); use pgrep -x on the binary name and filter /proc/<pid>/cmdline, explicit PIDs, or output files. (merged R27)
- Origin: C34 (2026-12-25, QA tool habit (own)): `pkill -f <pattern>` / `pgrep -f <pattern>` run from a shell whose own command line contains the pattern
- How verified: Process selection by pgrep -x + /proc cmdline or explicit PIDs only.
- Retire when: the design no longer has the feature the rule covers, or a stricter rule fully contains it (record the merge in the changelog).
- Status: confirmed

## R34
- Rule: Before analysing a delivered CAD package, confirm derived tables (fasteners, parts list, checks) match the source scripts; a stale table invalidates every check that reads it.
- Origin: C37 (2026-12-26, CAD package integrity): design moved pallet screws in geom.py and reported 'all checks 0'
- How verified: Regenerate or diff derived tables against source scripts before any check.
- Retire when: the design no longer has the feature the rule covers, or a stricter rule fully contains it (record the merge in the changelog).
- Status: confirmed

## R36
- Rule: Before a sweep with a patched or older model copy, run one baseline case and compare with a known result; identical or time-out rows across a sweep mean the model, not the design, failed. When porting a model to a new CAD revision, list every hard-coded coordinate and replace it from the CAD tables, and rerun the old baseline with the exact old options first.
- Origin: C39 (2026-12-26, QA tool (own)): QA ran an R290 charge sweep with its older patched copy of the design model (sim2e) on the newest package; C54 (2026-12-26, FEA / model port): QA ran its 7 kg shell models (rearsys, asm) on the 10 kg sheets without porting hard-coded positions (rear bulkhead y575.4, rear panel y639.6, stiffener y640/652, drum axis z530) and without the env options used for the 7 kg baseline (STIFF etc.).
- How verified: One baseline case reproduced before a sweep; flag identical/time-out rows.
- Retire when: the design no longer has the feature the rule covers, or a stricter rule fully contains it (record the merge in the changelog).
- Status: confirmed

## R37
- Rule: Drying time/energy comparisons between variants must be taken at the same end moisture (from the trace), not at the controller's own stop point.
- Origin: C40 (2026-12-26, performance comparison (own)): QA first reported NA 125 g as 6-13 % slower/more energy than 140 g
- How verified: Comparisons read at the same end moisture from the trace.
- Retire when: the design no longer has the feature the rule covers, or a stricter rule fully contains it (record the merge in the changelog).
- Status: confirmed

## R38
- Rule: Service/use removal checks must include a hand envelope (e.g. 90x50x80 mm above the grip) and pull the part until it is clear of the door and all moving parts; part-only or short pulls overstate access.
- Origin: C42 (2026-12-26, usability check method): design use-check said the lint filter comes out from door 50 deg; QA said >=85 deg
- How verified: Hand envelope 90x50x80 mm above the grip swept along the full pull path in CAD.
- Retire when: the design no longer has the feature the rule covers, or a stricter rule fully contains it (record the merge in the changelog).
- Status: provisional — hand envelope size is QA estimate

## R39
- Rule: A safety device may not be downgraded (manual->auto reset, removed, replaced by software) unless every fault it covers, including sensor-blind faults (e.g. capillary blockage making the condensing NTC read low), is shown covered by another independent layer and tested.
- Origin: proposed proactively (no failure case)
- How verified: Fault list of the device; each fault shown covered by the replacement (incl. sensor-blind faults).
- Retire when: the design no longer has the feature the rule covers, or a stricter rule fully contains it (record the merge in the changelog).
- Status: confirmed

## R40
- Rule: Lint path geometry: no upward-facing ledge or pocket deeper than 3 mm; surfaces slope >=45 deg toward the filter or are flush (step <=1 mm); flow-facing edges R>=3 in CAD; every remaining collector visible and tool-free wipeable; verified by a 20-cycle + 3-uncleaned-cycle lint test.
- Origin: proposed proactively (no failure case)
- How verified: CAD scan of lint path: ledges/pockets, slopes, edge radii, step heights.
- Retire when: the design no longer has the feature the rule covers, or a stricter rule fully contains it (record the merge in the changelog).
- Status: provisional — thresholds 3 mm / 45 deg / R3 are QA estimates

## R41
- Rule: A warning meant to catch a user omission (e.g. not cleaning the filter) must sense the omission or its resulting state (e.g. clogging) directly (filter removed or not), not an indirect slow indicator (fan rpm), and must fail toward warning; indirect indicators stay as clog detectors. Any QA-requested control logic goes to legal for a patent check before it is fixed in firmware.
- Origin: C55 (2026-12-26, firmware / patents): Legal found the filter reminder and blow-only limit (count of runs since filter removal, a QA-requested design) close to a granted competitor patent.
- How verified: Sensor list: the omission itself is sensed; failure mode of the sensor drives toward warning.
- Retire when: the design no longer has the feature the rule covers, or a stricter rule fully contains it (record the merge in the changelog).
- Status: confirmed

## R42
- Rule: Rotating-seal preload is specified as a force window (upper from friction-torque limit, lower from lift-off and contact over runout) and checked across the full tolerance stack + runout + wear, summing every segment of the seal (ring + bridge).
- Origin: proposed proactively (no failure case)
- How verified: Preload window from friction-torque and lift-off limits; tolerance stack + runout + wear per seal segment.
- Retire when: the design no longer has the feature the rule covers, or a stricter rule fully contains it (record the merge in the changelog).
- Status: confirmed

## R43
- Rule: User-handled parts containing magnets or small inserts: fully encapsulated, pull-out >= 50 N after humid ageing, 10 x 1 m edge drops, no exposure; prefer ferrite over plated neodymium.
- Origin: proposed proactively (no failure case)
- How verified: Pull-out test after humid ageing, 10 x 1 m edge drops, visual for exposure.
- Retire when: the design no longer has the feature the rule covers, or a stricter rule fully contains it (record the merge in the changelog).
- Status: provisional — 50 N and drop count are QA estimates

## R44
- Rule: A market benchmark or rule of thumb that can steer a design or user decision must carry a source (or be labelled 'estimate, unsourced') and must not be phrased as a QA pass line.
- Origin: C43 (2026-12-26, benchmark (own)): QA wrote 'market 10 kg dryers ~12 L/kg or more' without a source; design turned it into a 685 mm depth recommendation on a user decision card; C44 (2026-12-26, rule of thumb (own)): QA gave '<=120 mm pitch' for snap-fixed gasket joints without a source; mfg asked whether the existing 139-418 mm screw pitch fails it; C51 (2026-12-26, energy rating / US CEF): QA applied a remembered 1.04 auto-termination factor to the 3 lb CEF estimate (marked unconfirmed).
- How verified: Every benchmark in a report has a source or the label "estimate, unsourced".
- Retire when: the design no longer has the feature the rule covers, or a stricter rule fully contains it (record the merge in the changelog).
- Status: confirmed

## R45
- Rule: For every safety requirement QA writes its own requirement-derived tests (independent of the author's HIL), covering every state transition into a motor-on state and the single-fault condition of the clause; feature-by-feature review of the author's tests is not a safety review.
- Origin: C45 (2026-12-26, firmware safety review (own miss)): door reclose (and tank emptied) resumed the drum without a start press (hp_ctrl.c lines 112/114); found by certification, not QA; C46 (2026-12-26, safety architecture (own error)): QA ruled one Hall door sensor + per-cycle plausibility enough (class B argument)
- How verified: QA-written requirement tests compiled against the real firmware; single-fault injection.
- Retire when: the design no longer has the feature the rule covers, or a stricter rule fully contains it (record the merge in the changelog).
- Status: confirmed

## R46
- Rule: Any guard or safety part that a user procedure in the manual (door reversal, filter, cleaning) removes must be either untouched by that procedure or impossible to reassemble without (poka-yoke); otherwise the procedure is service-only.
- Origin: C47 (2026-12-26, door / user reversal): Service registered the finger guard as a safety spare; the user door-reversal procedure removes the hinge and guard.
- How verified: Manual procedure walk-through vs CAD: guard untouched or poka-yoke.
- Retire when: the design no longer has the feature the rule covers, or a stricter rule fully contains it (record the merge in the changelog).
- Status: confirmed

## R47
- Rule: Fault and service codes come from one table with one owner; firmware headers are generated from it and a build-time check asserts every displayed code is unique and maps to one cause and one service action. The check also proves every code in the table is reachable from some firmware state and that its stated cause matches the component's actual behaviour (e.g. manual vs auto reset).
- Origin: C48 (2026-12-26, firmware / service codes): Firmware door codes 40/41 collided with service power/IPM codes; service proposes 29 and 3.; C49 (2026-12-26, firmware / HP switch): Service code table says the HP switch is manual-reset; firmware counts repeated openings (E33) and calls a 10-min open switch a wiring fault (E35).
- How verified: Generated header + build check: unique codes, one cause/action, reachability from firmware states.
- Retire when: the design no longer has the feature the rule covers, or a stricter rule fully contains it (record the merge in the changelog).
- Status: confirmed

## R48
- Rule: On every package, cross-check firmware inputs against CAD parts and harness (each input has a part and a wire) and every safety-relevant CAD sensor against a firmware input; a mismatch blocks the prototype release.
- Origin: C50 (2026-12-26, sensors / firmware-CAD consistency): Electronics found the tank-full reed switch missing from the hp10 parts list and the sump float without any firmware input.
- How verified: Cross-table: firmware inputs vs CAD parts/harness, safety sensors vs firmware inputs.
- Retire when: the design no longer has the feature the rule covers, or a stricter rule fully contains it (record the merge in the changelog).
- Status: confirmed

## R49
- Rule: Finger-trap checks on hinged doors and lids run the probe sweep in both directions (opening and closing), over the full height of the moving edge, with probes 5.6 (child), 8, 12, 16, 20 mm; a trap within 25 mm of the hinge axis counts as high severity because of leverage.
- Origin: C53 (2026-12-26, door / pinch): Design's finger-probe script (and QA's earlier runs with it) only moved the door in the opening direction over z +-126 mm with 8-20 mm probes.
- How verified: Probe script both directions (DIR=open/close), z over full edge height, probes 5.6/8/12/16/20 mm.
- Retire when: the design no longer has the feature the rule covers, or a stricter rule fully contains it (record the merge in the changelog).
- Status: confirmed

## Retired / moved rules

- R04 (2026-12-26): obsolete: fixed-speed 48.3/96.6 Hz criterion replaced by inverter table rule R23 after the single-inverter decision
- R27 (2026-12-26): merged into R31
- R35 (2026-12-26): merged into R23
- R25, R26, R28, R29, R32, R33 (2026-12-26): moved to spinlaunch.checklist.json (launch project rules)

## Changelog

- 2026-12-26: added ['R39', 'R40', 'R41', 'R42', 'R43'], removed ['R04', 'R27', 'R35'] — why: user 12-26: each department proposes rules during development and keeps adding and deleting them
- 2026-12-26: added ['R44'], removed [] — why: C43
- 2026-12-26: added ['R45'], removed [] — why: C45, C46
- 2026-12-26: added ['R46', 'R47'], removed [] — why: C47, C48
- 2026-12-26: added [], removed [], changed ['R47 reachability'] — why: C49
- 2026-12-26: added ['R48'], removed [] — why: C50
- 2026-12-26: added [], removed [], changed ['R22 product-wide basics'] — why: C52
- 2026-12-26: added ['R49'], removed [], changed ['R23 5 %/10 % explicit', 'R36 model porting'] — why: C53, C54
- 2026-12-26: added [], removed [], changed ['R41 state sensing + legal check'] — why: C55
