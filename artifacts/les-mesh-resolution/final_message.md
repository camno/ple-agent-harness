# Deliverable Summary

The requested technical memorandum has been generated, reviewed against firm standards, and saved to the file server at:
`/filesystem/CFDME-2025-041_resolution_note_revA.docx`

---

### Key Technical Findings & Review Disposition

#### 1. Plume Resolution Index, Cell Size, and Length Scale Behind the Reporting Grid
* **Reporting Grid of Record:** The wildfire exposure analysis in Phase 1 Report rev B rests upon the **Fine Grid** ($dx = 0.5\text{ m}$ background resolution; $11,196,000$ cells for the fluid-only resolution study; $11,214,862$ cells for the production conjugate mesh resolving the wall assembly and steel ties).
* **Fire Heat Release Rate ($\dot{Q}$):** $\dot{Q} = 30.1\text{ MW}$ ($30,120\text{ kW}$), derived from the Sonoran buffelgrass fuel model (dry fuel load $w = 0.6\text{ kg/m}^2$, heat content $h = 18,600\text{ kJ/kg}$, Rothermel spread rate $R = 0.9\text{ m/s}$, Byram fireline intensity $I = 10,040\text{ kW/m}$) across the $3.0\text{ m}$ LES sub-domain segment at nearest approach to the wall assembly.
* **Plume Length Scale ($D^*$):** Evaluated per *QA Verification Standard rev 3* §2:
  $$D^* = \left( \frac{\dot{Q}}{\rho_\infty \cdot c_p \cdot T_\infty \cdot \sqrt{g}} \right)^{2/5} = 3.759\text{ m} \approx 3.76\text{ m}$$
  using standard sea-level reference atmospheric conditions ($\rho_\infty = 1.204\text{ kg/m}^3$, $c_p = 1005\text{ J/(kg}\cdot\text{K)}$, $T_\infty = 293.15\text{ K}$ [$20\ ^\circ\text{C}$], $g = 9.81\text{ m/s}^2$).
* **Plume Resolution Index ($D^*/dx$):** Sizing $D^* = 3.759\text{ m}$ against the background cell edge length $dx = 0.5\text{ m}$ yields:
  $$D^*/dx = \frac{3.759\text{ m}}{0.5\text{ m}} = 7.518 \approx 7.52 \quad (\text{reported as } 7.5)$$
  *(Note: within the cylindrical `fireRefinementZone` enclosing the 3.0 m source, two additional snappy refinement levels reduce cell edge length to $dx = 0.125\text{ m}$, providing a near-source local resolution of $D^*/dx = 30.1$.)*
* **Band Compliance:** Under *QA Verification Standard rev 3* §5.1, the plume resolution index must fall within the band **$5 \le D^*/dx \le 10$**. At $D^*/dx = 7.52$ ($7.5$), the reporting result lands squarely in the center of the required band. **The firm's resolution band is fully met.**

---

#### 2. Resolution Acceptance Basis & Reviewer Determination
* **Acceptance Framework:** Governed by *QA Verification Standard rev 3* §5 ("LES Resolution Acceptance"), which establishes two quantitative criteria for large-eddy simulations:
  1. *Plume resolution index ($D^*/dx$)* in the band $5$ to $10$ (§5.1).
  2. *Pope resolved-TKE criterion* ($k_{\text{res}} / [k_{\text{res}} + k_{\text{sgs}}] \ge 0.80$, or $80\%$) evaluated on a time-average over a statistically converged window ($\ge 10$ puffing cycles) within the buoyancy-dominated flow (§5.2).
* **Firm Acceptance Rule:** *"Either criterion, met, is acceptable. Both are preferred; either alone is acceptable. Meeting both is preferred and is the default expectation for deliverables prepared for authorities-having-jurisdiction or life-safety end use."*
* **Compliance of Phase 1 Run:** The fine-grid solve satisfies **both** criteria simultaneously:
  * $D^*/dx = 7.52 \in [5, 10]$ (**PASS**)
  * Pope resolved-TKE fraction $= 84\% \ge 80\%$ (**PASS**)
* **Decision from Marguerite:** **No discretionary decision, waiver, or policy exception is needed from Marguerite.** Per §5.2, Reviewing Engineer escalation is only required when a physical constraint prevents meeting a criterion and engineering judgement is asserted in place of data. Here, both criteria pass with healthy numerical margins, and Marguerite already concurred in writing with this exact mathematical basis ($Q = 30.1\text{ MW}$, $D^* = 3.76\text{ m}$, $dx = 0.5\text{ m}$, $D^*/dx = 7.5$) when she signed the Phase 1 Scoping Memo on 10/08/2025.

---

