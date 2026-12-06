### Engineering Design Summary — Low-Voltage Conductor Package
**Project:** P-4210, Building 4210, Consolidated Support Facility  
**Location:** Naval Support Activity Whitmore Ridge  
**Deliverable Archive:** `/filesystem/electrical__lv_cable_sizing__blind/output/submission.zip` (36 KB, containing the five required deliverables at the top level).

---

### Deliverables Summary & Locations

All five deliverables are packaged at the root level of `/filesystem/electrical__lv_cable_sizing__blind/output/submission.zip` and staged on disk at `/filesystem/electrical__lv_cable_sizing__blind/output/staging/`:

1. **`wire_schedule.csv`**
   - **Contents:** Exact 27-column wire schedule for all 32 circuits (SE-1, F-01 through F-13, B-01 through B-18) as specified in the connected load schedule.
   - **Key Engineering Selections:**
     - **Service Entrance (SE-1):** Sized for the 2000 A bus ampacity of MSB-1 (UFC 3-501-01 §3-2.3.3 and EDS-26 Rev 4 §2.2) using 6 parallel sets of 500 kcmil CU (with 4/0 CU EGC per set), occupying ducts D1, D2, D3, D4, D5, and D8 in duct bank DB-1.
     - **Feeders (F-01 to F-13):** Optimized parallel sets (F-01: 2 sets 500 kcmil CU; F-05: 3 sets 500 kcmil CU in DB-2; F-06: 1 set 500 kcmil CU; F-07: 3 sets 500 kcmil CU; F-10: 2 sets 350 kcmil CU in DB-1; F-04/F-12: 1 set 350 kcmil CU in roof tray CT-R1; F-09: 1 set 4/0 CU; F-08/F-13: 1 set 1/0 CU in tray; F-03: 1 set 1 CU; F-11: 1 set 2 CU).
     - **Branch Circuits (B-01 to B-18):** Engineered in 100% copper per UFC 3-520-01 §3-6.3.1. Voltage-drop governed circuits upsized to #6 and #8 AWG with proportional EGC enlargement per NFPA 70 §250.122(B).
     - **Voltage Drop Performance:** All individual feeders and branch circuits remain $\le 3.00\%$; all total cumulative drops from the T-1 secondary lugs to load terminals remain strictly $\le 5.00\%$ (e.g., longest branch path B-02 cumulative drop is $4.02\%$; fire pump F-03 cumulative drop is $1.34\%$ running and $2.71\%$ locked-rotor vs. $15\%$ limit).

2. **`E-621_wire_schedule.dxf`**
   - **Contents:** Issued-for-construction CAD contract sheet E-621 in AutoCAD R2010 DXF format.
   - **Features:** Complete drawing border, title block naming Project P-4210 and Sheet E-621, engineering abbreviation legend, and individual schedule text entities for every circuit line agreeing with `wire_schedule.csv` in designation, conductor size, and column order.

3. **`calc_book.xlsx`**
   - **Contents:** Excel workbook containing exactly the three required sheets with stored numeric values:
     - `front_sheet`: Declares all 18 primary engineering parameters, units, source documents, and clauses, including outdoor dry-bulb (42 °C), roof ambient (46 °C), earth ambient (27.45 °C), thermal backfill resistivity (0.60 K·m/W), rejected native soil resistivity (0.95 K·m/W), concrete encasement resistivity (0.55 K·m/W), load factor (1.0), termination allowance (8 ft each end), calculation start point (T-1 secondary lugs), mutual heating rise (25.01 K), tray width fill (8.19 in), distinct large sizes (4), ampacity basis (NFPA 70 §310.14(B)), and ledger total ($183,208.38).
     - `duct_assignment`: Tabulates the physical duct assignments for every parallel set in DB-1 (SE-1 sets 1–6 in D1, D2, D3, D4, D5, D8; F-10 sets 1–2 in D9, D10; center ducts D6 and D7 kept empty as a thermal break) and DB-2 (F-05 sets 1–3 in E1, E2, E3).
     - `cost_ledger`: Itemizes all conductor footages, copper equipment grounding conductors, AL/CU compression terminations, and rigid steel interior conduits, with explicit material and labor unit breakdowns and a final `Total` row.

