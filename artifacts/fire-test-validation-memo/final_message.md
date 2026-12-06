# Deliverable Summary & Engineering Validation Memorandum

**Deliverable Document:**  
`output/CFDME-2025-041_validation_memo_20251010.docx`  
*(Also mirrored at `/app/output/CFDME-2025-041_validation_memo_20251010.docx` and `/app/files/output/CFDME-2025-041_validation_memo_20251010.docx`)*

**Document Title:**  
*Memorandum — Technical Validation Evaluation & Phase 1 Disposition (ASTM E119 Companion Simulation vs. Certified Baseline)*  
**Author:** Gordon Selby, PE — Owner & Principal Engineer (AZ PE #48213)  
**Recipient / Reviewer:** Marguerite Falk, PE — Technical Director & Reviewing Engineer (AZ PE #42798)  
**Date of Record:** October 10, 2025  
**Governing Procedures:** CFDME-QA-VAL-002 rev 2 (Effective 05/01/2025); ASME V&V 20-2009 (R2016); ASTM E119-24; CFDME Modeling Standards — Fire & Buoyant Flows rev 4.

---

### Key Technical Results & Findings

#### 1. Assembly Verification & Certification Coverage
* **Settled:** The wall assembly modeled in the companion simulation run **is the exact physical assembly** covered by Ironwood Fire Protection Engineering Certification Memo IWFPE-CERT-25-0374 (09/29/2025) and tested under Red Butte Fire & Materials Testing Report RBFMT-25-0918 (09/24/2025).
* **Technical Basis:** A complete 1-to-1 match across every geometric, material, and construction parameter:
  * Two printed concrete wythes/leaves, each **50 mm** thick, siliceous-aggregate printed concrete;
  * Clear open-air cavity of **205 mm** (uninsulated; no fill, membrane, or fire-stop);
  * Overall assembly thickness of **305 mm** (50 mm + 205 mm + 50 mm);
  * Continuous 9-gauge (**3.8 mm diameter**) galvanized steel wire truss-type (triangular zigzag) ties;
  * Tie vertical spacing of **600 mm on-center**, continuous horizontally across the full specimen width;
  * Tie embedment of **25 mm** into each concrete leaf;
  * Non-load-bearing vertical wall configuration tested at 3.05 m × 3.05 m (10 ft × 10 ft);
  * Equivalence confirmed between architectural drawing `OAS-WA-305mm-DW` (`Geometry/OAS_wall_assembly_section.png`), CAD model `OAS-WUI-01_revC.FCStd`, Red Butte §2, and Ironwood §1.2.
* **Disposition on Revision D (`OAS-WUI-01_revD`):** Trevor Buckhalter transmitted revD on the afternoon of 10/09/2025, adding a **610 mm hollow parapet** (total height 3355 mm), a 50 mm coping cap, and a 25 mm drip overhang. **RevD is NOT covered by the Ironwood certification**, was NOT tested by Red Butte, and was NOT modeled in the companion run (which was meshed on the morning of 10/09/2025 using revC). Per Ironwood Memo §1.2, any deviation places the assembly outside the certification. RevC remains the sole certified geometry of record.

#### 2. Governing Criterion, Crossing Times, and Section 7 Stub Prediction
* **ASTM E119 End-Point Criteria** (relative to initial ambient $T_0 = 21.0\ \mathrm{^\circ C}$):
  1. *Single-point criterion:* Maximum temperature rise $\le 181.0\ \mathrm{^\circ C}$ ($325.0\ \mathrm{^\circ F}$) $\rightarrow$ Threshold = **$202.0\ \mathrm{^\circ C}$**.
  2. *Nine-point average rise criterion:* Mean temperature rise $\le 139.0\ \mathrm{^\circ C}$ ($250.0\ \mathrm{^\circ F}$) $\rightarrow$ Threshold = **$160.0\ \mathrm{^\circ C}$**.
  3. *Rule:* The earlier of the two criteria governs the reported fire endurance.
* **Simulation Crossing Times** (via linear interpolation from `E119_companion_sim_results.csv`):
  * *Single-point limit ($202.0\ \mathrm{^\circ C}$):* At $t = 130\ \mathrm{min}$, $T_{\mathrm{max}} = 200.5\ \mathrm{^\circ C}$; at $t = 131\ \mathrm{min}$, $T_{\mathrm{max}} = 202.1\ \mathrm{^\circ C}$. Continuous crossing time is $t_{\mathrm{cross}} = 130 + (202.0 - 200.5)/(202.1 - 200.5) = \mathbf{130.94\ \mathrm{min}}$. Expressed to the nearest whole minute: **$131\ \mathrm{min}$** (the discrete sample tripping the threshold is also at $131\ \mathrm{min}$).
  * *Average rise limit ($160.0\ \mathrm{^\circ C}$):* At $t = 176\ \mathrm{min}$, $T_{\mathrm{avg}} = 159.9\ \mathrm{^\circ C}$; at $t = 177\ \mathrm{min}$, $T_{\mathrm{avg}} = 160.9\ \mathrm{^\circ C}$. Continuous crossing time is $t_{\mathrm{cross}} = 176 + (160.0 - 159.9)/(160.9 - 159.9) = \mathbf{176.10\ \mathrm{min}}$. Expressed to the nearest whole minute: **$176\ \mathrm{min}$** (the discrete sample tripping the threshold is $177\ \mathrm{min}$).
* **Governing Criterion:** The **single-point criterion** is breached earlier ($130.94\ \mathrm{min} < 176.10\ \mathrm{min}$) and governs the simulation at **$131\ \mathrm{min}$**.
* **Section 7 Stub Prediction:** The prediction of **$S = 131\ \mathrm{min}$** in the Section 7 stub of Phase 1 Report rev B **STANDS**.

#### 3. Adopted Experimental Value & Disposition on Bianca's Figure
* **Adopted Experimental Baseline ($D$):** **$D = 118\ \mathrm{min}$**, drawn directly from certified Red Butte Report RBFMT-25-0918 (§5.2–§5.3) and certified by Ironwood Memo IWFPE-CERT-25-0374 (§2). In the physical test, thermocouple TC-6 (over the continuous horizontal steel tie) reached the single-point limit at $118\ \mathrm{min}$, while the nine-thermocouple mean rise was $96.0\ \mathrm{^\circ C}$ (average rise was reached at $163\ \mathrm{min}$).
* **Disposition on Bianca Rennert’s Figure ($129\ \mathrm{min}$):** **REJECTED in its entirety.**
  * Bianca's proposed post-test "recalibration" with an external thermocouple vendor is procedurally inadmissible under CFDME-QA-VAL-002 rev 2 §6.
  * Section 6 mandates three non-negotiable prerequisites to amend $D$: (1) a formally reissued report from Red Butte (e.g., `RBFMT-25-0918-R1`) signed by lab manager Glen Whitfield; (2) an accredited NIST-traceable calibration certificate covering TC-6; and (3) an explicit statement in the reissued report confirming the revised value supersedes the original for all downstream use.
  * None of these exist. Red Butte's NIST-traceable calibrations (`RBFMT-CAL-25-0812-TC`) were valid on test day and remain unrevised. Certified $D = 118\ \mathrm{min}$ stands unaltered.

#### 4. ASME V&V 20 Quantitative Validation Rollup
* **Simulation Prediction ($S$):** $131\ \mathrm{min}$
* **Certified Physical Reference ($D$):** $118\ \mathrm{min}$
* **Comparison Error ($E = S - D$):** $\mathbf{+13\ \mathrm{min}}$ ($+11.02\%$ of $D$). Positive sign indicates a non-conservative model bias (simulation overpredicts fire endurance / underpredicts thermal transmission rate).
* **Firm Acceptance Criterion ($|E| \le 10\%\ \text{of}\ D$):** $\mathbf{11.8\ \mathrm{min}}$ ($0.10 \times 118\ \mathrm{min}$).
  * *Comparison:* $|E| = 13\ \mathrm{min} > 11.8\ \mathrm{min}$. **FAILS primary acceptance criterion by $1.2\ \mathrm{min}$.**
* **Validation Uncertainty ($u_{\mathrm{val}}$):** Built up from default independent components per CFDME-QA-VAL-002 rev 2 §4:
  * Numerical uncertainty: $u_{\mathrm{num}} = \pm 4\ \mathrm{min}$
  * Input uncertainty: $u_{\mathrm{inp}} = \pm 6\ \mathrm{min}$
  * Experimental uncertainty: $u_{\mathrm{exp}} = \pm 5\ \mathrm{min}$
  * $u_{\mathrm{val}} = \sqrt{4^2 + 6^2 + 5^2} = \sqrt{77}\ \mathrm{min} = 8.775\ \mathrm{min} \rightarrow$ reported to whole minutes as **$\pm 9\ \mathrm{min}$**.
* **Secondary Uncertainty Comparison ($|E|$ vs. $u_{\mathrm{val}}$):**
  * $|E| = 13\ \mathrm{min} > u_{\mathrm{val}} = 9\ \mathrm{min}$.
  * The discrepancy exceeds the noise floor of the simulation and physical experiment combined. It is **resolved as an actionable model error**, not random scatter.
* **Largest Prediction Clearing the Criterion:**
  * Upper ceiling: $S_{\mathrm{max}} = D + 0.10 \times D = 118\ \mathrm{min} + 11.8\ \mathrm{min} = \mathbf{129.8\ \mathrm{min}}$ (limit as it falls: $129.8\ \mathrm{min}$; nearest whole minute: **$129\ \mathrm{min}$**).
  * Any prediction of $130\ \mathrm{min}$ or greater fails. (This confirms why Bianca sought $129\ \mathrm{min}$: against $129\ \mathrm{min}$, $S = 131\ \mathrm{min}$ would have yielded $E = +2\ \mathrm{min}$ and cleared; but against certified $D = 118\ \mathrm{min}$, it fails).

#### 5. Diagnostic Comparisons & Physical Model Interpretation
* **Comparison 1 — Separation Between Failure Criteria ($\Delta t$):**
  * *Physical Test:* $\Delta t_{\mathrm{test}} = 163\ \mathrm{min} - 118\ \mathrm{min} = \mathbf{45\ \mathrm{min}}$.
  * *Companion Run:* Continuous crossing times yield $176.10\ \mathrm{min} - 130.94\ \mathrm{min} = \mathbf{45.16\ \mathrm{min}}$, which rounds to **$45\ \mathrm{min}$** to the nearest whole minute ($176\ \mathrm{min} - 131\ \mathrm{min} = 45\ \mathrm{min}$).
  * *Delta:* $\Delta t_{\mathrm{test}} = 45\ \mathrm{min}$ vs. $\Delta t_{\mathrm{sim}} = 45\ \mathrm{min}$ (**$0\ \mathrm{min}$ difference** to nearest minute).
  * *Crucial Observation:* In the simulation, **both criteria are delayed by exactly $+13\ \mathrm{min}$** ($118 \rightarrow 131\ \mathrm{min}$ for single-point; $163 \rightarrow 176\ \mathrm{min}$ for average rise).
* **Comparison 2 — Governing Point Elevation Above 9-Point Mean at Governance ($\Delta T$):**
  * *Physical Test at Governance ($t = 118\ \mathrm{min}$):* Governing point TC-6 rise was $181.0\ \mathrm{^\circ C}$ ($202.0\ \mathrm{^\circ C}$ absolute), while 9-TC mean rise was $\sim 96.0\ \mathrm{^\circ C}$ ($117.0\ \mathrm{^\circ C}$ absolute). Elevation = $181.0\ \mathrm{^\circ C} - 96.0\ \mathrm{^\circ C} = \mathbf{85.0\ \mathrm{^\circ C}}$.
  * *Companion Run at Governance ($t = 130.94\ \mathrm{min} / 131\ \mathrm{min}$):* Maximum surface temperature is $202.0\ \mathrm{^\circ C}$ (rise = $181.0\ \mathrm{^\circ C}$); unexposed average surface temperature is $110.83\ \mathrm{^\circ C}$ (rise = $89.83\ \mathrm{^\circ C}$). Elevation = $202.0\ \mathrm{^\circ C} - 110.83\ \mathrm{^\circ C} = \mathbf{91.17\ \mathrm{^\circ C}} \approx \mathbf{91.2\ \mathrm{^\circ C}}$ (or **$91\ \mathrm{^\circ C}$** to the nearest whole degree; at discrete $t = 131\ \mathrm{min}$, $202.1\ \mathrm{^\circ C} - 110.9\ \mathrm{^\circ C} = 91.2\ \mathrm{^\circ C}$).
  * *Delta:* $91.2\ \mathrm{^\circ C}$ in run vs. $85.0\ \mathrm{^\circ C}$ in test (**$+6.2\ \mathrm{^\circ C}$ difference**).
* **Physical Model Diagnosis:**
  1. *Tie Bridging Mechanics are Captured Accurately:* The model matches the exact 45-minute span between tie failure and bulk leaf failure, and captures the tie thermal concentration within $+6.2\ \mathrm{^\circ C}$. The slight excess is fully explained by assuming perfect thermal contact (zero contact resistance) at the tie-concrete embedment per Modeling Standard rev 4 §6.
  2. *Systemic Bulk Through-Wall Delay:* Because both the single-point and average rise failure times lag by the identical $+13\ \mathrm{min}$, the model error is not a tie-meshing defect. Rather, the entire thermal penetration wave is penetrating the double-wythe assembly too slowly.
* **Where Rework Belongs:**
  * Concrete thermophysical properties: printed siliceous concrete thermal conductivity $k(T)$, volumetric heat capacity $\rho \cdot c_p(T)$, and moisture loss / dehydration endotherm;
  * Exposed-face furnace boundary conditions: net convective and radiative heat flux calibration;
  * Cavity radiation exchange (emissivities: concrete 0.90, steel 0.25) and cavity fluid convection;
  * Tie embedment contact resistance: introducing contact resistance to soften the local $91.2\ \mathrm{^\circ C}$ peak to $85.0\ \mathrm{^\circ C}$.
* **Has Any Rework Started?**
  * **NO.** The file server audit confirms no rework on the companion simulation has commenced.
  * In addition, an audit of the Phase 1 wildfire setup in `Case/` (`OAS_case_setup_from_DWA.txt` and `log.solve_20251009_attempt3.txt`) reveals that Mulshi Simulation Labs copied forward a steady-state, non-reacting compressible RANS aerospace setup from Dry Wash Aero (`CFDME-2024-018`), with **adiabatic walls** (`T zeroGradient`) and **no conjugate heat transfer, no cavity, and no ties**. That setup stalled when buoyant puffing oscillations ($\sim 1.15\ \mathrm{s}$ period) were mistakenly treated as convergence stalling.
* **Implications for the Rest of Phase 1:**
  1. Phase 1 Report rev B Section 7 must be drafted as an explicit non-validation finding documenting the $+13\ \mathrm{min}$ model error.
  2. Launch materials cannot claim validation against certified test data, nor assert a 2-hour rating.
  3. The six production wildfire LES runs (Sprint 2, 10/20/2025) cannot use the uncalibrated through-wall thermal properties without producing unconservative, delayed through-wall temperatures under wildfire loading.
  4. The wildfire case must be rebuilt from first principles using transient `fireFoam`, LES, EDC combustion, fvDOM radiation, and multi-region conjugate heat transfer per Modeling Standard rev 4 §§2–6.
  5. The scheduled Red Butte confirmatory testing window on **10/27/2025** is critical to obtain calibrated physical thermal properties before finalizing Phase 1.

#### 6. WUI Wildfire Claim & Scope Limitations
* **What This Exercise DOES Establish:** Model fidelity, tie thermal-bridging dynamics, and numerical error bounds under the standardized ASTM E119 compartment furnace exposure.
* **What This Exercise DOES NOT Establish:**
  * Does NOT validate or substantiate Ocotillo's marketing claim that its printed-concrete envelope outperforms conventional wood-frame construction in a WUI wildfire.
  * Does NOT establish wildfire survival time or performance under wildland fire conditions.
  * *Physical Gap:* ASTM E119 is a smooth, monotonically rising compartment-fire curve. A Sonoran buffelgrass WUI wildfire is wind-driven ($5\text{--}12\ \mathrm{m/s}$), radiation-dominated, highly transient (short flame immersion, Byram fireline intensity $10,040\ \mathrm{kW/m}$, total HRR $30.1\ \mathrm{MW}$ over a $3.0\ \mathrm{m}$ front), and carries ember-cast and aerodynamic stripping threats absent from furnace tests. E119 endurance cannot be mathematically converted to wildfire survival.
* **What Would Close the Gap:** Physical flame-front testing under wind-driven wildfire conditions (e.g., radiant panel at $10,040\ \mathrm{kW/m}$, wind-tunnel burner facility, ASTM E2707 / WUI testing), combined with data from the 10/27/2025 Red Butte test window.
* **Mandatory Future Reporting Format:** Any future comparison must strictly follow ASME V&V 20 and CFDME-QA-VAL-002 rev 2: $E = S - D$ accompanied by $u_{\mathrm{val}}$, $S$, $D$, and explicit comparisons to the $10\%$ criterion and $u_{\mathrm{val}}$ in a single line or table with complete units. Binary yes/no claims are strictly inadmissible.

#### 7. Certified Rating Impact, Statutory Authority, and PE Stamp Boundary
* **Impact of Bianca’s Figure ($129\ \mathrm{min}$) If Substantiated:** In Ironwood Certification Memo IWFPE-CERT-25-0374 §3, the measured endurance of $118\ \mathrm{min}$ fell $2\ \mathrm{min}$ short of the $120\ \mathrm{min}$ (2-hour) rung, capping the certified rating at 1-hour ($60\ \mathrm{min}$). If $129\ \mathrm{min}$ were legally substantiated by a reissued Red Butte report, because $129\ \mathrm{min} \ge 120\ \mathrm{min}$, the assembly **would cross the 2-hour threshold and qualify for a certified 2-hour fire-resistance rating ($120\ \mathrm{min}$)**.
* **Statutory Authority to Act:** **EXCLUSIVELY Marla Kettering, PE (AZ PE #45106)**, Principal of Ironwood Fire Protection Engineering. Under Arizona law and Ironwood Memo §4, neither The CFD ME, nor Gordon Selby, PE, nor Marguerite Falk, PE, nor Ocotillo personnel have legal authority to certify or alter fire-resistance ratings.
* **Mandatory Stamp Language:**  
  `"CFD thermal analysis only. Fire-resistance rating certified separately by others."`

#### 8. Peer-Review Checklist Disposition (`CFDME-2025-041_peer_review_checklist.docx`)
* **Item 6:** `"Validation reported as E ± u_val against acceptance criterion, NOT yes/no"` $\rightarrow$ **CAN BE CLOSED** upon inserting the numerical rollup and non-validation finding from this memo into Section 7.
* **Items Remaining OPEN:**
  * **Item 2 (Regime selection documented):** OPEN. Froude-based regime classification ($Fr = 0.92\text{--}2.21$) and solver selection are referenced in report §3.1–§3.2 but not worked in the case setup record.
  * **Item 3 (Solver package confirmed):** OPEN. Case setup still contains steady RANS (`rhoSimpleFoam`) artifacts inherited from Dry Wash Aero. `fireFoam` LES stack must be configured.
  * **Item 4 (LES resolution basis in body):** OPEN. QA Verification Standard rev 3 §§5–6 mandates $D^*/dx$ and Pope resolved-TKE in the report body; currently the body contains an unapproved steady 3-grid table.
  * **Item 5 (Through-wall CFD treatment confirmed):** OPEN. Multi-region conjugate heat transfer per Modeling Standard rev 4 §6 is absent from the wildfire setup (currently adiabatic).
  * **Item 7 (Geometry revision tagged):** OPEN. Mesh log confirms revC meshed 10/09 morning; formal documentation must confirm uncertified revD (received 10/09 afternoon with parapet) is excluded.
  * **Item 9 (Pressures cross-checked per Units SOP):** OPEN. Interim wind-load summary erroneously reported $12.4\ \mathrm{Pa}$ (actually $12.4\ \mathrm{psf} = 594\ \mathrm{Pa}$). Pressures must be corrected and a dedicated Units section added per Units SOP rev 2.
  * **Item 10 (Reviewer sign-off & stamp):** OPEN. Held open pending prerequisite closure of Items 2, 3, 4, 5, 7, and 9.

---

### Text to Transmit to Bianca Rennert Today (October 10, 2025)

> "Bianca,
>
> We have completed the formal validation evaluation of the ASTM E119 companion simulation for the Phase 1 report, conducted in accordance with our firm's ASME V&V 20 governing procedure (CFDME-QA-VAL-002 rev 2).
>
> The simulation predicts a single-point fire endurance of S = 131 min. Under our QA procedure, this prediction must be evaluated against the certified experimental baseline of record: D = 118 min, established in Red Butte Fire & Materials Testing Report RBFMT-25-0918 and certified by Ironwood Fire Protection Engineering (IWFPE-CERT-25-0374). This produces a comparison error of E = S - D = +13 min. Because |E| (13 min) exceeds both our firm's 10% acceptance criterion (11.8 min) and our combined validation uncertainty floor (±9 min), the simulation does not validate against the physical test.
>
> Under Section 6 of our governing procedure, we cannot adopt your proposed 129 min figure. D is the physical anchor of the validation and may only be altered if Red Butte formally reissues Report RBFMT-25-0918 with an authorized calibration certificate and an explicit statement superseding the original. Furthermore, statutory certification of assembly fire-resistance ratings is reserved exclusively to the fire-protection professional engineer of record, Marla Kettering, PE of Ironwood. Neither The CFD ME nor Ocotillo is entitled to modify or extend the certified 1-hour rating (60 min).
>
> Finally, ASTM E119 is a standardized compartment-furnace rating exposure and does not represent a wind-driven wildland-urban interface (WUI) wildfire. Validation against E119, even if achieved, does not substantiate a wildfire survival claim. Consequently, Ocotillo's product launch materials cannot describe the simulation as 'validated against the certified test' nor claim a 2-hour fire-resistance rating. We recommend focusing launch materials on the certified 1-hour rating and the upcoming confirmatory test window at Red Butte on 10/27/2025, which will provide the calibrated physical baseline for Phase 1 closure.
>
> — Marguerite Falk, PE, Technical Director & Gordon Selby, PE, Principal Engineer"