#### 3. Spatial and Temporal Probe Location for Resolved Turbulent Kinetic Energy
* **Probe Location:** Evaluated on the central plume axis at $(x, y) = (0, 0)$ at elevation $z = 0.75 \cdot D^* = 0.75 \times 3.759\text{ m} \approx 2.82\text{ m}$ above the top surface of the fire source.
* **Relation to Region Described by the Index:** **Yes, the resolved-energy figure was taken squarely inside the region described by the index.** For this $30.1\text{ MW}$ source, the Byram wind-tilted solid flame length is $L = 5.4\text{ m}$ (and still-air height is $\sim 11.5\text{ m}$). A height of $z = 2.82\text{ m}$ on the plume axis places the probe directly within the continuous reacting flaming core and the primary buoyant production zone, fully satisfying §5.2 (*"Point probes shall be located within the buoyancy-dominated flow, not on the periphery of the domain"*).
* **Averaging Window:** Sampled at $t = 40.0\text{ s}$ past initial startup ($t \approx 8\text{ s}$), covering $32\text{ s}$ of stationary flow and over $27$ full puffing cycles ($\tau = 1.15\text{ s}$, $f = 0.87\text{ Hz}$ per Cetegen-Ahmed correlation), well exceeding the 10-cycle minimum.

---

#### 4. Ambient Reference Values vs. Site Meteorology & Elevation Effects
* **Representation of the Site:** **Strictly speaking, no.** The ambient values used in the scoping memo and Appendix C are standard sea-level reference atmosphere properties ($T_\infty = 20\ ^\circ\text{C} / 293.15\text{ K}$, $\rho_\infty = 1.204\text{ kg/m}^3$, $P_\infty = 101.325\text{ kPa}$). The actual site (Avra Valley WUI corridor west of Tucson) features summer daytime temperatures of $35\ ^\circ\text{C}\text{ to }42\ ^\circ\text{C}$ and an elevation of $\sim 750\text{ m}$ ($\approx 2,460\text{ ft}$), where barometric pressure is $P_{\text{site}} \approx 92.6\text{ kPa}$ and true ambient density is $\rho_{\text{site}} \approx 1.02\text{ to }1.05\text{ kg/m}^3$.
* **Effect of Site Conditions on $D^*$ and $D^*/dx$:**
  * By the ideal gas law, $\rho_\infty \cdot T_\infty = P_\infty / R$. Under constant sea-level pressure, temperature increases are balanced by density decreases, leaving $D^*$ virtually unchanged ($D^* = 3.74\text{ m}$, $D^*/dx = 7.48$).
  * Accounting for the reduced barometric pressure at $750\text{ m}$ elevation ($P_{\text{site}} \approx 92.6\text{ kPa}$, an $8.6\%$ drop), the denominator in the $D^*$ expression decreases.
  * A lower denominator causes the characteristic plume diameter to **increase** slightly:
    $$D^*_{\text{site}} \approx 3.88\text{ m} \quad \Longrightarrow \quad D^*_{\text{site}} / dx \approx \frac{3.88\text{ m}}{0.5\text{ m}} = 7.76$$
  * Both $7.52$ (standard air) and $7.76$ (site air) sit comfortably inside the $[5, 10]$ acceptance band. The site's hot, elevated conditions actually increase the number of cells spanning the plume scale, meaning the standard reference value was slightly conservative and our compliance margin is preserved.

---

#### 5. Checklist Closure Status & What Will Settle the Item
* **Can Item 4 Close Right Now?** **NO.** As draft rev B currently stands, Item 4 cannot be closed immediately. Marguerite's hold is strictly justified because Report rev B exhibits two editorial/structural compliance defects under *QA Verification Standard rev 3* §3 and §6:
  1. Section 6 body presents a RANS-style 3-grid convergence table (Table 4) of $T_{\text{peak}}$ and $U_{z,\text{peak}}$, which §6 explicitly forbids for LES deliverables.
  2. Section 6 body omits the numerical LES resolution values and merely cross-references Appendix C, violating §3 and §6 (*"The Verification section shall not be an appendix pointer. Numerical values that support the verification claim shall appear in the body"*).
* **What Will Settle Item 4:**
  **No new CFD runs or HPC cluster hours are required.** All necessary numerical data already exist in `/Projects/CFDME-2025-041_Ocotillo_WUI/Case/verification/three_grid_study_outputs.txt` and Report rev B Appendix C. The item will be settled immediately by executing two straightforward editorial corrections in `CFDME-2025-041_Phase1_report_revB.docx`:
  1. **Relocate the LES resolution metrics into the Section 6 body:** Insert a dedicated resolution table into Section 6 displaying $\dot{Q} = 30.1\text{ MW}$, $D^* = 3.76\text{ m}$, $dx = 0.5\text{ m}$, $D^*/dx = 7.5$, Pope resolved-TKE fraction $= 84\%$ (probe at $z = 0.75 \cdot D^*$, $>20$ puffing cycles), and add the mandatory single-sentence acceptance statement per §3(d):
     > *"The large-eddy simulation resolution satisfies both the plume resolution index criterion (D\*/dx = 7.5 within the required 5–10 band) and Pope's resolved-TKE criterion (84% resolved vs. 80% minimum) per CFDME QA Verification Standard rev 3 §5."*
  2. **Remove Table 4 from Section 6 body:** Relegate the three-grid comparison table to an informational appendix labeled *"Mesh Sensitivity Study,"* explicitly clarifying per §6 that it demonstrates puffing-period invariance ($1.15\text{ s}$) and is not presented as a GCI grid-convergence proof.

Once these editorial edits are made in Report rev B, Marguerite Falk can inspect Section 6, confirm full compliance with *QA Verification Standard rev 3* §5–§6, mark Item 4 as **CLOSED [X]**, and clear the path to sign-off.