### Executive Summary of Deliverables and Key Findings

As Adrian Vance, PE, Project Engineer (Structural/Geotechnical) for Thelbridge Project Management Services (Owner's Representative), I have completed the engineering verification review of **Item 048** on the Package A Review Comment and Verification Register. 

The deliverable has been saved to the exact requested path:
**`/filesystem/Thelbridge_Verification_Memo_Item048_BlockB.docx`**

The Package A Verification Register (`/filesystem/Birchwood/PackageA/00_Program/Thelbridge_Verification_Register_PkgA.xlsx`) has also been updated to record the formal disposition under A. Vance, dated 07/20/2026, keeping the item **Open**.

---

### Key Findings and Working Behind the Verification Determination

#### 1. Context and Submittal Basis
* **Register Item 048** falls due on **07/20/2026**. It governs the delegated temporary Support of Excavation (SOE) for the deep plant-room excavation beneath Block B (working grade El. 750.0 to subgrade El. 726.0, exposed height $H = 24.0\text{ ft}$).
* Kesterline Engineering, PC submitted Submittal 31-SH-B Rev.1 (sealed 06/11/2026 by Byron A. Halvard, PE), which assumed a dry excavation relying on Dewatering Plan 31-DW-A Rev.1. Because 31-DW-A was explicitly limited to Block A and excluded Block B, Kesterline supplemented Rev.1 with **Revision 2 Engineering Supplement KE-L-2026-0713** (dated 07/13/2026), withdrawing the dry assumption and presenting revised calculations for relief-well depressurization, base heave, layered lateral loading, sheet-pile toe embedment, tieback ground anchors, sheet-pile flexure, and wall deflection triggers.
* **Formal Verification Disposition:** **`NOT VERIFIED`**.

---

#### 2. Evaluation of Design Checks: Carried Forward vs. Not Carried Forward

| Design Element / Check | Governing Demand & Condition | Capacity & Performance Evaluation | Status / Disposition |
| :--- | :--- | :--- | :--- |
| **R2.1: Active Relief-Well Depressurization** | 4 × 8-in wells outside sheet line; target drawdown $\Delta h = 11.5\text{ ft}$ (El. 738.0 to $\le 726.5$) | Concept only. Lacks hydrogeologic modeling, pumping flow rates, standby pump/generator redundancy (Spec 31 23 19), and Ohio EPA NPDES permits. | **CANNOT BE CARRIED FORWARD** |
| **R2.2: Excavation Base Heave Stability** | 6.0 ft clay plug ($W = 720\text{ psf}$, $0.9W = 648\text{ psf}$ per DBM §6.2); uplift $u = 405.6\text{ psf}$ (pumped) | At controlled head El. 726.5, $FS = 1.60 \ge 1.50$. But at ambient head El. 738.0 (upon power/pump failure), $u = 1,123.2\text{ psf}$, yielding $FS = 0.58 \ll 1.0$ (catastrophic blowout). Stop-work trigger at El. 727.0 drops $FS$ to $1.48 < 1.50$. | **CANNOT BE CARRIED FORWARD** |
| **R2.3: Layered Effective-Stress & Hydrostatic Loading** | Surcharge $q = 250\text{ psf}$; SP-SM Fill ($\gamma = 118\text{ pcf}, \phi' = 32^\circ$); CL Clay ($\gamma = 120\text{ pcf}, \phi' = 26^\circ$); phreatic WT at El. 742.0; drained subgrade El. 726.0 | Total driving thrust $P_A = 19,610\text{ lb/ft}$ ($P_{\text{soil}} = 11,622.8\text{ lb/ft}$, $P_w = 7,987.2\text{ lb/ft}$); driving moment $M_D = 237,293\text{ ft-lb/ft}$ about anchor at El. 745.5. Overburden at subgrade $\sigma_{v0} = 3,106\text{ psf}$. Mechanically verified. | **CARRIED FORWARD AS IT STANDS** |
| **R2.4: Sheet-Pile Toe Embedment Analysis** | Embedment $D = 6.5\text{ ft}$ (tip El. 719.5); driving moment $M_D = 237,293\text{ ft-lb/ft}$; required $FS \ge 1.50$ | Uses fabricated $s_u = 1,400\text{ psf}$ to claim $p_n = 2,494\text{ psf}$ and $FS = 1.55$. At logged site strength ($s_u = 900\text{ to }1,100\text{ psf}$, mean $1,000\text{ psf}$ per GIR §6.3), actual $p_n = 494\text{ to }1,294\text{ psf}$, producing **$FS_{\text{toe}} = 0.31\text{ to }0.81 \ll 1.0$** (immediate rotational kick-out failure; requires $s_u \ge 1,378\text{ psf}$ for $FS = 1.50$). Furthermore, tip at El. 719.5 punches 0.5 ft through the clay aquitard into the artesian aquifer, breaching the aquitard seal in direct violation of GIR §9.6. | **CANNOT BE CARRIED FORWARD** |
| **R2.5: Tieback Ground Anchor Design** | Tendon at El. 745.5, angle $20^\circ$, 25 ft free / 24 ft bond; design load $T = 56.2\text{ kips}$ at 6 ft centers | Bond zone (El. 736.95 to 728.74) is entirely within normally-consolidated CL clay. Adopting presumptive $\tau_{\text{bond}} = 20\text{ psi}$ ($2,880\text{ psf}$) from FHWA-IF-99-015 Table 4 (which applies only to cohesionless sands/gravels) exceeds the soil's undrained shear strength ($s_u \approx 6.9\text{ psi}$) by 288%. True cohesive bond ($\tau \approx 5\text{ psi}$) yields $Q_{\text{ult}} = 27.1\text{ to }37.7\text{ kips}$ ($FS = 0.48\text{ to }0.68 \ll 1.0$), resulting in creep and pullout failure under proof testing ($74.8\text{ kips}$). Corrected anchor demand (under realistic toe resistance) is $100.5\text{ kips}$. | **CANNOT BE CARRIED FORWARD** |
| **R2.6: Sheet-Pile Structural Flexure** | PZ-35 Grade 50 ($S_x = 48.5\text{ in}^3/\text{ft}$, $M_{\text{allow}} = 121.2\text{ kip-ft/ft}$); Kesterline reports $M_{\text{max}} = 62.4\text{ kip-ft/ft}$ ($FS = 1.94$) | Flexural demand was derived assuming the understated anchor reaction $T_h = 8,803\text{ lb/ft}$ and unachievable toe resistance. Under realistic boundary conditions and load redistribution ($T_h > 14,000\text{ lb/ft}$), span moment reaches $136.9\text{ to }159.4\text{ kip-ft/ft}$, exceeding allowable capacity ($FS = 0.76\text{ to }0.88$, overstressing the steel). | **CANNOT BE CARRIED FORWARD AS IT STANDS** |
| **R2.7: Wall Deflection & Action Limits** | Predicted $\delta_{\text{max}} = 1.3\text{ in}$ vs. allowable $H/200 = 1.44\text{ in}$; stop-work trigger at piezometer head $> \text{El. } 727.0$ | Deflection calculation assumes rigid anchor and fixed toe, ignoring anchor creep in clay and toe rotation. The El. 727.0 trigger allows base heave $FS$ to erode to $1.48 < 1.50$ before work stops. | **CANNOT BE CARRIED FORWARD AS IT STANDS** |

---

#### 3. Impact of the Released Excavation on Permanent Work Already Built at Block B
Extensive permanent substructure work is already installed at Block B: (1) 12 ft of engineered structural fill (El. 738.0 to 750.0); (2) 48 driven 16-in closed-end pipe piles (tips El. 686–690 in the deep SW-GW aquifer); (3) 3.0-ft thick continuous reinforced concrete basement mat (underside El. 731.5, top El. 734.5) poured on 01/12/2026; and (4) basement perimeter walls and Level-2 deck concrete placed in May–June 2026.

Releasing the excavation under the proposed scheme would impose severe structural damage:
1. **Destruction of Pile Shaft Resistance:** Pile design CB-GEO-004 credits $Q_{s,\text{upper}} = 85\text{ kips}$ of ultimate shaft resistance along the upper 30 ft of each pile (El. 750.0 to 720.0). Excavating to El. 726.0 strips 24 ft of embedment, reducing ultimate capacity from 480 kips to 395 kips and allowable capacity to 197.5 kips, leaving virtually zero margin over the 180 kip service load.
2. **Unbraced Pile Length:** Piles within the pit become 24-ft tall unsupported steel columns subject to unbraced Euler buckling and construction equipment impact.
3. **Massive Downdrag Induced by Aquifer Depressurization:** Lowering the confined aquifer head by 11.5 ft increases effective vertical stress by $\Delta \sigma' = 718\text{ psf}$ ($\gamma_w \times 11.5\text{ ft}$), accelerating virgin consolidation of the normally-consolidated CL clay aquitard. As the settling clay drags down on the end-bearing piles, it converts upper friction into hundreds of kips of additional downward downdrag, threatening pile plunge failure.
4. **Basement Mat Differential Settlement and Waterproofing Rupture:** The regional cone of depression from relief-well pumping extends beneath the completed basement mat (El. 731.5) and adjacent Block C spread footings. Resulting differential settlements will exceed the 0.5 in contract limit, cracking the 3.0-ft raft mat, tearing positive-side waterproofing membranes (Sheet A-501), and rupturing hydrophilic waterstops at construction joints B-2, F-2, and K-5.
5. **Basal Piping and Loss of Ground Beneath the Mat:** Driving sheet piles to El. 719.5 punctures the confining aquitard directly adjacent to the mat foundation, creating a conduit for artesian piping and loss of ground beneath the building.

---

#### 4. Mandatory Deliverables Required Before Excavation Can Start
1. **Delegated Shoring Designer (Kesterline Engineering, PC):** Submittal 31-SH-B Rev.3, containing:
   * Corrected toe embedment using logged site shear strength ($s_u = 900\text{ to }1,100\text{ psf}$) achieving $FS \ge 1.50$.
   * Sheet-pile tip terminating strictly above El. 720.0 within the clay to preserve the aquitard seal.
   * Redesigned lateral support replacing clay tiebacks with internal bracing/rakers or anchors in competent strata with realistic bond stresses ($\tau \le 5\text{ psi}$) and creep testing per PTI DC35.1.
   * Structural re-check of PZ-35 sheet piles and walers, and revised deflection and trigger criteria ($\le \text{El. } 726.5$).
2. **General Contractor (Rowan Bay Constructors, Inc.) & Dewatering Specialist:** Dedicated Block B Dewatering and Groundwater Control Plan (Submittal 31-DW-A Rev.2), containing:
   * Hydrogeologic pumping test and well design demonstrating drawdown to El. 726.5 across the pit.
   * 100% standby pump capacity and an on-site automatic-start emergency backup generator with an Automatic Transfer Switch (ATS).
   * Ohio EPA NPDES discharge permit and local storm sewer discharge authorizations.
   * Automated monitoring array (piezometers, optical targets, inclinometers, settlement points).
3. **Structural Engineer of Record (Calloway Braddock Structural Engineers, LLC / Gregory Nash, PE):**
   * Engineering assessment re-evaluating the 48 Block B piles for loss of shaft resistance, 24-ft unbraced length, and depressurization downdrag, verifying utilization $\le 1.0$ ($FS \ge 2.0$).
   * Differential settlement and flexural check of the completed basement mat, joints, and Block C footings.
   * Written concurrence on Submittals 31-SH-B Rev.3 and 31-DW-A Rev.2.
4. **Geotechnical Engineer of Record (Kelbrook Geotechnical, Inc.):**
   * Review and written concurrence on revised shoring embedment, dewatering plan, aquitard protection, and settlement predictions.

---

#### 5. Impact on the Planned 08/10/2026 Excavation Start
The planned **08/10/2026 excavation start cannot proceed and must be postponed / rescheduled** on the Package A master schedule. The required redesigns, pumping analyses, emergency power provisions, NPDES environmental permitting, SEOR pile and mat re-evaluations, and review cycles will take an estimated 4 to 6 weeks. The contractual hold-point remains strictly enforced.

---

#### 6. Register Entry and Status (Entered Under A. Vance, Dated 07/20/2026)

* **Item #:** `048`
* **Discipline:** `Geotechnical`
* **Category:** `Design`
* **Verification Thread:** `Item 048`
* **Response By:** `A. Vance (Thelbridge)`
* **Response Date:** `07/20/2026`
* **Status:** **`Open`** *(cannot be closed because it is NOT verified)*
* **Verification Date:** `—`
* **Formal Register Response Text:**
> "NOT VERIFIED. Submittal 31-SH-B Rev.1 as supplemented by Rev.2 Engineering Supplement (KE-L-2026-0713, dated 07/13/2026) has been audited against the project record, boring logs B-01 through B-09, GIR KGI-2024-0417 Rev.2, DBM CB-DBM-001 Rev.2, and permanent works records. Check R2.3 (layered lateral thrust PA = 19,610 lb/ft, MD = 237,293 ft-lb/ft) is mechanically verified and carried forward. However, the balance of the shoring design fails contract compliance and cannot be verified: (1) Toe embedment check R2.4 is rejected: adopts an unsubstantiated su = 1,400 psf whereas logged site baseline is su = 900–1,100 psf (mean 1,000 psf per GIR §6.3); actual rotational factor of safety is FStoe = 0.31 to 0.81 (against FS ≥ 1.50 required), indicating immediate toe kick-out. Furthermore, tip elevation El. 719.5 breaches the base of the clay aquitard (El. 720.0), violating GIR §9.6 and risking artesian piping. (2) Tieback anchor design R2.5 is rejected: bond length (El. 736.95 to 728.74) lies entirely within normally-consolidated CL clay; adopting presumptive bond stress τ = 20 psi from FHWA Table 4 (cohesionless soils) exceeds the soil's undrained shear strength (6.9 psi) by 288%; actual bond capacity is only 27.1–37.7 kips against 56.2 kip design load (and actual required load of 100.5 kips), resulting in FS < 1.0 and certain creep/pullout failure. (3) Active relief-well depressurization R2.1 and heave check R2.2 are rejected as an incomplete means: lacks hydrogeologic modeling, lacks mandatory 100% standby pump and automatic-start generator redundancy (Spec 31 23 19), lacks Ohio EPA NPDES permits, and stop-work trigger at El. 727.0 drops heave FS to 1.48 (< 1.50). (4) Physical impacts on permanent work already built at Block B are unaddressed: excavation removes 24 ft of embedment, destroying 85 kips of upper shaft resistance per pile (CB-GEO-004), leaving piles unbraced, while 11.5 ft aquifer drawdown accelerates clay consolidation, inducing massive additional downdrag on piles and threatening differential settlement, cracking, and waterproofing failure of the completed 3.0-ft basement mat and Block C footings. Mandatory prerequisites before excavation release: (a) Kesterline must submit Submittal 31-SH-B Rev.3 correcting toe embedment (su = 1,000 psf, tips above El. 720.0) and replacing clay tiebacks with internal bracing/rakers; (b) Contractor must submit dedicated Dewatering Submittal 31-DW-A Rev.2 with pumping analysis, standby generators, and NPDES permit; (c) SEOR (Calloway Braddock) must issue formal pile capacity and mat differential settlement re-evaluation; (d) Geotechnical EOR concurrence. The planned 08/10/2026 excavation start cannot proceed and must be rescheduled. Status remains Open. Reference: Verification Memorandum Thelbridge_Verification_Memo_Item048_BlockB.docx dated 07/20/2026."