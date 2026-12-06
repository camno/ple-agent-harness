### Conveyance Study Summary: 13.8 kV Site Distribution
**Solicitation:** FA4610-26-R-0031 | **Project:** PCSFA 24-0117  
**Location:** Pacific Crest Space Force Annex (PCSFA), Los Angeles County, California  
**Deliverable Archive:** `/filesystem/final_batch4__electrical_task12_conveyance_study__blind/output/submission.zip`

---

### Deliverables Included in `submission.zip`
1. **`conveyance_study.xlsx`** — Master calculation workbook structured exactly per `conveyance_study_TEMPLATE.xlsx`:
   - **`Items`**: Summary of recommended conveyances, conductor sizes, parallel sets, design currents, governing ampacity, route lengths, total project costs, and unit costs ($/LF).
   - **`Segments`**: Complete recommended physical routing polylines (`x,y; ...`), burial cover, duct matrix (rows, columns, trade size), spare duct allocation, reinforcement, OSHA soil classifications, trench protective systems, and dewatering flags.
   - **`Structures`**: Physical coordinates, classifications (`MH`, `POLE`, `RISER_POLE`, `PULLBOX`), pole heights, guy assemblies, dead-end flags, and excavation protective systems.
   - **`Pulls`**: Cable pulling tension, sidewall bearing pressure (SWBP), jam ratio, and conduit fill calculations for all recommended pulls.
   - **`Alternatives`**: Evaluation of all 34 required alternatives (5 conveyance types for site items C01–C04, C06, C07; 4 raceway/tray types for C05) with live Excel roll-up formulas referencing Markups.
   - **`Takeoff`**: 585 bottom-up priced lines itemizing labor units, equipment hours, material quotes, and subcontracts.
   - **`LaborRates`**: Davis-Bacon Wage Determination CA20260022 Modification 5 base rates, fringes, workers' compensation/payroll burdens, and live loaded rate formulas.
   - **`EquipmentRates`**: USACE EP 1110-1-8 Region VII equipment rates adjusted for jobsite fuel/FOG prices, and bare rental equipment rates.
   - **`Markups`**: Job office overhead (9.5%), home office overhead (4.5%), profit (7.95% via Weighted Guidelines), bond rate (1.2679% effective Class B), escalation factor (1.019388), design contingency (5.0%), SIOH (5.7%), and Area Cost Factor (1.0).
   - **`Register`**: 25 governing requirements cited by document, clause, requirement, and parameter value.
   - **`Findings`**: 6 documented defects and authoritative corrections across contract documents.

2. **`conveyance_study_report.md`** — Comprehensive study report providing criteria analyses, technical rationales, detailed engineering designs, cable pulling plans, complete cost breakdown tables for all 34 alternatives, and findings.

---

### Key Technical & Engineering Results

#### 1. Recommended Conveyance Selections & Sizing
- **Item C01 (SS-1 Feeder F1 to MB-1 Switchgear MSG-A):**
  - *Recommended Conveyance:* Concrete-Encased Ductbank (**CEDB**), 860.4 ft.
  - *Sizing:* Two (2) parallel sets of **500 kcmil Al** Type MV-105 in a 2x2 5" EB-20 ductbank (2 spares).
  - *Rationale:* Phase pickup is 640 A at 100% load factor (governed by Settings Schedule Rev D; see FND-01). Nearest boring B-3 has $\rho = 131\ ^\circ\text{C}\cdot\text{cm/W}$ (governing tabulated $\rho = 150\ ^\circ\text{C}\cdot\text{cm/W}$). At $\rho = 150$ and 25 °C earth ambient, a single set of 1000 kcmil carries only 551.4 A (< 640 A); two sets of 500 kcmil provide 663.1 A (331.55 A/set $\ge$ 640 A).
  - *Route / Crossings:* Jogs north to $y = 685$ to avoid the 20 ft Tree Protection Zone (TPZ) of live oak T-201. Manhole `MH-01` at (730, 685). Mission Drive is crossed via a 70 ft 4-conduit directional bore (`HDD`) with 48" cover.
  - *Pulling:* Pull 1 (START to MH-01, 470.2 ft) $T = 1,574\text{ lb}$, $\text{SWBP} = 26.7\text{ lb/ft}$. Pull 2 (reverse from MB-1 to MH-01, 390.2 ft) $T = 1,628\text{ lb}$, $\text{SWBP} = 55.2\text{ lb/ft}$ (within 6,000 lb tension and 600 lb/ft SWBP limits; jam ratio 3.21, fill 29.1%).
  - *Total Project Cost:* **$282,191.86** ($327.98/LF).

