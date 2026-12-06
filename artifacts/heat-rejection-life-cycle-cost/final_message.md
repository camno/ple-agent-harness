### Executive Summary & Submission Overview

The condenser water heat rejection replacement design has been completed for all three central utility plants at the Papago Federal Center in Phoenix, Arizona: the Courthouse Central Utility Plant (**CUP**), the Data Annex (**ANNEX**), and the Laboratory Wing (**LAB**).

The complete deliverable package has been compiled and validated at:
`/filesystem/final_batch4__mechanical_task3_ct_heat_lcc__blind/output/submission.zip`

The archive contains all eight required project deliverables:
1. `CT_SCHEDULE_CUP.dxf`
2. `CT_SCHEDULE_ANNEX.dxf`
3. `CT_SCHEDULE_LAB.dxf`
4. `CT_CALC_CUP.xlsx`
5. `CT_CALC_ANNEX.xlsx`
6. `CT_CALC_LAB.xlsx`
7. `constraint_register.csv`
8. `design_basis.md`

---

### Key Technical Results by Plant

#### 1. Courthouse Central Utility Plant (CUP)
- **Equipment Selection**: Four (4) cells of model `CTX-0600-S` with 20 hp NEMA Premium efficiency motors (`91.7%` nominal full-load efficiency) on VFDs, Class `DE-2` cellular PVC drift eliminators (`0.002%` drift rate), and Type `SS-304` stainless steel basin and casing.
- **Design Duty & Staging**: Total condenser water flow of `1,800.0 gpm` (`450.0 gpm/cell`, water flow rate ratio `0.750` at full load; `600.0 gpm/cell`, ratio `1.000` with one cell out). Dedicated pumps stage with the two York YT chillers.
- **Setpoints & Water Chemistry**: Sized at outdoor design wet-bulb `80.0 °F` (1.0% annual wet bulb `75.0 °F` + `5.0 °F` open cooling tower adder per UFC 3-410-01). Scheduled supply temperature `CWSDESIGN = 87.0 °F` (achieved `85.36 °F`, approach `5.36 °F`, range `12.66 °F`). Reset schedule: floor `75.0 °F`, offset `10.0 °F`. Controlled to `4.14` cycles of concentration (Puckorius Scaling Index `5.60` at design return water temperature `98.02 °F`).
- **Governing Constraint**: **`structural capacity` (relative margin `0.025`)**. Two cells stand in framing zone CUP-S1 (allowable superimposed load 126 PSF) and two cells stand in zone CUP-S2 (allowable superimposed load 120 PSF). At an operating weight of 23,400 lb on a 10 ft × 20 ft support frame (117.0 PSF), the governing margin in zone CUP-S2 is `(120 - 117) / 120 = 0.0250`.
- **Life-Cycle Economics**: Total initial investment: `$786,200`; Annual energy: `2,169,235 kWh`; Peak coincident demand: `509.91 kW` (below MCC-R1 spare capacity of `528.0 kW`); Annual makeup: `8,448.9 kgal/yr` (below allocation of `10,300 kgal/yr`); **Life-Cycle Cost: `$5,626,087`**, achieving **Net Savings of `$171,551`** over the basic design.

#### 2. Data Annex Condenser Water Plant (ANNEX)
- **Equipment Selection**: Four (4) cells of model `CTX-0900-S` with 30 hp NEMA Premium efficiency motors (`93.6%` efficiency) on VFDs, Class `DE-2` eliminators (`0.002%` drift), and Type `SS-304` stainless steel construction.
- **Design Duty & Staging**: Total condenser water flow of `2,902.5 gpm` (`725.6 gpm/cell`, water flow rate ratio `0.806` at full load; `967.5 gpm/cell`, ratio `1.075` with one cell out). Flow per chiller is `1,451.3 gpm` (within Trane CVHE limits of 750–1,800 gpm).
- **Setpoints & Water Chemistry**: Scheduled `CWSDESIGN = 87.0 °F` (achieved `84.33 °F`, approach `4.33 °F`, range `8.47 °F`). Reset schedule: floor `75.0 °F` (respecting Trane CVHE minimum entering condenser water limit of 75.0 °F), offset `9.0 °F`. Sized for `4.73` cycles of concentration (PSI `5.60` at design return water temperature `92.80 °F`).
- **Governing Constraint**: **`water allocation` (relative margin `0.001`)**. Under PW-LTR-019 Amendment 1, the firm reclaimed water allocation was reduced to 12,600 kgal/yr. Annual makeup under the LOSS-FACTOR formulation is `12,591.8 kgal/yr`, yielding a binding relative margin of `(12600.0 - 12591.8) / 12600.0 = 0.00065` (`0.001`).
- **Life-Cycle Economics**: Total initial investment: `$988,000`; Annual energy: `3,751,511 kWh`; Peak coincident demand: `588.91 kW` (below MCC-R2 spare capacity of `590.0 kW`); **Life-Cycle Cost: `$8,015,599`**, representing the optimal compliant configuration (`Net Savings: -$211,086` relative to the non-compliant 3-cell basic design).