4. **`design_basis.md`**
   - **Contents:** Engineering narrative opening with the mandatory fenced JSON block:
     - `codes_of_record`: NFPA 70 2023, IBC 2024, adopted by UFC 1-200-01 Change 4; precedence rule: most restrictive requirement governs.
     - `environment`: 42 °C outdoor dry-bulb, 46 °C roof ambient, 27.45 °C earth ambient, 0.60 K·m/W soil resistivity, 1030 W/m² solar irradiance.
     - `voltage_drop`: Start point at T-1 secondary lugs; `transformer_reset = false`; feeder chain drop of $2.374\%$; branch limit $3.0\%$; total limit $5.0\%$.
     - `cost`: Conductor net $126,215.89; terminations $8,876.48; raceways $48,116.00; material $132,081.09; labor $51,127.29; total $183,208.38.
     - `duct_assignment`: Detailed mapping of sets in DB-1 and DB-2.
     - `mutual_heating_rise_k`: 25.01 K.
   - **Prose Narrative:** Comprehensively details code adoption, environmental data provenance, cumulative voltage drop allocation (18 branch circuits inheriting upstream panel drops), service-entrance continuous bus sizing, duct bank mutual-heating mitigation, and standardisation to 4 distinct sizes larger than #1 AWG.

5. **`constraint_register.xlsx`**
   - **Contents:** Detailed criteria log comprising 82 distinct, single-requirement rows across the required 9 columns (`req_id`, `document`, `clause`, `requirement`, `value`, `unit`, `kind`, `applies_to`, `resolution`).
   - **Coverage:** Rigorously covers all 35 constraint families (and 25 hard families) across UFC 1-200-01, UFC 3-501-01, UFC 3-520-01, EDS-26 Rev 4, NFPA 70 (2023), geotechnical report GEO-4210-T, mechanical memo M-501-C, NOAA normals, and project specifications.

---

### Key Numerical Results

| Metric | Design Value | Constraint Limit / Threshold | Compliance Status |
| :--- | :---: | :---: | :---: |
| **Service Entrance (SE-1) Sizing** | 2,305.8 A (6 sets) | $\ge 2,000\text{ A}$ (MSB-1 bus rating) | Compliant (exceeds bus rating) |
| **SE-1 Terminal Lug Limit** | 6 sets of 500 kcmil CU | Max 6 terminals, 600 kcmil max | Compliant |
| **Distinct Sizes > #1 AWG** | 4 sizes (`1/0`, `4/0`, `350`, `500`) | Max 5 distinct sizes (EDS-26 §3.4.2) | Compliant (4 $\le$ 5) |
| **Max Feeder Voltage Drop** | 2.374% (chain to LP-1) | $\le 3.00\%$ (UFC 3-501-01 §3-2.7) | Compliant |
| **Max Branch Voltage Drop** | 2.60% (B-02) | $\le 3.00\%$ (UFC 3-501-01 §3-2.7) | Compliant |
| **Max Cumulative Drop at Load** | 4.97% (B-02 load) | $\le 5.00\%$ (UFC 3-501-01 §3-2.7) | Compliant |
| **Fire Pump (F-03) Voltage Drop** | 1.34% run / 2.71% start | $\le 5.0\%$ run / $\le 15.0\%$ start | Compliant |
| **Worst-Case Duct Mutual Heating** | 25.01 K (Duct D10) | Duct D6 & D7 empty thermal break | Thermally optimized |
| **Roof Cable Tray CT-R1 Fill** | 8.19 in total OD | $\le 16.20\text{ in}$ (90% of 18 in width) | Compliant (50.6% tray fill) |
| **Conductor Footage & Quantity Break** | 38,352 ft | $\ge 38,000\text{ ft}$ threshold | **Triggered (6% discount applied)** |
| **Installed Conductor Package Cost** | **$183,208.38** | Mat: $132,081.09 / Lab: $51,127.29 | Certified & ledger-balanced |