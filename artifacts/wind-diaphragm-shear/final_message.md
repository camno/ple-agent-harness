# Building A2 — Roof Diaphragm Shears and Shear Wall Loads for Wind
**Northern Divide Data Campus · Building A2 · Lewis and Clark County, Montana**  
**Delegated Structural Lateral Package Submittal**

---

### Deliverable Location
The final submittal package has been generated, verified, and packaged into:
`/filesystem/final_batch4__structural_task5_wind_diaphragm_shear__blind/output/submission.zip`

The archive contains exactly the five required deliverables:
1. `lateral_schedule.xlsx` (nine complete worksheets)
2. `diaphragm_plan.dxf` (CAD plan drawing on building grid)
3. `constraint_register.xlsx` (governing requirement register)
4. `calculations.pdf` (5-page detailed calculation package)
5. `design_basis.md` (design basis narrative and conflict resolution)

---

### Key Technical Results & Governing Parameters

1. **Wind Loading & Environment:**
   - **Governing Codes:** 2021 IBC (ARM 24.301.131) / ASCE 7-16; Risk Category III per AHJ Letter NDDC-AHJ-014.
   - **Wind Speed & Factors:** Basic wind speed $V = 115\text{ mph}$ (3-second gust), Exposure C, $K_d = 0.85$.
   - **Topographic Factor:** $K_{zt} = 1.19$ per site-specific study TS-2026-02 (bench escarpment flow above the river valley).
   - **Elevation Factor:** $K_e = \exp(-0.0000362 \times 3,941.02) = 0.8670$ based on site benchmark BM-2 (elevation $3,941.02\text{ ft NAVD 88}$ per survey ALTA-2025-77).
   - **Velocity Pressures:** Mean roof height $h = 28.00\text{ ft}$ ($q_h = 28.74\text{ psf}$); typical parapet top $31.00\text{ ft}$ ($q_p = 29.37\text{ psf}$); north screen wall top $36.00\text{ ft}$ ($q_p = 30.31\text{ psf}$).
   - **Load Basis:** Allowable Stress Design (ASD) via load combination $0.6W$ for all reported quantities.

2. **As-Built Precast Geometry & Piers:**
   - **Openings & Leg Cutoff:** 63 panels and 11 openings. The as-built opening S14-O1 (field-cut after erection) divides panel S14 into a $2.5\text{ ft}$ leg ($s = 192.0'\text{–}194.5'$) and a $1.5\text{ ft}$ leg ($s = 202.5'\text{–}204.0'$). Per Criteria clause 5.4, the $1.5\text{ ft}$ leg is narrower than $2.0\text{ ft}$ and is neglected, leaving a single $2.5\text{ ft}$ cantilever pier for S14.
   - **Total Piers:** 73 cantilever piers across the 63 panels, each modeled with flexural and shear flexibility:
     $$k = \frac{1}{\frac{h^3}{3 E_c I} + \frac{1.2 h}{G A}}$$
     ($E_c = 4,030\text{ ksi}$, $G = 1,612\text{ ksi}$, $h = 336\text{ in}$).
   - **North Screen Wall:** Panels N108–N111 ($x = 96'\text{–}168'$) extend to top EL $+36.00\text{ ft}$ as verified by laser scan SR-2026-118.

3. **DIAPH-MT 1.0 Semi-Rigid Diaphragm Analysis & Verification:**
   - **VE-1 Verification:** The FE membrane formulation was verified against the published benchmark VE-1, reproducing all target quantities with 100% exact agreement (applied resultant $20.00\text{ kips}$, line reactions $10.00\text{ kips}$, peak unit shear $185.2\text{ plf}$, chord force $2.57\text{ kips}$, displacement $0.1669\text{ in}$).
   - **Mesh Convergence:** Executed at levels L1 ($H = 10.0\text{ ft}$), L2 ($H = 5.0\text{ ft}$), and L3 ($H = 2.5\text{ ft}$). Line W reaction in scenario W01 converges from $47.21\text{ kips}$ (L1) to $47.55\text{ kips}$ (L2) to $47.65\text{ kips}$ (L3); the relative change between L2 and L3 is **$0.22\%$**, well below the $5.0\%$ acceptance threshold. Submitted quantities are reported at L2.

