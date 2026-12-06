# Verification Memorandum: Package A Register Item 051 — Block C Spread Footings and Long-Term Clay Settlement

**Deliverable File:** `Thelbridge_Verification_Memo_Item051_BlockC.docx`  
**Location:** `/filesystem/Thelbridge_Verification_Memo_Item051_BlockC.docx`  
**Template Form Used:** `Thelbridge_Verification_Memo_TEMPLATE_v1.docx` (all original sections and formatting preserved)  
**Author:** Rahul Nimkar, Geotechnical Reviewer, Thelbridge Project Management Services  
**Addressed To:** Adrian Vance, Project Engineer (Structural/Geotechnical), Owner's Representative  
**Copied To (cc):** Rachel Marlbeck, University Program Director, Thornbury State University  
**Date:** July 20, 2026 (two days prior to the Level-3 concrete placement hold-point on July 22, 2026)  

---

### Key Verification Results & Summary of Findings

#### 1. Scope and Documents Reviewed
Item 051 on the Package A Review Comment and Verification Register addresses the design adequacy of the Block C spread-footing foundations bearing on Stratum 1 upper sand ($\text{SP-SM}$) overlying an 18-foot-thick layer of highly compressible, normally consolidated lean clay (Stratum 2, $\text{CL}$ clay aquitard, El. 740.5/738.0 to El. 720.0). Fourteen project records were reviewed in detail, including:
* **Kelbrook Geotechnical Investigation Report Rev.2** (`KGI-2024-0417`, 02/14/2025) and Boring Logs/Piezometer records (`B-01` through `B-09`).
* **Vantree Laboratory Consolidation Test Report** (`VMT-2025-0109-CON`, 01/09/2025; ASTM D2435 tests on Shelby tubes `B-06 U3` and `B-08 U2`) and Index Test Data (`VMT-2024-0917-PkgA-INDEX`).
* **Calloway Braddock Foundation Settlement Calculation CB-GEO-007 Rev.0** (09/30/2025; Gregory Nash, PE) and Design Basis Memorandum Rev.2 (`CB-DBM-001`, 11/14/2025).
* **Project Specification Section 31 20 00 Rev.3** (*Earth Moving*, 03/06/2026; Article 3.6 *Settlement Tolerance*).
* **Rowan Bay Settlement Monitoring Records — Block C** (`SM-BLKC-2026-Rev14.xlsx`, baseline 12/12/2025 through Round 15 on 06/26/2026; Dennis Halloran, PLS).
* **Structural Contract Drawings** `S-101` Rev.4 (*Foundation Plan*) and `S-201` Rev.4 (*Foundation Sections and Details*, Detail 3/S-201).
* **Owner Directives and Program Records**, including Rachel Marlbeck’s Verification Directive (07/06/2026) and Progress Meeting Minutes No. 26 (07/10/2026).

#### 2. Governing Review Basis
* **Specification Section 31 20 00 Article 3.6**: Maximum total settlement = $1.0\text{ inch}$; maximum differential settlement = $0.5\text{ inches}$ over $30\text{ ft}$. Article 3.6.B explicitly mandates: *"Where predicted or monitored settlements exceed the tolerances of Paragraph A, the Structural Engineer of Record shall be notified in writing and no additional load shall be applied until a written disposition is issued."*
* **Design Basis Memorandum Rev.2 (Section 7.3 & 9)**: Governs that Block C footings bear on sand over compressible clay, requiring serviceability verification under service load combinations against Spec 31 20 00 Article 3.6. Section 10 establishes that the Kelbrook Geotechnical Report controls all soil parameters.
* **Kelbrook GIR Rev.2 Section 8.1 & 9.1**: Mandates 1D primary consolidation calculation using $S_c = \frac{C_c \cdot H}{1 + e_0} \log_{10}\left(\frac{\sigma'_0 + \Delta\sigma}{\sigma'_0}\right)$ with $C_c = 0.28$, $e_0 = 0.92$, $H = 18\text{ ft}$, and $\sigma'_0 = 1,850\text{ psf}$ at mid-clay (El. 729.0). Because preconsolidation pressure $\sigma'_p = 1,900\text{ psf}$ exceeds $\sigma'_0$ by only $\sim 50\text{ psf}$ ($OCR \approx 1.03$), virgin compression along $C_c$ governs.
* **Serviceability Criteria & Distortion Limits**: AISC Design Guide 3 and Bjerrum (1963) angular distortion limit $\beta \le 1/500$ (distortion $\beta > 1/300$ induces visible shear cracking in CMU partitions per Spec 09 21 16; $\beta > 1/150$ induces structural distress).

