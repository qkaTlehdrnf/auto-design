# QA supplier approval and incoming inspection — overseas semi-finished parts (dryer24, 2026-12-26)

Scope: sheet-metal exterior (painted panels), wiring harnesses, injection-moulded parts, heat exchangers (condenser/evaporator/aux coil, Al or Cu) bought from China/Vietnam as semi-finished goods; final assembly in Korea.
Status: QA provisional. Numbers marked (est.) are QA estimates without a source and must be confirmed at PPAP. Standards named are to be checked by certification against the current text.

## 1. Supplier approval (all four families)
- Quality system: ISO 9001 certificate in force; IATF-style PPAP package for every part number (control plan, PFMEA, MSA on critical gauges, capability on CTQ dims Cpk >= 1.33, 1.67 for safety items).
- First article: 3 parts per cavity/tool, full dimension report vs drawing, material certificate per lot.
- Traceability: lot code on every part or package that links to raw-material lot and production date; lot records kept 10 years (safety parts).
- Change control: no change of material, sub-supplier, tool, process or site without written approval (PCN 90 days ahead); unapproved change = lot rejection.
- Audit: on-site process audit before PPAP and yearly; for safety parts (harness, HX, flame-rated plastics) the audit includes the supplier's own test lab.
- Regulatory content: RoHS/REACH (SVHC) declarations per part number, conflict minerals; for EU also battery/packaging rules where relevant.
- Shipping: humidity-controlled packing for painted parts and HX (sea freight about 1 week from China, 2 weeks from Vietnam per purchasing); data logger in 1 container per month (temperature/humidity).

## 2. Sheet-metal exterior (painted / pre-coated)
- Supplier approval tests (per paint system and colour): adhesion cross-cut ISO 2409 class 0 before and after 240 h 40 C / 95 %; salt spray ISO 9227 NSS 500 h (est.) creep at scribe <= 2 mm, no blistering on faces — approval and quarterly only; per lot: film thickness + cross-cut; QA-specific: lint-wet corrosion test as already planned; gloss 60 deg nominal +-5 GU; colour dE00 <= 1.0 vs master, lot-to-lot <= 0.8; xenon 500 h dE <= 3; pencil 2H; impact 0.5 J spring hammer x3 no cracking of paint.
- Incoming inspection: AQL 0.65 cosmetic (QA appearance spec, A-surface zones), AQL 1.0 dimensions on CTQ (hole positions for hinges, latch, sensors +-0.2 mm; flatness of front panel per drawing); 100 % check of the door-sensor hole and earth screw bosses (bare metal for earth: R18).
- Transport damage: zero dents > 0.3 mm deep visible at 1 m on A-surface; packaging drop test per ISTA 3A at the supplier before first shipment.

## 3. Wiring harnesses
- Approval: wire and connector housings with the flame / glow-wire ratings in the purchasing table (GWFI 850 / GWIT 775 where within 3 mm of > 0.2 A connections; certification confirms); UL/IEC-recognised wire (VW-1 or IEC 60332-1) with temperature rating >= 105 C near the compressor/e-box; crimp cross-section analysis per terminal family, pull-out force per IEC 60352-2 (or supplier spec), 100 % electrical continuity and short test with the supplier's own tester (record per harness).
- Safety: earth wires green/yellow, crimp + 100 % pull check; same-voltage bundling rule (SELV separated from mains, as design rule); harness routing clips per drawing.
- Added 12-26 (electronics harness_review.md): 100 % dielectric test between mains and SELV conductors of each harness, crimp-force monitoring on every crimp, gold or low-level contacts for signals <= 20 mA, mutually non-matable connectors where two plugs sit near each other, the two door channels routed in separate wires/sheaths (no common connector pin row that one fault can short).
- Incoming: 100 % visual of connector latching tabs on safety circuits (door channels, fire NTC, HP switch); AQL 0.4 continuity re-test on safety harnesses; any wrong pin = lot hold.

## 4. Injection-moulded parts
- Approval: material lot certificate (resin grade, colour, flame rating V-0/V-2 and glow-wire as specified, CTI where needed); moulding process window recorded; parts with inserts (door magnets NdFeB, threaded inserts) need insert pull-out >= 50 N after 70 C / 95 % 1,000 h (R43) and magnet surface flux 100 % with lot record.
- Cosmetics: QA appearance spec (weld lines off A-surface, sink ratio limits, gate marks), AQL 0.65.
- Dimensions: CTQ (latch, hinge, filter frame, tank fit) Cpk >= 1.33 at PPAP, AQL 1.0 incoming; warpage check on flush parts (R21).
- Humidity: PA parts conditioned or shipped dry-packed; snap-fit test after conditioning.

## 5. Heat exchangers (R290 circuit parts)
- Approval: brazing procedure qualification; 100 % helium leak test at the supplier (QA est.: <= 1 g/yr equivalent per coil) with records per serial; burst/pressure test on samples (design pressure >= 25.9 bar both sides per earlier ruling, test factor per certification); cleanliness (residual oil/particles mg/m2 per supplier spec) and moisture (sealed, nitrogen-charged, caps on); Al coils: SWAAT corrosion test as planned; fin pitch/thickness and tube dimensions per drawing.
- Incoming: 100 % check nitrogen holding charge still present (pressure gauge / cap intact) — a coil without holding charge is rejected or re-dried; AQL 0.65 fin damage (bent fins area <= 2 % of face); 1 coil per lot sectioned per quarter (braze fillet).
- Final: leak test again after brazing into the module at the module supplier (already a requirement) and the whole-product leak test before run test.

## 6. Incoming inspection system (Korea)
- Skip-lot allowed only after 10 consecutive accepted lots with no complaints; safety items (harness safety circuits, HX holding charge, flame-rated materials certificates, magnets flux record) never skip.
- Non-conformance: 8D within 10 working days; containment 100 % sort at supplier cost.
- Records keyed to the product serial (which lot went into which unit) for recall scope.

## 7. Worldwide simultaneous launch (user decision 12-26)
EU/UK are back in scope: QA test items marked EU-only (energy label E premise, repairability score, RED cybersecurity EN 18031, UK label) are active again; supplier declarations must cover REACH/RoHS for all markets.