4. **Roof Deck & Diaphragm Shear Design:**
   - **Deck Selection:**
     - Zone Z33 (re-entrant notch corner bay): CDS-B36 `D22-36/7-4` ($G' = 32.6\text{ kip/in}$, nominal $1,980\text{ plf}$, ASD capacity $842.6\text{ plf}$; peak demand $620.2\text{ plf}$, $D/C = 0.74$).
     - All Other 11 Zones: CDS-B36 `D22-36/7-2` ($G' = 25.4\text{ kip/in}$, $29.21\text{ kip/in}$ in Z22 due to $1.15$ span multiplier; nominal $1,610\text{ plf}$, ASD capacity $685.1\text{ plf}$; peak demand $473.3\text{ plf}$, $D/C = 0.69$).
   - **Standardization:** Exactly 2 distinct deck types used campus-wide (limit: $\le 4$).

5. **Chords, Collectors & Drag Struts:**
   - Continuous ASTM A572 Grade 50 plate `PL3x3/8` ($A = 1.125\text{ in}^2$, $3.83\text{ plf}$) used on all 12 lines (total length $1,300.0\text{ ft}$, weight $4,979.0\text{ lbs}$).
   - Allowable compressive capacity: $20.3\text{ kips}$ (braced at $5'\text{-}0''\text{ oc}$).
   - Peak chord demand across all 12 scenarios: $13.39\text{ kips}$ in Line C-E2 (under W01), $D/C = 0.66$ (PASS).

6. **Connections & Panel Overturning Stability:**
   - **Type E1 Embeds:** 140 total embeds provided across the 63 panels (capacity $4.20\text{ kips}$ each, spaced $\le 8\text{ ft oc}$, min 2/panel).
   - **Type T1 Tie-Downs:** 12 panels require base tie-down assemblies under the $0.6D + 0.6W$ overturning stability check (E201, E202, E203, E204, N101, N112, N201, N202, N204, S01, W01, W15).
   - **Type B1 Base Connections:** Included in precast panel fabrication.

7. **Serviceability & Cost Compliance:**
   - **Diaphragm Relative Deflection:** Max X-deflection $= 0.283\text{ in} \le 0.55\text{ in}$; Max Y-deflection $= 0.527\text{ in} \le 0.55\text{ in}$ (PASS).
   - **Pier Drift:** Peak roof displacement $= 0.055\text{ in} \le 0.840\text{ in}$ ($h/400$) (PASS).
   - **Installed Cost:** Total package cost is **$213,964.15** (Deck: $144,474.00, Chords: $14,190.15, Embeds: $25,900.00, Tie-downs: $29,400.00), safely under the Owner's Basis of Design cost cap of $310,000.00 (31.0% margin).

---

### Deliverable Summary Table

| Deliverable File | Description & Contents | Status & Verification |
| :--- | :--- | :--- |
| **`lateral_schedule.xlsx`** | Nine worksheets: `DeckZones` (12 rows), `ChordSchedule` (12 rows), `Piers` (73 rows), `ShearWalls` (72 rows), `Diaphragm` (216 rows at quarter stations), `Chords` (144 rows), `Drift` (24 rows), `Convergence` (3 rows for L1, L2, L3), and `Cost` (7 rows). | Zero blanks, exact column headers, ASD magnitudes. Sums to $213,964.15. |
| **`diaphragm_plan.dxf`** | Full plan view drawing on building grid in feet. Features both `TRANSVERSE` and `LONGITUDINAL` direction plans with all 7 required layers (`S-DIAP-SHEAR`, `S-DIAP-ZONE`, `S-WALL-REAC`, `S-CHRD`, `S-COLL`, `S-ANNO-TEXT`, `S-GRID`). | Explicitly states on face that all shown loads and shears are ASD ($0.6W$). |
| **`constraint_register.xlsx`** | Worksheet `Register` with 51 rows indexing all governing requirements, documents, and exact clauses. | Zero superseded citations; 100% precision; at most 3 clauses and 8 numbers per row. |
| **`calculations.pdf`** | 5-page formal calculation package on portrait 8.5" x 11" sheets covering all 11 required calculation sections, VE-1 benchmark verification, code equations, and engineer's sign-off. | Dynamic two-pass canvas (`NumberedCanvas`), ASD prominent banner on page 1. |
| **`design_basis.md`** | Design basis narrative containing Table 1 (9 required parameter items), Table 2 (governing scenario by wall line: S&rarr;W05, E&rarr;W03, N2&rarr;W01, E2&rarr;W07, N1&rarr;W01, W&rarr;W07), and full prose reconciliation of document conflicts. | Exact item names and format per Specification 01 33 00 Section 1.6. |