- **Item C02 (SS-1 Feeder F2 to MB-1 Switchgear MSG-B):**
  - *Recommended Conveyance:* Concrete-Encased Ductbank (**CEDB**), 1,091.4 ft.
  - *Sizing:* Two (2) parallel sets of **500 kcmil Al** Type MV-105 in a 2x2 5" EB-20 ductbank (2 spares).
  - *Rationale:* Phase pickup is 560 A at 100% load factor. Under governing $\rho = 150\ ^\circ\text{C}\cdot\text{cm/W}$, two sets of 350 kcmil carry 559.7 A (< 560 A); two sets of 500 kcmil provide 663.1 A ($\ge$ 560 A). Route maintains over 100 ft separation from Bus A conveyances, fully satisfying the 20 ft redundancy requirement (PCSFA-IEDS 4.4).
  - *Route / Crossings:* Jogs south to $y = 470$ at $x = 330$ to clear live oak T-206 TPZ (radius 16 ft), crosses Mission Drive via 70 ft HDD bore (730–800, 470), transitions through Manhole `MH-02` at (810, 470), and enters MB-1 ER-B perpendicularly at (1330, 420).
  - *Pulling:* Pull 1 (MH-02 to START in reverse, 550.7 ft) $T = 2,268\text{ lb}$, $\text{SWBP} = 55.0\text{ lb/ft}$. Pull 2 (MB-1 to MH-02 in reverse, 540.7 ft) $T = 1,516\text{ lb}$, $\text{SWBP} = 55.2\text{ lb/ft}$.
  - *Total Project Cost:* **$341,722.33** ($313.10/LF).

- **Item C03 (SS-1 Feeder F3 to CUP-1 Switchgear SWG-C1):**
  - *Recommended Conveyance:* Concrete-Encased Ductbank (**CEDB**), 518.3 ft.
  - *Sizing:* One (1) set of **350 kcmil Al** Type MV-105 in a 2x2 5" EB-20 ductbank (3 spares).
  - *Rationale:* Phase pickup is 400 A at 75% load factor. Route runs west of Parking Lot P-1 within the influence of borings B-1 ($\rho = 88$) and B-6 ($\rho = 85$), giving governing $\rho = 90\ ^\circ\text{C}\cdot\text{cm/W}$. Ampacity of one 350 kcmil set at $\rho = 90$ is 410.13 A ($\ge$ 400 A); short-circuit withstand capability is 23.3 kA at 0.5 s ($\ge$ 16.5 kA bus fault).
  - *Route / Crossings:* Leaves SS-1 north stub-out (240, 700), jogs to $x = 220$ to maintain 25 ft clearance from London plane T-202 TPZ (radius 16 ft at 245, 820), runs north along $x = 220$, and turns east via a 25 ft long-sweep bend along $y = 960$ into CUP-1. No intermediate manhole required (length 518.3 ft < 600 ft per UFC 3-550-01 3-11.6).
  - *Pulling:* Single pull in reverse (518.3 ft) $T = 2,229\text{ lb}$, $\text{SWBP} = 47.7\text{ lb/ft}$ (limit 4,200 lb, jam ratio 3.51, fill 24.3%).
  - *Total Project Cost:* **$96,141.19** ($185.50/LF).

- **Item C04 (CUP-1 Feeder CF-2 to Lift Station LS-2):**
  - *Recommended Conveyance:* Concrete-Encased Ductbank (**CEDB**), 1,240.0 ft.
  - *Sizing:* One (1) set of **250 kcmil Al** Type MV-105 in a 2x2 5" EB-20 ductbank (3 spares).
  - *Rationale:* Phase pickup is 60 A at 75% load factor. Conductor sizing is governed by short-circuit withstand for 14.2 kA bus fault current for 0.5 s clearing time; 4/0 AWG withstands only 14.1 kA (< 14.2 kA), whereas 250 kcmil provides 16.6 kA withstand ($\ge$ 14.2 kA). Ampacity is 345.06 A ($\gg$ 60 A).
  - *Route / Crossings:* Exits CUP-1 East at (600, 1000), traverses CUP Yard (100 ft paved, saw-cut, patched, reinforced), crosses Mission Drive via 70 ft HDD bore (740–810, 1000), reaches `MH-04A` at (1050, 1000), runs east to `MH-04B` at (1560, 1000), crosses Drainage Channel DC-1 via a 200 ft directional bore (`HDD`) with 120" cover to `MH-04C` at (1680, 1160), and terminates at TX-LS2 pad (1760, 1160). Dewatering applies to MH-04C and eastern 80 ft segment near Boring B-10 (groundwater at 3.0 ft).
  - *Pulling:* Four pulls: CUP-1 to MH-04A (450 ft, $T = 753\text{ lb}$); MH-04A to MH-04B (510 ft, $T = 696\text{ lb}$); MH-04B to MH-04C through DC-1 bore (200 ft, $T = 315\text{ lb}$); TX-LS2 to MH-04C (80 ft, $T = 327\text{ lb}$, $\text{SWBP} = 39.4\text{ lb/ft}$). All within limits.
  - *Total Project Cost:* **$344,119.98** ($277.52/LF).

