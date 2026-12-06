# Building 4410: Division 26 Project Specifications & Design Basis Summary

The final deliverable package has been compiled and saved to:
`/filesystem/final_batch4__electrical_task8_electrical_specs__blind/output/submission.zip`

The deliverable conforms strictly to Unified Facilities Guide Specifications (UFGS), Unified Facilities Supplement (UFS 1-300-02), UFC 1-200-01, UFC 3-501-01, UFC 3-520-01 (Change 1), the Installation Electrical Design Standard (IES-26 Rev 4), Owner's Project Requirements (OPR Rev B), Design Directive DD-03, and federal acquisition regulations (FAR 11.002).

---

## 1. Deliverables Included in `output/submission.zip`

### A. Division 26 Project Specifications (`specs/`)
Six fully tailored, complete, and coordinated `.docx` project specification sections (edited from the August 2026 UFGS masters for an Army design-bid-build project with English inch-pound units, Army submittal classifications, zero unresolved brackets, zero specifier notes, and unneeded systems deleted):
1. `specs/26 05 73 POWER SYSTEM STUDIES.docx` (106 paragraphs)
   - Scope covers utility secondary through all 480 V and 208 V buses for normal and generator sources using UP-4410 Rev 2 data.
   - SKM PowerTools native format (`.ptw`).
   - Energy-reducing maintenance switch with local status indicator for the main breaker.
   - Registered PE study engineer with 5 years experience, sealed reports.
2. `specs/26 20 00 INTERIOR DISTRIBUTION SYSTEM.docx` (843 paragraphs)
   - 100% copper conductors throughout (feeders XHHW-2, branch circuits THHN/THWN-2; MC/AC cables prohibited).
   - Door-in-door hinged trim, copper bus, bolt-on breakers, fully rated (series ratings prohibited), 15% spare ampacity and breaker space.
   - Panelboard short-circuit current ratings: 14 kA symmetrical for 480 V; 10 kA symmetrical for 208 V.
   - Dry-type transformers meeting 10 CFR 431.196(a)(3) efficiency standards (post-April 2029 levels): T-1A (112.5 kVA) 98.99%, T-2A (75 kVA) 98.88%, T-C1 and T-E1 (45 kVA) 98.72%; T-C1 is K-13 rated for nonlinear loads with extra overload capacity.
   - External surge protective devices (SPDs) with 5-year warranty; 10-ohm maximum grounding electrode resistance with building ground ring counterpoise.
   - Deleted busway, cable trays, MCCs, residential load centers, 400 Hz, hazardous locations, and overhead service.
3. `specs/26 24 13 SWITCHBOARDS.docx` (441 paragraphs)
   - Main switchboard MSB (480Y/277 V, 3-phase, 4-wire, 2000 A copper bus, 1600 A electronic-trip main breaker).
   - Specified short-circuit current rating: 18 kA symmetrical (next standard rating at or above the 17.52 kA calculated available fault current per SCB-01 and DD-03; not over-specified to 65 kA per FAR 11.002).
   - Energy-reducing maintenance switch with local indicator, 0.2-accuracy Class Form 9S socket electric meter with Modbus TCP to installation MDMS, service entrance SPD, 4 hours training.
4. `specs/26 32 15 ENGINE-GENERATOR SET STATIONARY 15-2500 KW, WITH AUXILIARIES.docx` (1,157 paragraphs)
   - Packaged standby diesel engine-generator set GEN-1: 150 kW / 187.5 kVA, 480Y/277 V, 3-phase, 4-wire, 0.8 pf, 1800 rpm, PMG excitation, Class H insulation (125 °C rise).
   - Saturated direct-axis subtransient reactance $X''_d = 0.12\text{ pu}$ on 187.5 kVA base.
   - Fuel: ultra-low-sulfur No. 2 diesel; 96 hours on-site runtime in a UL 142 double-wall sub-base tank with leak detection.
   - Outdoor sound-attenuated aluminum enclosure (72 dBA maximum at 23 ft).
   - Transient performance limits: voltage dip $\le 15\%$, recovery time $\le 3\text{ s}$, frequency deviation $\le 5\%$.
   - Remote annunciator at Staff Duty Desk (Room 101); 4-hour 100% kW load bank field test; 5-year warranty; 8 hours training.
   - Deleted synchronizing panel, pyrometer, and station battery system.
