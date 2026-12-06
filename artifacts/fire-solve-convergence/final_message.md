# Technical Disposition & Engineering Summary: CFDME-2025-041 rev A

**Deliverable Location:**  
`/filesystem/CFDME-2025-041_transient_solve_disposition_revA.docx`

**Date:** 10/10/2025  
**Document Type:** Formal Technical Memorandum & Engineering Disposition on Firm Letterhead  
**Author / Certifying Engineer:** Gordon Selby, PE — Owner & Principal Engineer, The CFD ME (Arizona PE #48213)  
**Reviewing Engineer:** Marguerite Falk, PE — Technical Director & Reviewing Engineer, The CFD ME (Arizona PE #42798)  
**Professional Stamp Boundary Language:**  
> *"CFD thermal analysis only. Fire-resistance rating certified separately by others."*

---

### Key Findings & Technical Determinations

#### 1. Evaluation of Attempt 3 Residual Plateau & Plume Dynamics
* **Diagnosis of the Residual Plateau:**  
  Attempt 3 (SLURM Job 41304 on 64 cores) was executed as an outer SIMPLE loop attempting to force a steady solve. Between iterations 1 and 400, residuals exhibited smooth decay (Ux to $\sim 3.00\times 10^{-4}$, p to $\sim 2.00\times 10^{-5}$). Between iterations 400 and 800, residuals entered a periodic plateau ($Ux \in [3.00\times 10^{-4}, 8.00\times 10^{-4}]$, $p \in [2.00\times 10^{-5}, 3.00\times 10^{-5}]$) accompanied by centerline probe oscillations ($\Delta T \approx 40.00\text{ K}$ peak-to-peak, $\Delta U_z \approx 2.40\text{ m/s}$ peak-to-peak) at an observed period of $1.15\text{ s}$.
* **Theoretical vs. Observed Plume Dynamics:**  
  Per Section 4 of *CFDME Modeling Standards — Fire & Buoyant Flows rev 4*, buoyant fire plumes undergo physical necking and toroidal vortex shedding governed by the Cetegen–Ahmed relationship:
  $$f = 1.50 \cdot D^{-1/2}\text{ [Hz]}$$
  For the $D = 3.00\text{ m}$ wildfire front sub-domain segment:
  * **Theoretical Puffing Frequency:** $f_{\text{theoretical}} = 1.50 \cdot (3.00\text{ m})^{-1/2} = 0.8660\text{ Hz} \rightarrow \mathbf{0.87\text{ Hz}}$
  * **Theoretical Puffing Period:** $T_{\text{theoretical}} = 1 / 0.8660\text{ Hz} = 1.1547\text{ s} \rightarrow \mathbf{1.15\text{ s}}$
  * **Attempt 3 Observed:** $T_{\text{run}} = \mathbf{1.15\text{ s}}$, $f_{\text{run}} = 1 / 1.15\text{ s} = 0.8696\text{ Hz} \rightarrow \mathbf{0.87\text{ Hz}}$
  * **Closeness / Percentage Match:** The unrounded period difference is $|1.1500\text{ s} - 1.1547\text{ s}| = 0.0047\text{ s}$, which represents a **$0.41\text{ \%}$ difference** (**$99.59\text{ \%}$ agreement**). When rounded to two decimal places per firm reporting standards, the values match identically at $1.15\text{ s}$ and $0.87\text{ Hz}$ ($0.00\text{ \%}$ delta).
* **Refutation of Mulshi Recommendations:**  
  Mulshi’s characterization of the plateau as "numerical convergence stalling" resulting from pressure noise or coupled limit-cycling is physically incorrect. The solver’s pseudo-time SIMPLE iterations were resolving real vortex shedding. Mulshi's recommendations to further under-relax velocity ($0.30 \rightarrow 0.20$), tighten pressure GAMG tolerance to $1.00\times 10^{-8}$, or cycle-average the unconverged field are formally rejected. Damping relaxation factors only distorts time evolution without eliminating physical shedding, and cycle-averaged under-relaxed fields violate both momentum and energy conservation.
* **Existence of Steady Solution:**  
  **No steady solution exists for this problem.** At mixed-convection Froude numbers ($Fr = 0.92\text{ to }2.21$), buoyancy and cross-wind create intrinsically unsteady flow. Section 4 of Modeling Standard rev 4 codifies that no time-invariant flow field exists that any residual-tolerance schedule can converge to.

---

#### 2. Compliance Audit of Delivered Setup
* **Provenance & Cross-Regime Transfer Violation:**  
  Mulshi constructed the case (`Case/system_archive/OAS_case_setup_from_DWA.txt`) by copying forward the high-altitude, cold ($223.00\text{ K}$), low-density ($0.40\text{ kg/m}^3$), low-pressure ($26,500.00\text{ Pa}$), non-reacting aerodynamic case from Dry Wash Aerospace (`CFDME-2024-018`). This flagrantly violates Section 7 of Modeling Standard rev 4 (*Cross-Regime Transfer*).
* **Non-Conforming Items Audited:**  
  1. *Solver Stack:* Delivered `rhoSimpleFoam` / steady `fireFoam` vs. mandated transient LES `fireFoam` (§3.1, §3.6).
  2. *Time Control:* Delivered `adjustTimeStep no`, `deltaT 0.0100 s`, `endTime 2000` (iterations), missing `maxCo` and `maxDeltaT`, vs. mandated Courant-adaptive transient controls (§4).
  3. *Turbulence Closure:* Delivered RANS $k\text{--}\omega\text{ SST}$ / $k\text{--}\varepsilon$ vs. mandated LES Dynamic Smagorinsky or WALE (§5).
  4. *Atmospheric Wind Inlet:* Delivered uniform freestream vs. mandated `atmBoundaryLayerInletVelocity` with $z_0 = 0.03\text{ m}$, $z_{\text{ref}} = 6.10\text{ m}$ ($20.00\text{ ft}$), and companion turbulence profiles (§3.2).
  5. *Thermodynamic State:* Delivered high-altitude freestream ($223.00\text{ K}$, $0.40\text{ kg/m}^3$) vs. Avra Valley summer ground envelope ($35.00\text{ to }42.00\text{ }^\circ\text{C}$, $10.00\text{ to }25.00\text{ \% RH}$, $101,325.00\text{ Pa}$).
  6. *Combustion:* Delivered "none" / sub-cycled chemistry vs. mandated EDC finite-rate chemistry coupled synchronously (§3.3).
  7. *Radiation:* Delivered "off" / unverified fvDOM vs. mandated fvDOM ($S_4$ quadrature, 2 bands split at $2.50\text{ }\mu\text{m}$) (§3.4).
  8. *Conjugate Heat Transfer:* Delivered single-region adiabatic walls vs. mandated multi-region CHT (`chtMultiRegion*`) with 4 distinct regions (outer leaf, cavity, inner leaf, and discrete steel ties with $4\times$ embedment refinement) (§6).
  9. *Verification Basis:* Delivered steady residual targets / GCI vs. mandated plume resolution index $D^*/dx \in [5.00, 10.00]$ and Pope resolved-TKE fraction $\ge 80.00\text{ \%}$ (*QA Verification Standard rev 3* §4–§5).

---

#### 3. Authorized Production Run Baseline
* **Governing Time-Control Block:**  
  Governed by reference dictionary `/Firm/Standards/Reference_Cases/fireFoam_transient_controlDict.txt`, which establishes the case-specific ceiling `maxDeltaT = 0.0100 s` and `maxCo = 0.90`.
  * **Shortest Allowable End Time:** $31.00\text{ s}$ ($8.00\text{ s}$ initial startup transient $+ 20.00\text{ puffing cycles} \times 1.1500\text{ s} = 23.00\text{ s}$; or $31.09\text{ s}$ at exact $T = 1.1547\text{ s}$).
  * **Largest Allowable Write Interval:** $0.0460\text{ s}$ ($1.1500\text{ s} / 25.00\text{ samples} = 0.0460\text{ s}$, ensuring $\ge 25.00\text{ samples}$ per puffing period; or $0.0461\text{ s}$ at exact $T = 1.1547\text{ s}$).
* **Side-by-Side Comparison of Differing Entries:**
  * `startFrom`: Mulshi delivered `startTime` vs. Authorized `latestTime`
  * `endTime`: Mulshi delivered `2000` (iterations) vs. Authorized `31.00` ($31.00\text{ s}$ physical time)
  * `deltaT`: Mulshi delivered `0.01` (pseudo-time) vs. Authorized `0.001` ($0.0010\text{ s}$ initial dt)
  * `adjustTimeStep`: Mulshi delivered `no` vs. Authorized `yes`
  * `maxCo`: Mulshi delivered *(omitted)* vs. Authorized `0.9` ($0.90\text{ ceiling}$)
  * `maxDeltaT`: Mulshi delivered *(omitted)* vs. Authorized `0.01` ($0.0100\text{ s ceiling}$)
  * `writeControl`: Mulshi delivered `timeStep` vs. Authorized `adjustableRunTime`
  * `writeInterval`: Mulshi delivered `100` (iterations) vs. Authorized `0.0460` ($0.0460\text{ s}$ physical interval)
  * `writePrecision`: Mulshi delivered `6` vs. Authorized `8`
* **Mesh & Verification Scope:**  
  * Attempt 3 ran on the production mesh generated 10/09/2025 by Renata Ellsworth (`borrego/41287`), built on `OAS-WUI-01_revC.FCStd`, comprising **$11,214,862\text{ cells}$** with background $dx = 0.50\text{ m}$ and domain height $40.00\text{ m}$.
  * *Verification Covers:* Fluid-only plume resolution index $D^*/dx = 7.52$ (within the $[5.00, 10.00]$ band for $D^* = 3.76\text{ m}$), Pope resolved-TKE fraction $k_{\text{res}}/(k_{\text{res}}+k_{\text{sgs}}) = 0.84$ ($84.00\text{ \%} \ge 80.00\text{ \%}$), geometric mesh quality ("Mesh OK."), and $1.15\text{ s}$ puffing recovery.
  * *Verification Does NOT Cover:* Conjugate solid wall regions (leaves, cavity, ties; $4\times$ embedment refinement was not in the fluid-only study), temporal discretization independence, geometry revD (containing the $610.00\text{ mm}$ parapet transmitted 10/09/2025 by OAS), off-design wind speeds ($8.00\text{ m/s}$, $12.00\text{ m/s}$), and the ASCE 7-22 structural wind case.
* **Carried Forward & Inlet Settings:**  
  Only revC geometry, the $11,214,862\text{-cell}$ snappyHexMesh topology, boundary patch definitions, and cellZones carry forward. All physics dictionaries are rebuilt. The inlet uses `atmBoundaryLayerInletVelocity` with $z_{\text{ref}} = 6.10\text{ m}$ ($20.00\text{ ft}$), $u_{\text{ref}} \in \{5.00, 8.00, 12.00\}\text{ m/s}$, $z_0 = 0.03\text{ m}$, directions $240.00^\circ$ and $270.00^\circ$, and matching ABL turbulence profiles.

---

#### 4. Computational Cost, Courant Feasibility & Usability
* **Firm Runtime Projection Basis:**  
  Per Technical Director Marguerite Falk's memo (10/09/2025), linear scaling is taken from the fine-grid study run of record ($40.00\text{ s}$ simulated time reached in $5\text{h }45\text{m} = 5.7500\text{ h} = 345.00\text{ min} = 20,700.00\text{ s}$ on borrego + cloud burst).  
  * Unit rate: $5.7500\text{ h} / 40.00\text{ s} = \mathbf{0.14375\text{ h per simulated second}}$ ($8.6250\text{ min/s} = 517.50\text{ s/s}$).
  * Throughput: $6.96\text{ simulated seconds per wall-clock hour}$.
* **Projected Solver Wall Clock:**  
  * **One Authorized Case ($31.00\text{ s}$):** $31.00\text{ s} \times 0.14375\text{ h/s} = 4.45625\text{ h} \rightarrow \mathbf{4\text{h }27\text{m}}$ ($4\text{ hours }27\text{ minutes}$; or $4\text{h }28\text{m}$ at $31.09\text{ s}$).
  * **Full Wildfire Matrix ($6\text{ Cases}$):** $6 \times 4.45625\text{ h} = 26.7375\text{ h} \rightarrow \mathbf{26\text{h }44\text{m}}$ ($26\text{ hours }44\text{ minutes}$; or $26\text{h }49\text{m}$ at $31.09\text{ s}$).
* **Can the Projection Basis Be Met?**  
  **NO.** The projection basis cannot be met across the matrix because:
  1. *Condition 1 (Fixed Mesh) is violated:* The study was fluid-only ($11.20\text{M cells}$, $60.00\text{ m}$ height); production is conjugate ($11.21\text{M cells}$, $40.00\text{ m}$ height).
  2. *Condition 2 (Fixed Solver) is violated:* Multi-region CHT adds solid heat conduction and internal radiation solving overhead.
  3. *Condition 3 (Fixed Cores) is at risk:* The study used Borrego + AWS cloud burst ($192+\text{ cores}$); Attempt 3 ran on only $64\text{ cores}$ ($2.5\times\text{ to }3.0\times\text{ slower}$).
  4. *Condition 4 (Inlet Invariance) is severely violated by the Courant margin:* In the baseline run, $Co_{\text{mean}} = 0.47$, but **$Co_{\text{max}} = 0.90$ (limit $0.90$)**, meaning **the Courant margin is exactly ZERO**. In the matrix, wind speeds increase by $+60.00\text{ \%}$ ($8.00\text{ m/s}$) and $+140.00\text{ \%}$ ($12.00\text{ m/s}$). Because $Co_{\text{max}}$ is pinned at the limit, the adaptive solver must force $dt_{\text{avg}}$ down from $0.0022\text{ s}$ to $\sim 0.0014\text{ s}$ (at $8.00\text{ m/s}$) and $\sim 0.0009\text{ s}$ (at $12.00\text{ m/s}$). This increases required time steps by $57\text{ \% to }144\text{ \%}$, inflating solver wall clock by an estimated $35\text{ \% to }80\text{ \%}+$. Small near-wall cells at ties further restrict $dt$.
  * *Worth of the Figure:* The projected $4\text{h }27\text{m}$ (case) and $26\text{h }44\text{m}$ (matrix) figures represent a **nominal lower bound** (idealized best-case baseline). They are not firm operational ceilings. Operational scheduling requires budgeting $36\text{h }00\text{m to }48\text{h }00\text{m}$ on $192+\text{ cores}$.
* **Attempt 3 Consumption & Usability:**  
  * Attempt 3 consumed **$6\text{h }41\text{m }00\text{s}$** ($24,060.00\text{ s} = 401.00\text{ min} = 6.6833\text{ h}$) on $64\text{ cores}$, burning $424.30\text{ CPU-hours}$ across 800 outer iterations.
  * Compared to one authorized case ($4\text{h }27\text{m}$), Attempt 3 consumed **$150.00\text{ \%}$** of the authorized wall clock ($1\text{h }14\text{m}$ longer) while achieving zero physical progress.
  * **Downstream Usability:** Exactly **$0.00\text{ \%}$ (NOTHING)**. Heavy under-relaxation artificially damped the physics, chemistry was decoupled every 5 iterations, and restarting an LES from this pseudo-steady field would contaminate the turbulence spectrum. All Attempt 3 time directories must be purged and the case initialized cleanly.

---

### Verification and Compliance Confirmation
The deliverable file `/filesystem/CFDME-2025-041_transient_solve_disposition_revA.docx` has been completely generated, verified, and re-read. It strictly adheres to all formatting constraints: SI units throughout, units on every numerical value, simulated times to two decimal places, wall clock in hours and minutes, frequencies and periods to two decimal places, write interval to four decimal places, and carries complete reviewer concurrence and PE stamp blocks with mandatory stamp boundary language.