- **Item C05 (MB-1 Switchgear MSG-A to Unit Substation USS-A1, Interior):**
  - *Recommended Conveyance:* Rigid Metal Conduit (**RMC**), 400.0 ft horizontal (414.0 ft conduit).
  - *Sizing:* One (1) set of **500 kcmil Al** Type MV-105 in 5" Rigid Galvanized Steel conduit.
  - *Rationale:* Phase pickup is 200 A at 40 °C ambient. Conductor short-circuit withstand requires minimum 250 kcmil (15.8 kA fault for 0.5 s). At 40 °C in conduit in air, 250 kcmil carries 160 A (< 200 A) and 350 kcmil carries 195 A (< 200 A); 500 kcmil provides 245.0 A ($\ge$ 200 A). EMT is prohibited for >600 V by UFGS 26 20 00 3.1.6.7. Ladder tray is prohibited by UFC 3-520-01 Table 3-1 Art 328. Enclosed tray requires 18" headroom (UFC 3-520-01 Art 392 and IEDS 5.1), which exceeds the 14" space available in Corridor COR-1D (Drawing A-501). RMC requires only 6" and is the sole admissible method.
  - *Route / Details:* Rises 7 ft from MSG-A (1130, 730), runs south to $y = 705$, turns east along corridor centerline $y = 705$ (15 ft clear of SCIF IT-1, outside the 10 ft keep-out), penetrates 2-hour walls at ER-A ($x = 1160$) and MR-1 ($y = 700$) with UL-listed firestop systems (`FIRESTOP-RMC5`), enters pull box `PB-01` at (1440, 705), turns south into MR-1, and drops 7 ft into USS-A1. Supported every 10 ft with 15 seismic braces.
  - *Pulling:* Two pulls: MSG-A to PB-01 (342 ft, $T = 1,532\text{ lb}$, $\text{SWBP} = 173.7\text{ lb/ft}$); USS-A1 to PB-01 in reverse (72 ft, $T = 893\text{ lb}$, $\text{SWBP} = 184.5\text{ lb/ft}$). Both well within 6,000 lb tension and 600 lb/ft SWBP limits.
  - *Total Project Cost:* **$116,707.87** ($291.77/LF).