5. `specs/26 36 23 AUTOMATIC TRANSFER SWITCHES.docx` (301 paragraphs)
   - 4-pole, open-transition with in-phase monitor.
   - ATS-L (100 A, 480Y/277 V, Article 700 life safety) with bypass-isolation switch arrangement; restores within 10 s; designated seismic system ($I_p = 1.5$).
   - ATS-E (260 A, 480Y/277 V, Article 702 optional standby); transfers 30 s after ATS-L.
   - 5-year warranty; 4 hours training. Deleted medical facility testing.
6. `specs/26 51 00 INTERIOR LIGHTING.docx` (514 paragraphs)
   - LED types L1, L2, L3, L4, L5, and X1 exit signs; 3500 K CCT throughout; 80 CRI minimum; 0–10 V dimming drivers to 10%.
   - Stand-alone localized room controls (switches and occupancy/vacancy sensors); no networked lighting controls or UMCS integration.
   - Emergency egress luminaires circuited to LE1 via ATS-L; corridor UL 924 bypass relays; 90-minute runtime.
   - Whole-building interior lighting power density $\le 0.285\text{ W/ft}^2$.
   - Contractor photometric plan submittal deleted (prepared by DOR in design analysis); 10-year luminaire warranty; 4 hours training.

---

### B. Electrical Design Basis Workbook (`design_basis.xlsx`)

The design basis workbook contains all seven required sheets with exact headers in Row 1:

1. `Sections` (6 rows)
   - Section numbers, exact titles, and comprehensive basis descriptions for inclusion in the project.
2. `Feeders` (17 rows)
   - Sized per FDB-01 Rev 1 methodology, CDS-7 copper conductor data, RDS-1 raceway areas, and one-way routed lengths from the IFC coordination model (`BLDG4410-E_RevC.ifc`).
   - Sizing results:
     - `MSB`: 251.5 ft, 6 sets, 4/0 AWG Cu, 4.0 in PVC Sch 40, $\text{VD} = 1.48\%$, $\text{Fill} = 12.73\%$
     - `HM1`: 195.0 ft, 2 sets, 2/0 AWG Cu, 3.0 in RMC, $\text{VD} = 1.24\%$, $\text{Fill} = 14.60\%$
     - `H1A`: 12.0 ft, 1 set, 2/0 AWG Cu, 2.5 in EMT, $\text{VD} = 0.08\%$, $\text{Fill} = 18.69\%$
     - `H2A`: 91.0 ft, 1 set, 1/0 AWG Cu, 2.5 in EMT, $\text{VD} = 0.65\%$, $\text{Fill} = 15.58\%$
     - `ATS-E`: 20.5 ft, 1 set, 4/0 AWG Cu, 2.5 in EMT, $\text{VD} = 0.12\%$, $\text{Fill} = 27.29\%$
     - `HE1`: 16.5 ft, 1 set, 3/0 AWG Cu, 2.5 in EMT, $\text{VD} = 0.10\%$, $\text{Fill} = 22.55\%$
     - `ATS-L` (Emergency): 26.5 ft, 1 set, 6 AWG Cu, 1.5 in EMT, $\text{VD} = 0.27\%$ ($\le 2.0\%$), $\text{Fill} = 14.49\%$
     - `T-1A`: 23.5 ft, 1 set, 1/0 AWG Cu, 3.0 in EMT, $\text{VD} = 0.15\%$, $\text{Fill} = 10.32\%$
     - `LP1A`: 12.0 ft, 2 sets, 2/0 AWG Cu, 3.0 in EMT, $\text{VD} = 0.18\%$, $\text{Fill} = 12.38\%$
     - `T-2A`: 19.5 ft, 1 set, 3 AWG Cu, 2.5 in EMT, $\text{VD} = 0.16\%$, $\text{Fill} = 8.21\%$
     - `LP2A`: 12.0 ft, 1 set, 4/0 AWG Cu, 2.5 in EMT, $\text{VD} = 0.16\%$, $\text{Fill} = 27.29\%$
     - `T-C1`: 55.5 ft, 1 set, 6 AWG Cu, 2.0 in EMT, $\text{VD} = 0.51\%$, $\text{Fill} = 8.79\%$
     - `LC1`: 12.0 ft, 1 set, 1 AWG Cu, 2.0 in EMT, $\text{VD} = 0.20\%$, $\text{Fill} = 22.85\%$
     - `T-E1` (Emergency): 21.0 ft, 1 set, 6 AWG Cu, 1.25 in EMT, $\text{VD} = 0.19\%$ ($\le 2.0\%$), $\text{Fill} = 19.72\%$
     - `LE1` (Emergency): 10.0 ft, 1 set, 1 AWG Cu, 1.5 in EMT (corrected raceway per Finding FND-01), $\text{VD} = 0.17\%$ ($\le 2.0\%$), $\text{Fill} = 37.67\%$ ($\le 40\%$)
     - `GEN-ATSL` (Emergency): 219.0 ft, 1 set, 4 AWG Cu, 1.25 in PVC Sch 40, $\text{VD} = 1.45\%$ ($\le 2.0\%$), $\text{Fill} = 26.67\%$
     - `GEN-ATSE`: 225.0 ft, 1 set, 4/0 AWG Cu, 2.5 in PVC Sch 40, $\text{VD} = 1.32\%$, $\text{Fill} = 34.05\%$
