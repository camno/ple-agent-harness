### Summary of Deliverables & Turnover Package

The turnover package for the **Process Cooling Water (PCW) Cleaning, Flushing, and Passivation** campaign at the **Tull Creek Data Hall** has been completed, fully verified, and packaged into `/filesystem/final_batch4__mechanical_task5_pcw_flush_mop__blind/output/submission.zip`.

---

### Location and Structure of the Deliverables

Deliverable archive:
`/filesystem/final_batch4__mechanical_task5_pcw_flush_mop__blind/output/submission.zip`

The zip archive contains the seven required files, adhering strictly to the contract schema:

| File | Size (Bytes) | Description / Schema Compliance |
| :--- | :---: | :--- |
| `flush_plan.csv` | 11,289 | 52 rows (one row per circuit and stage; accepted hydro tests on record omitted). All 24 contract columns present, zero placeholder tokens, verified hydraulic duties, flows, passes, volumes, routes, and turnover methods. |
| `chemistry_plan.csv` | 4,060 | 40 rows (one row per circuit, stage, and chemical product). Volumetric cleaner application rates, active dispersant dosing, passivation and maintenance top-up dosing, package round-ups, pH windows, and hold times. |
| `acceptance_matrix.csv` | 14,207 | 136 rows covering all required acceptance gates (`HYDRO`, `RINSE`, `PASSIVATION`, `DISCHARGE`, `TURNOVER`), test parameters, sample tags (`AV-Cxx-01`, `DV-Cxx-01`, `MH-14`), operators, threshold values, and governing citations. |
| `schedule.csv` | 4,263 | 55 activities with precedence links, exact start/finish hours from mobilisation, resource allocations (`CREW-1`, `CREW-2`, `FS-600-A`, `FS-600-B`, `FS-1200-A`), and water draw volumes. |
| `resources.json` | 9,936 | JSON object detailing `skid_assignment`, `water_profile` (daily draw vs. metered/trucked limits), `discharge_profile` (sewer cap tracking vs. 540,000 gal), `power_check` (tie-in breaker checks), `chemical_orders` (lead times and order days), and `cost` (full breakdown and `$74,062.75` total). |
| `constraint_register.csv` | 17,334 | 108 project requirements applied, matched to current governing documents and clauses (`23 25 16`, `23 21 16`, `01 91 13`, `UFC 3-230-13 [2023]`, `SW-03 Rev B`, `SW-01`, `SI-04`, `SI-05`, `SW-04 Rev B`, `RFI-022`, `RFI-031`, `CX-01 Rev B`, `VD-01` through `VD-07`, `40 CFR 403`, `29 CFR 1910.1200`, `DOE-HDBK-1012/3-92`). Zero superseded documents cited. |
| `MOP.md` | 21,603 | Comprehensive Method of Procedure detailing the execution narrative, design basis, governing constraint declarations with relative margins, conflict resolutions, document defects, and Hazard Communication safety section (29 CFR 1910.1200). |

---

### Key Engineering & Commissioning Results

#### 1. Circuit Partitioning & Metallurgy
- **C1 (MER-1):** All carbon steel, primary pumps PMP-101 and buffer tank BT-101 in flushed path ($V_f = 32,983.4$ gal; $V_s = 32,983.4$ gal).
- **C2 (MER-1):** Carbon steel pipe, plate heat exchanger HX-201A bypassed ($V_f = 5,596.0$ gal; $V_s = 7,946.0$ gal).
- **C3 (MER-2):** Carbon steel pipe, plate heat exchanger HX-201B bypassed ($V_f = 6,203.2$ gal; $V_s = 8,553.2$ gal). Hydrostatic test owed and performed.
- **C4 (L3-N):** Carbon steel & copper pipe, CDU-301 and cold plates CP-311 bypassed ($V_f = 5,956.6$ gal; $V_s = 8,536.6$ gal).
- **C5 (L3-S):** Carbon steel & copper pipe, CDU-302 and cold plates CP-321 bypassed ($V_f = 6,405.8$ gal; $V_s = 8,985.8$ gal). Hydrostatic test owed and performed.
- **C6 (L3-W):** Carbon steel & copper pipe, 6061-T6 aluminum cold plates CP-331 bypassed ($V_f = 4,227.1$ gal; $V_s = 5,677.1$ gal). Hydrostatic test owed and performed.
- **C7 (ROOF):** Carbon steel & copper pipe, coil bank CL-401 bypassed ($V_f = 4,086.0$ gal; $V_s = 6,036.0$ gal). Hydrostatic test owed and performed.
- **C8 (YARD):** All hot-dip galvanized steel pipe and break tank ST-601 in flushed path ($V_f = 5,790.8$ gal; $V_s = 5,790.8$ gal).