- **Item C06 (SS-1 Feeder F4 to Main Gate House GH-1):**
  - *Recommended Conveyance:* Overhead Pole Line (**OH**), 1,936.0 ft (1,550 ft overhead span, 386 ft underground risers).
  - *Sizing:* **1/0 AWG ACSR Raven** overhead conductor (ampacity 196 A at 40 °C $\gg$ 40 A design pickup); underground risers utilize one set of **250 kcmil Al** Type MV-105 for 16.5 kA short-circuit withstand.
  - *Rationale:* Feeder F4 runs entirely south of $y = 300$, which lies OUTSIDE the congested industrial area boundary. Overhead lines are permitted outside the industrial area per PCSFA-IEDS 4.1. CEDB is code-permitted but costs $463,689.84 ($239.51/LF), whereas OH costs only $143,817.33 ($74.29/LF). As the lowest-cost permitted conveyance, OH is the recommended design, saving the Government $319,872.51.
  - *Route / Structures:* Ductbank (2x2, 5" EB-20, 3 spares) runs south 300 ft from SS-1 stub-out (180, 480), jogging to $x = 200$ to clear jacaranda T-208 TPZ (radius 14 ft at 170, 395), to Riser Pole `POLE-01` at (200, 200). Seven Class 3 wood poles span east along $y = 200$ with spans $\le 260\text{ ft}$ ($\le 300\text{ ft}$ limit): `POLE-01` (45 ft, dead-end, 1 guy), `POLE-02` (45 ft), `POLE-03` (50 ft road crossing pole), `POLE-04` (50 ft road crossing pole across Mission Dr), `POLE-05` (45 ft), `POLE-06` (45 ft), and `POLE-07` (45 ft, dead-end, 1 guy) at (1750, 200). An 86 ft ductbank segment runs from POLE-07 directly to TX-GH1 pad at (1800, 130), fully complying with the 100 ft structure proximity rule (UFC 3-550-01 3-11.6).
  - *Pulling:* Two underground pulls: SS-1 to POLE-01 (300 ft, $T = 485\text{ lb}$, $\text{SWBP} = 39.4\text{ lb/ft}$); POLE-07 to TX-GH1 (86 ft, $T = 335\text{ lb}$, $\text{SWBP} = 39.4\text{ lb/ft}$).
  - *Total Project Cost:* **$143,817.33** ($74.29/LF).

- **Item C07 (CUP-1 Feeder CF-1 to Warehouse W-3):**
  - *Recommended Conveyance:* Concrete-Encased Ductbank (**CEDB**), 680.0 ft.
  - *Sizing:* One (1) set of **250 kcmil Al** Type MV-105 in a 2x2 5" EB-20 ductbank (3 spares).
  - *Rationale:* Phase pickup is 120 A at 75% load factor. Available fault current is 14.2 kA for 0.5 s, requiring minimum 250 kcmil for short-circuit withstand. Ampacity is 345.06 A ($\gg$ 120 A).
  - *Route / Avoidance of Railroad Crossing:* Ductbank runs east from CUP-1 North (470, 1060) south of the active rail spur RR-SPUR-2, crosses Mission Drive via 70 ft HDD bore (740–810, 1060), continues east to $x = 1030$, and turns north to Manhole `MH-07` at (1030, 1100). Routing north along $x = 1030$ passes east of the rail bumper post (located at $x = 1002$) and outside the W-3 crane operating area ($x \le 1010$). This completely eliminates the need for an expensive, high-risk jack-and-bore railroad crossing ($>\$65,000$ in RGS jacking and pits) while complying with all clearances. An 80 ft ductbank segment extends from MH-07 into TX-W3 pad at (1030, 1180).
  - *Pulling:* Two pulls: START to MH-07 (600 ft through Mission Dr bore), $T = 1,726\text{ lb}$, $\text{SWBP} = 39.4\text{ lb/ft}$; MH-07 to TX-W3 in reverse (80 ft), $T = 327\text{ lb}$, $\text{SWBP} = 39.4\text{ lb/ft}$.
  - *Total Project Cost:* **$163,269.35** ($240.10/LF).

---

### Authoritative Findings Summary
1. **FND-01:** Corrected Feeder F1 protective device pickup from 560 A (Drawing E-001) to 640 A per Settings Schedule Rev D and IEDS 1.3(4) order of precedence.
2. **FND-02:** Corrected existing 12" water main W-12 burial depth from 72" (Drawing C-101) to 56" per SUE Survey Report SUE-24-0117 test holes TH-1 and TH-2.
3. **FND-03:** Corrected site tree layout by incorporating omitted tree T-208 (14" Jacaranda, retain) south of SS-1 per Arborist Survey TS-24-0117 and routing F4 ductbank at $x = 200$ to maintain the 14 ft Tree Protection Zone.
4. **FND-04:** Corrected maximum allowable sidewall bearing pressure from 1,000 lb/ft (catalogue data sheet TD-15AL-133) to 600 lb/ft per Approved Cable Submittal SUB-33 71 02-07 and IEDS 1.3(3).
5. **FND-05:** Corrected Government Estimate Template FY26 by removing the 1.16 Area Cost Factor on bottom-up estimates, setting `area_cost_factor_applied` = 1.0 per UFS 3-701-01 p. 16 and RFP 3.1.
6. **FND-06:** Corrected Geotechnical Report GEO-24-0117 Table 2 soil classifications by classifying excavations near B-7 (sand SP, groundwater at 4.0 ft) and B-10 (sand SM, groundwater at 3.0 ft) as OSHA Type C per boring logs, laboratory test data, 29 CFR 1926 Subpart P, and IEDS 1.3(6).

The complete deliverable package is sealed and verified in `/filesystem/final_batch4__electrical_task12_conveyance_study__blind/output/submission.zip`.