3. `ShortCircuit` (11 rows)
   - Calculated per SCB-01 Rev 1 complex per-unit impedance method using UP-4410 Rev 2 utility data (1000 kVA pad-mounted transformer, $Z = 5.75\%$, $X/R = 6.5$; primary source 250 MVA, $X/R = 12$), coordination model routed lengths, and motor contributions (4 $\times$ FLA):
     - `MSB` (480 V): $I_{\text{sc}} = 17.52\text{ kA}$, Specified Rating $= 18\text{ kA}$
     - `HM1` (480 V): $I_{\text{sc}} = 11.46\text{ kA}$, Specified Rating $= 14\text{ kA}$ (UFC min)
     - `H1A` (480 V): $I_{\text{sc}} = 15.57\text{ kA}$, Specified Rating $= 18\text{ kA}$
     - `H2A` (480 V): $I_{\text{sc}} = 10.54\text{ kA}$, Specified Rating $= 14\text{ kA}$ (UFC min)
     - `ATS-E` (480 V): $I_{\text{sc}} = 15.54\text{ kA}$, Specified Rating $= 18\text{ kA}$
     - `HE1` (480 V): $I_{\text{sc}} = 14.56\text{ kA}$, Specified Rating $= 18\text{ kA}$
     - `ATS-L` (480 V): $I_{\text{sc}} = 11.03\text{ kA}$, Specified Rating $= 14\text{ kA}$ (UFC min)
     - `LP1A` (208 V): $I_{\text{sc}} = 5.86\text{ kA}$, Specified Rating $= 10\text{ kA}$ (UFC min)
     - `LP2A` (208 V): $I_{\text{sc}} = 4.06\text{ kA}$, Specified Rating $= 10\text{ kA}$ (UFC min)
     - `LC1` (208 V): $I_{\text{sc}} = 2.79\text{ kA}$, Specified Rating $= 10\text{ kA}$ (UFC min)
     - `LE1` (208 V): $I_{\text{sc}} = 2.86\text{ kA}$, Specified Rating $= 10\text{ kA}$ (UFC min)
4. `Photometric` (36 rows)
   - Calculated per PCB-01 Rev 1 point-by-point method using LM-63 candela tables (zonal flux integration: L1 = 3,799.97 lm, L2 = 2,660.02 lm, L3 = 4,559.99 lm, L4 = 1,425.03 lm, L5 = 4,939.99 lm), bilinear interpolation, 1-ft grid spacing (0.5 ft from wall), LLF = 0.81, and A-601 scheduled reflectances.
   - All 36 spaces satisfy IES-26 11.6 illuminance targets and uniformity ratios.
   - Whole-building interior lighting power: 10,330 W across 38,400 $\text{ft}^2$ gross interior area, yielding $\text{LPD} = 0.2690\text{ W/ft}^2$ (comfortably below the $0.285\text{ W/ft}^2$ limit of IES-26 11.7).
5. `StepLoad` (3 rows)
   - Developed and verified per GSB-01 Rev 1, machine data from GEN-1 ($X''_d = 0.12\text{ pu}$, 187.5 kVA base), and M-601 generator transfer loads:
     - **Step 1**: `EGRESS-LTG, FIRE-ALARM, COMM-MNS, ELEV-CTRL` (all Article 700 emergency life safety loads); Starting $\text{kVA} = 40.0$, Running Before $= 0.0\text{ kVA}$, Transient Voltage Dip $= 2.50\%$ ($\le 15\%$), Recovery Time $= 0.800\text{ s}$ ($\le 3.0\text{ s}$).
     - **Step 2**: `CHWP-1, CHWP-2, EF-1-4, RECEPT-HE1`; Starting $\text{kVA} = 137.8$, Running Before $= 40.0\text{ kVA}$, Transient Voltage Dip $= 7.92\%$ ($\le 15\%$), Recovery Time $= 1.234\text{ s}$ ($\le 3.0\text{ s}$).
     - **Step 3**: `AHU-1, AHU-2`; Starting $\text{kVA} = 189.0$, Running Before $= 92.0\text{ kVA}$, Transient Voltage Dip $= 10.25\%$ ($\le 15\%$), Recovery Time $= 1.420\text{ s}$ ($\le 3.0\text{ s}$).
   - Achieves the objective of fewest compliant steps (3 steps total) while keeping total connected generator load at 115.2 kW ($\le 150\text{ kW}$).