#### 3. Laboratory Wing Condenser Water Plant (LAB)
- **Equipment Selection**: Three (3) cells of model `CTX-0900-H` with 20 hp NEMA Premium efficiency motors (`91.7%` efficiency) on VFDs, Class `DE-2` eliminators (`0.002%` drift), and Type `SS-304` stainless steel construction.
- **Design Duty & Staging**: Total condenser water flow of `2,025.0 gpm` (`675.0 gpm/cell`, water flow rate ratio `0.750` at full load; `1,012.5 gpm/cell`, ratio `1.125` with one cell out). Flow per chiller is `675.0 gpm` (within York YT VSD limits of 532–1,278 gpm).
- **Setpoints & Water Chemistry**: Scheduled `CWSDESIGN = 87.0 °F` (achieved `85.99 °F`, approach `5.99 °F`, range `14.60 °F`). Reset schedule: floor `60.0 °F`, offset `10.0 °F`. Controlled to `3.88` cycles of concentration (PSI `5.60` at design return water temperature `100.58 °F`).
- **Governing Constraint**: **`electrical capacity` (relative margin `0.000`)**. Under RFI-034, 18.86 kW of continuous laboratory exhaust fan load was added to MCC-R3, reducing spare capacity to `641.14 kW`. The plant's peak coincident electrical demand is `641.09 kW`, yielding a binding relative margin of `(641.137 - 641.090) / 641.137 = 0.00007` (`0.000`).
- **Life-Cycle Economics**: Total initial investment: `$926,220`; Annual energy: `3,187,302 kWh`; Peak coincident demand: `641.09 kW`; Annual makeup: `14,517.0 kgal/yr` (below allocation of `17,400 kgal/yr`); **Life-Cycle Cost: `$7,786,560`**, achieving **Net Savings of `$209,280`** over the basic design.

---

### Resolution of Documented Library Conflicts

In accordance with DC-02 paragraph 9.1 and Section 2 of `design_basis.md`:
1. **Conflict 1 (Cooling Tower Sizing Outdoor Condition)**:
   `CONFLICT 1: ADOPTED UFC 3-410-01 paragraph 2-4.2.4 | SET ASIDE GSA PBS-P100 paragraph 5.3.1`
   *Basis*: DC-02 Table 0 allocates outdoor design conditions for equipment sizing to UFC 3-410-01 in full, which specifies adding 5 °F to the 1.0% annual wet-bulb temperature (yielding 80.0 °F). PBS-P100 paragraph 5.3.1 (0.4% dewpoint basis) is set aside for tower sizing. The failure-case calculation adopts the 0.4% evaporation design wet bulb of PBS-P100 paragraph 5.1.3 plus the same 5 °F adder (yielding 81.0 °F, evaluated at the 80.0 °F correlation limit).
2. **Conflict 2 (Industrial Water Treatment Criteria Edition)**:
   `CONFLICT 2: ADOPTED UFM 3-230-13 edition 2026 | SET ASIDE UFC 3-230-13 edition 2023`
   *Basis*: UFM 3-230-13 (issued 5 February 2026) supersedes UFC 3-230-13 (2023) in its entirety. Circulating water chemistry, Puckorius Scaling Index formulas, and water balance methods follow the 2026 manual.
3. **Conflict 3 (Roof Mechanical Plan Sheet Revision)**:
   `CONFLICT 3: ADOPTED M-401 Revision C | SET ASIDE M-401 Revision B`
   *Basis*: M-401 Revision C (dated 2026-07-31) governs equipment zone boundaries and architectural outdoor air intake positions. Revision B is superseded.

---

### Verification and Quality Assurance Summary

- **Deliverables Format & Schemas**:
  - `CT_SCHEDULE_P.dxf`: Contains exact layers `M-CTWR-SCHD`, `M-CTWR-PLAN`, and `G-TBLK`. Polyline plan outlines are drawn in plan coordinates of M-401 Rev C, maintaining all required air inlet clearances (6.0–8.0 ft), bearing strictly within designated framing zones without crossing zone boundaries, and maintaining >25 ft separation from outdoor air intakes.
  - `CT_CALC_P.xlsx`: All five sheets (`DesignPoint`, `OffDesign`, `WaterBalance`, `Energy`, `LifeCycleCost`) are fully populated with exact numerical keys and values. The `OffDesign` table contains 180 scenario bins summing exactly to 8,760.00 hours per year.
  - `constraint_register.csv`: Contains 70 distinct requirements mapped across all 28 constraint families, citing exclusively adopted and current authorities with zero citations of superseded documents.
  - `design_basis.md`: Fully formatted with exact governing constraint lines, relative margins, conflict resolutions, psychrometric methods, and equipment staging logic.