#### 3. Summary of Numbered Findings with Mathematical Working
* **Finding 1 — Omission of Consolidation Settlement in Calculation CB-GEO-007**:  
  On Sheet 1 and Sheet 5 of CB-GEO-007, the EOR correctly transcribed the Stratum 2 clay parameters ($C_c = 0.28$, $e_0 = 0.92$, $\sigma'_0 = 1,850\text{ psf}$, $\Delta\sigma = 900\text{ psf}$ at mid-layer). However, on Sheet 4 (*Consolidation*), the EOR left all parameter rows blank and explicitly entered: *"Not computed. Serviceability taken from the immediate settlement result on Sheet 3."* The EOR evaluated solely Schmertmann immediate elastic settlement in the sand ($S_i = 0.70\text{ to }0.90\text{ in}$) and erroneously declared serviceability *"SATISFACTORY"*, entirely ignoring the 18-foot compressible clay layer.
* **Finding 2 — Theoretical Consolidation Settlement Vastly Exceeds Project Limits**:  
  * *Virgin Consolidation (Kelbrook GIR Eq. 8.1)*:  
    $$S_c = \frac{0.28 \cdot 216\text{ in}}{1 + 0.92} \log_{10}\left(\frac{1,850 + 900}{1,850}\right) = 31.50\text{ in} \cdot \log_{10}(1.486486) = 31.50 \cdot 0.172161 = 5.42\text{ inches}$$
  * *Two-Stage Formulation (accounting for $C_r = 0.045$ from 1,850 to 1,900 psf)*:  
    $$S_{c,r} = 0.06\text{ in},\quad S_{c,v} = 5.06\text{ in},\quad S_{c,\text{total}} = 5.12\text{ inches}$$
  * *Total Predicted Settlement*:  
    Adding immediate elastic settlement $S_i = 0.90\text{ in}$ (interior footing F-C6) yields $S_{\text{total}} = 6.02\text{ to }6.32\text{ inches}$. Against the $1.0\text{ inch}$ tolerance, this represents an exceedance of $5.02\text{ to }5.32\text{ inches}$ (**602% to 632% of allowable**; utilization ratio 6.02–6.32).
  * *Differential Settlement & Angular Distortion*:  
    Corner footings (e.g., F-C12; load $264\text{ kips}$, $8.5\times 8.5\text{ ft}$ footing) experience $\Delta\sigma \approx 350\text{ psf}$ at mid-clay, producing $S_{c,\text{corner}} \approx 2.07\text{ to }2.37\text{ in}$, $S_{i,\text{corner}} = 0.70\text{ in}$, and $S_{\text{total,corner}} \approx 2.77\text{ to }3.07\text{ in}$.  
    Predicted differential settlement between interior (C-6) and corner (C-12) is $\Delta S = 6.32 - 3.07 = 3.25\text{ inches}$. Against the $0.50\text{ inch}$ tolerance over $30\text{ ft}$, this is an exceedance of $2.75\text{ inches}$ (**650% of allowable**; utilization ratio 6.50).  
    Along the diagonal span ($L = 35.8\text{ ft} = 430\text{ in}$), predicted angular distortion is $\beta = 3.25 / 430 = 1/132$, nearly four times worse than the $1/500$ structural limit and exceeding the $1/300$ threshold for severe partition shear failure.
* **Finding 3 — Field Monitoring Analysis Demonstrates Active, Accelerating Settlement**:  
  Rowan Bay Survey Crew 3 differential leveling records (Rounds 1–15, 12/12/2025 to 06/26/2026) across twelve points (MP-1 to MP-12) show:
  * Maximum cumulative downward movement has reached **$-0.61\text{ inches}$** at MP-7 (interior column C-7) and $-0.58\text{ in}$ at MP-6, consuming **61.0%** of total settlement tolerance under partial dead load alone.
  * Maximum differential settlement is already **$0.23\text{ inches}$** (between MP-7 [$-0.61\text{ in}$] and MP-3 [$-0.38\text{ in}$]), consuming **46.0%** of allowable differential tolerance.
  * Settlement velocity at MP-7 has accelerated steadily from $0.03\text{ in}/14\text{d}$ ($0.0021\text{ in/day}$) in Dec 2025 to $0.07\text{ in}/14\text{d}$ ($0.0050\text{ in/day}$) in June 2026. The time-settlement curve is concave downward with no deceleration or stabilization.
  * The structure carries only framing dead loads; full finishes and live loads ($40\text{ psf}$) are not yet applied. Progressive settlement over 6.5 months under partial load provides physical proof of active hydrodynamic clay consolidation.
* **Finding 4 — Consolidation Kinetics and Time-Rate Projections**:  
  With $c_v = 4.5 \times 10^{-4}\text{ cm}^2/\text{s} = 0.04185\text{ ft}^2/\text{day}$ and double drainage ($H_{dr} = 9.0\text{ ft}$), theoretical milestones are:
  * $t_{10} = 15.2\text{ days}$ ($S_c \approx 0.51\text{–}0.54\text{ in}$); $t_{20} = 60.8\text{ days}$ ($S_c \approx 1.02\text{–}1.08\text{ in}$); $t_{50} = 380\text{ days}$ ($1.04\text{ yrs}$, $S_c \approx 2.56\text{–}2.71\text{ in}$); $t_{90} = 1,641\text{ days}$ ($4.50\text{ yrs}$, $S_c \approx 4.61\text{–}4.88\text{ in}$).
  * At 196 elapsed days under staged loading, effective consolidation is only $U_{\text{eff}} \approx 10\%\text{–}15\%$ ($S_c \approx 0.51\text{–}0.81\text{ in}$), perfectly matching the observed field value ($0.61\text{ in}$).
  * Less than 15% of primary consolidation has occurred; over $4.5\text{ inches}$ of settlement remains to develop over the next 4 years. The $1.0\text{ inch}$ limit will be breached within an estimated 60 to 90 days.
* **Finding 5 — Contract Drawing and Footing Schedule Discrepancies**:  
  Detail 3/S-201 calls for generic $7\text{-}6"\times 7\text{-}6"\times 2\text{-}0"$ interior footings with underside at El. 746.0 ft (8 ft above clay). In contrast, CB-GEO-007 Sheet 2 schedules interior footings as $10.5\times 10.5\text{ ft}\times 36\text{ in}$ with underside at El. 740.5 ft (only 2.5 ft above clay). Monitoring log SM-BLKC-2026 confirms as-built footings match the calculation schedule ($8.5$, $9.5$, $10.5\text{ ft}$), but Detail 3/S-201 was never updated. Bearing at El. 740.5 ft concentrates the stress bulb directly into the clay layer.
* **Finding 6 — Procedural Breach of Specification Section 31 20 00 Article 3.6.B**:  
  Neither written notification of exceedance nor written engineering disposition has been issued by the EOR. Work on Block C has continued to apply loads (e.g., June 2026 podium slab-on-grade) in direct violation of Article 3.6.B’s mandatory load freeze.

---

### Verification Disposition & Action Plan

#### 1. Formal Register Disposition
* **Item 051 Disposition:** **NOT VERIFIED**  
* **Verification Register Status:** **Open** (to be updated on the Package A Register as Open pending EOR submittals and remediation design).

#### 2. Contractual Hold-Point Implications (Level-3 Placement, 07/22/2026)
* The contractual hold-point at 05:30 on July 22, 2026 governs the elevated Level-3 concrete placement over **Blocks A and B**.
* Block C is structurally founded on isolated spread footings independent of the Block A/B basement mat and elevated slab (connected only at the podium expansion/transfer interface).
* **Therefore, NOT VERIFIED on Item 051 DOES NOT require delaying the July 22, 2026 Level-3 pour for Blocks A and B**, PROVIDED that:
  1. All independent hold-point items conditioning Level-3 (Item 052 rebar, Item 053 concrete, Item 054 fill compaction, Item 057 cover, Item 050 mat uplift, and Item 055 podium deflection) are verified and closed by their assigned reviewers; AND
  2. A formal, binding **STOP-WORK / LOAD FREEZE** is concurrently enforced on Block C.

#### 3. Required Deliverables and Responsible Parties Matrix Prior to Item 051 Closure
The memorandum defines eight required deliverables across three responsible project entities (summarized in Table 6 of the memorandum):

| Deliverable ID | Description of Required Production | Responsible Entity | Governing Reference | Target Due Date |
| :--- | :--- | :--- | :--- | :--- |
| **D-051-1** | **Revised Settlement Calculation CB-GEO-007 Rev.1**: Complete Sheet 4 with explicit 1D primary consolidation analysis for all 12 footings ($C_c=0.28$, $e_0=0.92$, $H=18\text{ ft}$, $\Delta\sigma=900\text{ psf}$). Recompute $S_{\text{total}}$, $\Delta S$, and angular distortion. | Gregory Nash, PE / Calloway Braddock (EOR) | Spec 31 20 00 §3.6.A; DBM Rev.2 §7.3; Kelbrook GIR §8.1 | August 03, 2026 |
| **D-051-2** | **Engineering Reconciliation and Disposition Report**: Formal engineering evaluation per Spec 31 20 00 §3.6.B addressing structural impacts of predicted settlement (ductility, moment redistribution, slab shear, CMU partition cracking, MEP connections). | Gregory Nash, PE / Calloway Braddock (EOR) | Spec 31 20 00 §3.6.B; AISC DG 3; ACI 318-19 §24.2 | August 03, 2026 |
| **D-051-3** | **Foundation Remediation Design Package**: Sealed design drawings and calculations for engineering remediation per GIR §9.1 (e.g., driven pipe piles or micropiles to Stratum 3 dense gravel below El. 720.0, ground improvement, or mat conversion). | Gregory Nash, PE / Calloway Braddock (EOR) | Kelbrook GIR Rev.2 §9.1; Spec 31 20 00 §3.6.B | August 10, 2026 |
| **D-051-4** | **Contract Drawing Coordination**: Reissue Detail 3/S-201 and Sheet S-101 to reconcile footing dimensions ($8.5\text{ to }10.5\text{ ft}$), thicknesses ($30\text{ to }36\text{ in}$), and underside elevations (El. 740.5 ft vs. El. 746.0 ft) with the structural schedule. | Gregory Nash, PE / Calloway Braddock (EOR) | Drawings S-101 & S-201 Rev.4; CB-GEO-007 | August 10, 2026 |
| **D-051-5** | **Accelerated Settlement Monitoring Program**: Increase survey frequency for MP-1 through MP-12 from bi-weekly (14 days) to weekly. Transmit closed-loop leveling reports within 24 hours of each round. Maintain BM-SITE-A1 dual check. | Dennis Halloran, PLS / Rowan Bay Constructors | Spec 31 20 00 §3.6.C; Verification Register | Immediate (Weekly cadence) |
| **D-051-6** | **Visual Structural Distress and Crack Survey**: Comprehensive condition survey of cast Block C foundation pedestals, columns C-1 to C-12, Level-1/2 framing, podium slab, and CMU walls to document cracking from 0.61 in settlement. | Marcus Whitfield / Rowan Bay Constructors | Spec 31 20 00 §3.6.B; Thelbridge QA Protocol | July 27, 2026 |
| **D-051-7** | **Contractor Load Freeze Enforcement on Block C**: Strictly halt placement of additional superstructure framing, masonry/CMU walls, mechanical equipment, or architectural finishes on Block C until EOR remediation plan is approved. | Steven Kendrow / Rowan Bay Constructors | Spec 31 20 00 §3.6.B; Marlbeck Directive 07/06/2026 | Immediate (Mandatory hold in effect) |
| **D-051-8** | **Independent Technical Peer Review**: Perform peer review of the EOR's revised consolidation calculations and proposed foundation remediation designs upon submittal; continue piezometer B-09 monitoring. | Kelbrook Geotechnical / Vantree Materials Testing | Thelbridge QA Protocol; KGI-2024-0417 | Concurrent with EOR submittals |

---

### Verification Deliverable Confirmation
The finalized memorandum has been verified in the file system and opens cleanly:
* **Path:** `/filesystem/Thelbridge_Verification_Memo_Item051_BlockC.docx`
* **File Size:** $30,964\text{ bytes}$
* **Document Elements:** 118 structured paragraphs, 6 formatted tables, complete letterhead and divider borders, and the signed sign-off block from Rahul Nimkar, Geotechnical Reviewer.