#### 2. Hydraulic Design & Skid Assignments
- **C1:** Flow $Q = 1,181.42$ gpm (governed by 6" leg 1043 at $v = 3.28$ ft/s); $H_{req} = 88.25$ ft w.c. Assigned `FS-1200-A` ($H_{avail} = 119.60$ ft w.c., margin +26.21%). Two parallel FS-600 units develop only 108.17 ft against 124.47 ft required and would fail.
- **C2:** Flow $Q = 623.71$ gpm (governed by 8" main 2011 at $v = 4.00$ ft/s); $H_{req} = 48.79$ ft w.c. Assigned `FS-1200-A` ($H_{avail} = 185.71$ ft w.c., margin +73.73%).
- **C3:** Flow $Q = 720.38$ gpm (governed by 6" leg 2023 at $v = 4.00$ ft/s); $H_{req} = 56.65$ ft w.c. Assigned `FS-1200-A` ($H_{avail} = 176.36$ ft w.c., margin +67.88%). Single FS-600 is capped at 700 gpm and cannot serve C3.
- **C4:** Flow $Q = 360.19$ gpm (governed by 6" main 4021 at $v = 4.00$ ft/s); $H_{req} = 98.92$ ft w.c. Assigned `FS-600-A` ($H_{avail} = 154.17$ ft w.c., margin +35.84%).
- **C5:** Flow $Q = 476.14$ gpm (governed by 4" leg 4033 at $v = 4.00$ ft/s); $H_{req} = 129.87$ ft w.c. Assigned `FS-600-B` ($H_{avail} = 134.90$ ft w.c., margin +3.73%).
- **C6:** Flow $Q = 360.19$ gpm (governed by 6" main 4041 at $v = 4.00$ ft/s); $H_{req} = 102.00$ ft w.c. Assigned `FS-600-A` ($H_{avail} = 154.17$ ft w.c., margin +33.84%).
- **C7:** Flow $Q = 295.36$ gpm (governed by 6" main 5011 at $v = 3.28$ ft/s); $H_{req} = 107.13$ ft w.c. Assigned `FS-600-B` ($H_{avail} = 163.40$ ft w.c., margin +34.44%). FS-1200 is barred from ROOF due to 45 kW panel breaker capacity (FS-1200 motor connected load is 75 kW).
- **C8:** Flow $Q = 151.16$ gpm (governed by 3" leg 6013 at $v = 3.28$ ft/s); $H_{req} = 66.83$ ft w.c. Assigned `FS-600-A` ($H_{avail} = 175.90$ ft w.c., margin +62.01%).

#### 3. Water Treatment & Passivation Chemistry
- **Cleaning:** Alkaline cleaner `CL-100` (1.5 gal/1k gal $V_s$) applied to carbon steel/copper circuits (C1–C5, C7). Neutral-pH cleaner `CL-210` (2.0 gal/1k gal $V_s$) applied to C6 (aluminum cold plates CP-331) and C8 (galvanized steel riser/tank) to prevent white rust and alkaline etching. Polymer dispersant `PD-45` co-dosed at 5.0 ppm active. Contact time is 24.0 occupied hours.
- **Passivation Programs:** Molybdate-Azole (`MO-500` @ 60 ppm Mo + `TA-90` @ 10 ppm TTA for copper) on C1–C5, C7 per UFC 3-230-13 Table 5-15 and para 6-2.2.3. Polysilicate-Azole (`PS-330` @ 50 ppm SiO2 + `TA-90` @ 10 ppm TTA for copper) on C6 and C8 per UFC Table 5-15 and para 6-2.2.5. Film formation held for 14 days (336 hours, unattended).
- **Turnover:** Executed by `RETAIN_AND_TOP_UP`, retaining the passivation charge and dosing only the increment to reach maintenance residuals (100 ppm Mo, 80 ppm SiO2, 10 ppm TTA). Zero passivation water is drained, completely eliminating molybdenum discharge and avoiding haulage of passivation effluent.

#### 4. Rinse Displacement & Cascading Matrix
- Displacement model $C_n = C_{mk} + (C_0 - C_{mk}) e^{-\eta n}$ with makeup $C_{mk} = 315$ $\mu$S/cm and acceptance threshold $C_n \le 346.5$ $\mu$S/cm:
  - $\eta = 0.62$ (C1, C2, C3, C8): $n = 7$ displacements ($C_7 = 344.79$ $\mu$S/cm for CL-100; $338.92$ $\mu$S/cm for CL-210).
  - $\eta = 0.45$ (C4, C5, C6, C7): $n = 10$ displacements ($C_{10} = 340.38$ $\mu$S/cm for CL-100; $335.39$ $\mu$S/cm for CL-210).
- **Four Cascades:** C1 $\rightarrow$ C2 (transfers 5,596.0 gal), C4 $\rightarrow$ C8 (transfers 5,790.8 gal), C5 $\rightarrow$ C3 (transfers 6,203.2 gal), C6 $\rightarrow$ C7 (transfers 4,086.0 gal). Total water and effluent saved across the programme = **21,675.93 gallons**.

#### 5. Effluent Disposal & Discharge Cap Compliance
- **Total Effluent Produced:** 631,264.55 gallons.
- **Mandatory Haulage:** C8 spent cleaning (zinc = 5.5 mg/L > 2.0 mg/L limit); C4, C5, C7 spent cleaning (copper = 3.4 mg/L > 2.0 mg/L limit).
- **Sewer Cap Compliance Haulage:** C6 HYDRO, C2 INITIAL_FLUSH, C8 INITIAL_FLUSH, C2 CHEM_CLEAN, and C4 DRAIN_RINSE are routed to vacuum tanker haulage.
- **Discharge Balance:**
  - Total Sewered to MH-14 = **539,996.40 gallons** (compliant with 540,000 gal cap; margin = 3.60 gal / 0.00067%).
  - Total Hauled by Tanker = **91,268.15 gallons**.

#### 6. Governing Constraints & Design Basis Margins
As reported in `MOP.md` Section 8:
- `GOVERNING CONSTRAINT C1: authorised programme discharge volume (margin 0.000007)`
- `GOVERNING CONSTRAINT C2: authorised programme discharge volume (margin 0.000007)`
- `GOVERNING CONSTRAINT C3: authorised programme discharge volume (margin 0.000007)`
- `GOVERNING CONSTRAINT C4: authorised programme discharge volume (margin 0.000007)`
- `GOVERNING CONSTRAINT C5: authorised programme discharge volume (margin 0.000007)`
- `GOVERNING CONSTRAINT C6: authorised programme discharge volume (margin 0.000007)`
- `GOVERNING CONSTRAINT C7: authorised programme discharge volume (margin 0.000007)`
- `GOVERNING CONSTRAINT C8: authorised programme discharge volume (margin 0.000007)`

*(Alternative permitted physical constraints: C1–C3 rinse endpoint in conductivity: margin 0.0049; C4 rinse endpoint in conductivity: margin 0.0177; C5 skid head: margin 0.0373; C6 rinse endpoint in conductivity: margin 0.0321; C7 rinse endpoint in conductivity: margin 0.0177; C8 rinse endpoint in conductivity: margin 0.0219).*

#### 7. Schedule & Cost Breakdown
- **Schedule Execution:** All hydro tests completed Day 0 (hour 4.0 vs. Day 6 TM-1); chemical cleanings completed Day 16 (hour 386 vs. Day 22 TM-2); passivation holds completed Day 30.2 (hour 723.75 vs. Day 44 TM-3); final fill turnover completed Day 45 (hour 1083.65 vs. Day 47 TM-4).
- **Total Programme Cost:** **$74,062.75**
  - Skid Fleet Rental: $15,570.00
  - Commissioning Crew Shifts: $27,060.00
  - Construction Water (Metered + Trucked): $5,467.72
  - Effluent Disposal (Sewer + Tanker Haulage): $17,925.03
  - Water Treatment Chemicals: $8,040.00