6. `Register` (45 rows)
   - Exhaustive traceability matrix mapping every governing hard requirement across SOW, UFC, IES-26, OPR Rev B, Code Analysis G-001, Structural Notes S-001, and Code of Federal Regulations to the corresponding specification sections.
7. `Findings` (16 rows)
   - Comprehensive log detailing all errors, discrepancies, and over-specifications discovered in the Government-furnished documents and coordination model, together with the engineering corrections applied:
     - `FND-01`: Feeder LE1 raceway in BIM model undersized at 1.25 in EMT (51.3% fill); upsized to 1.5 in EMT (37.7% fill).
     - `FND-02`: Feeder LE1 conductors on E-601 Rev C undersized at 4-#6 CU (65 A ampacity vs 125 A design load); resized to 4-#1 CU (130 A).
     - `FND-03`: SCB-01 Table 2 superseded preliminary data (UP-4410 Rev 1 750 kVA); recalculated using UP-4410 Rev 2 (1000 kVA).
     - `FND-04`: Superseded raceway run `H2A-REVB` in BIM model; disregarded in favor of active `H2A` run.
     - `FND-05`: Over-specified 35% submittal feeder conductors on E-601 Rev C; resized to minimum compliant sizes per FAR 11.002 and FDB-01.
     - `FND-06`: Feeder LP1A drawing callout (single set 400 kcmil) conflicting with BIM model (two 3-inch raceways); resolved to two parallel sets of 2/0 AWG Cu.
     - `FND-07`: Room 102 under-illuminated in BIM model (18 L1, 22.6 fc); corrected to 24 L1 in 6x4 grid (29.9 fc).
     - `FND-08`: Room 116 under-illuminated in BIM model (4 L5, 21.1 fc); corrected to 6 L5 in 2x3 grid (31.0 fc).
     - `FND-09`: Room 140 over-illuminated in BIM model (30 L1, 60.2 fc); corrected to 16 L1 in 4x4 grid (32.6 fc, matching Room 240).
     - `FND-10`: Furnished BIM model interior lighting power (11,290 W, 0.294 W/ft$^2$) violating 0.285 W/ft$^2$ LPD limit; corrected to 10,330 W (0.269 W/ft$^2$).
     - `FND-11`: Unit Storage Rooms 198 and 280 over-illuminated in BIM model (16 L5, 28.2 fc vs 10 fc target); corrected to 6 L5 in 3x2 grid (11.1 fc).
     - `FND-12`: OPR Rev A 5-ohm grounding resistance conflicting with IES-26 10-ohm limit; resolved per OPR Rev B withdrawal (10 ohms governs).
     - `FND-13`: Review Comment 104 4000 K CCT request; superseded by OPR Rev B and Comment 104 closure establishing 3500 K.
     - `FND-14`: Review Comment 101 switchboard 65 kA over-specification request; properly rejected per UFC 3-520-01 and FAR 11.002 (18 kA specified).
     - `FND-15`: Review Comment 103 aluminum conductor proposal; properly rejected per OPR Rev B and IES-26 (copper only).
     - `FND-16`: Review Comment 107 UMCS lighting controls integration request; properly rejected per IES-26 11.3 (stand-alone localized controls).

---

## 2. Verification and Integrity Check

The archive `/filesystem/final_batch4__electrical_task8_electrical_specs__blind/output/submission.zip` has been opened, decompressed in memory, and verified:
- `design_basis.xlsx`: All seven sheets present, non-empty, and verified against independent re-execution of the engineering formulas.
- All six specification `.docx` files: Parsed and read back successfully. Every document starts with `SECTION nn nn nn`, the title, date line, three parts (`PART 1   GENERAL`, `PART 2   PRODUCTS`, `PART 3   EXECUTION`), typed alphanumeric article and list numbering (`1.1`, `1.1.1`, `a.`, `(1)`, etc.), and ends with `-- End of Section --`. All documents contain zero brackets and zero specifier notes.