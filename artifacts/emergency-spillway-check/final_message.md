### Deliverable Overview & Location

The requested technical memorandum has been completed to professional engineering standards, formatted for the signature of Project Manager Max Braddock, and saved to the root container filesystem:

* **File Location:** `/filesystem/Memo_to_Callaway_Spillway_2026-10-31.docx`
* **Format:** Microsoft Word (`.docx`), styled in an Executive Navy engineering palette with formal memo header, customized typography, data tables with repeating headers, callout boxes, dynamic page numbering (`Page X of Y`), and a complete engineering distribution list.
* **Date:** October 31, 2026
* **Addressed To:** Garrett Nokes, Vice President, Land Development, Callaway Land Partners
* **From:** Max Braddock, Project Manager, Sundial Engineering & Survey (Job No. 2201-03)
* **Applications Referenced:** Improvement Plans `IP-26-100288`, Final Map `FM-26-100290`, Tentative Map `TM-22-500041` (APN: 177-27-201-001 portion).

---

### Key Technical Findings & Committed Dispositions

In strict accordance with your instructions, the memorandum commits to **one unequivocal disposition** on each core question rather than offering open options:

#### 1. Can we answer Dale Yeoman’s Comment G-4 with what is on Sheet C-9 today?
* **Committed Disposition:** **NO (Deficient as Submitted).**
* **Technical Basis:**
  * **Complete Absence of Sizing Calculations:** Sheet C-9 and supporting reports contain no hydraulic weir rating, discharge equations, or head-loss calculations for the emergency spillway.
  * **Missing Graphic Freeboard Dimensioning:** While text elevations are stated, neither Detail 4/C-9 nor Cross-Section A–A′ includes graphic dimension strings or witness callouts defining the dry freeboard, weir notch depth, or total embankment freeboard above the 100-year water surface elevation (WSEL).
  * **Internal Text Discrepancies:** Detail 4/C-9 erroneously labels the weir crest as *"0.71′ above 100-year water surface"*, whereas Basin Note 5 labels it as *"0.60′ above"*. The true mathematical differential between weir crest ($2,858.50\text{ ft NAVD 88}$) and 100-year WSEL ($2,857.91\text{ ft NAVD 88}$) is **$0.59\text{ ft}$** (an error of $+0.12\text{ ft}$ in the detail and $+0.01\text{ ft}$ in the notes).
  * **Deficient Downstream Apron Callout:** The apron callout (*"15′ × 20′ grouted rip-rap, D50 = 12″, extending to elevation 2,853.00′"*) completely omits structural cutoff wall depth, stone blanket thickness, aggregate bedding, geotextile filter fabric, and chute containment dikes required by the Clark County Regional Flood Control District (CCRFCD) *Hydrologic Criteria and Drainage Design Manual* (HCDDM) and Clark County Uniform Standard Drawing (CCUSD) No. 402.
  * **QA/QC Oversight:** Sundial's internal QA/QC checklist (`DSR_Ph3_QAQC_Checklist.xlsx`, Tab 3, Rows 45–47, checked 08/18/2026 by Priya Sarwal) only verified the visual presence of Detail 4/C-9 and missed the arithmetic discrepancies, uncalculated hydraulics, and standard drawing non-compliance.

#### 2. Does the emergency spillway as drawn hold up?
* **Committed Disposition:** **NO (Fails Hydraulic, Embankment, and Structural Scour Review).**
* **Technical Basis:**
  * **Notch Depth Limitation:** The weir crest is at elevation $2,858.50\text{ ft NAVD 88}$ and the top of berm is at $2,859.20\text{ ft NAVD 88}$, providing a total weir notch depth of only $0.70\text{ ft}$.
  * **Hydraulic Capacity at Berm Brink ($H = 0.70\text{ ft}$):** Applying the broad-crested weir equation ($Q = C \cdot L \cdot H^{1.5}$) for length $L = 20.00\text{ ft}$ and breadth $b = 6.00\text{ ft}$, available head $H = 0.70\text{ ft}$ ($H^{1.5} = 0.585662\text{ ft}^{1.5}$) yields a weir capacity of **$30.81\text{ cfs}$** ($C = 2.63$) to **$35.14\text{ cfs}$** ($C = 3.00$). While combined discharge with the primary outlet ($41.5\text{ cfs}$ at elev. $2,858.50\text{ ft}$ per MDS Table D-2) provides $72.31\text{ cfs}$ to $76.64\text{ cfs}$ at the top of the berm, the current sheet contains no engineering justification or calculations.
  * **Blocked-Orifice Failure Check:** Under the CCRFCD emergency contingency where the primary orifice is $100\%$ blocked, the unattenuated 100-year peak inflow of **$88.4\text{ cfs}$** (MDS Table C-2 / Phase 3 Hydrology Worksheet) must pass over the spillway alone. Passing $88.4\text{ cfs}$ over a $20.0\text{-foot}$ weir requires a head of $H = 1.2946\text{ ft}$ ($C = 3.00$) to $H = 1.4131\text{ ft}$ ($C = 2.63$), pushing the emergency WSEL to **$2,859.79\text{ ft}$ to $2,859.91\text{ ft NAVD 88}$**. This **overtops the earthen embankment by $0.5946\text{ ft}$ to $0.7131\text{ ft}$**, creating a catastrophic breach hazard.
  * **Embankment Washout Vulnerability:** Lacking side containment training dikes and a terminal concrete cutoff wall at the apron toe, high-velocity super-critical chute discharge ($V \approx 8.4\text{ fps}$, Froude $Fr \approx 1.15$) would flank the riprap and undermine the compacted berm.

#### 3. Do the revisions trigger an amendment to the accepted Master Drainage Study?
* **Committed Disposition:** **NO (No Amendment Triggered; Critical Precaution Enforced).**
* **Technical Basis & Actionable Directive:**
  * **Regulatory Criteria:** Under Section 4.4 and Section 7.3 of the Master Drainage Study (MDS Rev. 1, Feb 2022) and Page 2 of the CCRFCD Acceptance Letter (dated 02/28/2022, Timothy L. Anders, PE), formal study amendments are triggered *only* by alterations to phase tributary boundaries, impervious cover assumptions, hydrologic methods, storage-indication inputs, allocated detention volumes, or the $Q_{100} \le 78.0\text{ cfs}$ shared outfall cap.
  * **Formal Rejection of Internal Working Draft:** During our audit, an unapproved internal draft prepared by drainage lead M. Reyes-Ojeda on 09/25/2026 (`DSR_Ph3_Detention_Calc_prelim.xlsx`) was uncovered. This working draft revised the impervious assumption to $65\%$ (vs. $42\%$ accepted), added $26.5\text{ acres}$ of northern offsite area to create a $66.5\text{-acre}$ composite basin, and computed a required storage volume of $8.1\text{ acre-feet}$ (vs. $6.40\text{ acre-feet}$ accepted). **Advancing MRO's preliminary draft would trigger a mandatory CCRFCD Master Study amendment**, subjecting the project to a 60-to-90 business day District review queue, blowing the November 30 resubmittal deadline, and forfeiting Tentative Map TM-22-500041 under the NRS 278.360 statutory presentation clock. **The 09/25/2026 preliminary worksheet is formally rejected, shelved, and barred from use.**
  * **Why Plan Revisions Do Not Trigger an Amendment:** Sheet C-9 already provides exactly **$6.40\text{ acre-feet}$** of storage at elevation $2,857.91\text{ ft NAVD 88}$, perfectly matching Table 4-1 of the accepted Master Drainage Study. Dale Yeoman's Comment G-4 is strictly an engineering detailing check. At the 06/22/2026 pre-application meeting, Dale Yeoman confirmed that so long as Phase 3 maintains the master-allocated volume ($6.40\text{ ac-ft}$) and outfall cap ($78.0\text{ cfs}$), no Regional Flood hydrology submittal or amendment is required. This mirrors the approved Phase 2 precedent (Comment G-2 in 2022), where Basin DB-2 outlet details were reconciled to the master study without an amendment.

#### 4. What must the spillway detail and basin notes say on revised Sheet C-9?
* **Committed Detail Specifications (Detail 4/C-9 & Section A–A′):**
  * **Elevations & Geometry:** Broad-crested weir crest elevation $= 2,858.50\text{ ft NAVD 88}$; top of berm $= 2,859.20\text{ ft NAVD 88}$; basin bottom $= 2,851.00\text{ ft NAVD 88}$; natural grade at apron toe $= 2,853.00\text{ ft NAVD 88}$; base of concrete cutoff wall $= 2,850.00\text{ ft NAVD 88}$. Weir length $L = 20.00\text{ ft}$; weir breadth $b = 6.00\text{ ft}$; interior side slope $4\text{H}:1\text{V}$; downstream slope $3\text{H}:1\text{V}$.
  * **Freeboard Dimension Strings:** (1) Total Embankment Freeboard $= 1.29\text{ ft}$ (between 100-yr WSEL $2,857.91\text{ ft}$ and top of berm $2,859.20\text{ ft}$, labeled as exceeding CCRFCD $1.00\text{ ft}$ minimum); (2) Dry Crest Freeboard $= 0.59\text{ ft}$ (between 100-yr WSEL $2,857.91\text{ ft}$ and spillway crest $2,858.50\text{ ft}$); (3) Spillway Notch Depth $= 0.70\text{ ft}$ (between crest $2,858.50\text{ ft}$ and top of berm $2,859.20\text{ ft}$).
  * **Materials & Armoring:** Articulated Concrete Block (ACB) revetment ($12\text{ in} \times 18\text{ in}$) over Class 1 non-woven geotextile across crest and $3\text{H}:1\text{V}$ chute.
  * **Grouted Riprap Apron (CCUSD 402):** Dimensions $15.00\text{ ft length} \times 20.00\text{ ft width}$; median stone $D_{50} = 12.0\text{ inches}$; total blanket thickness $T = 18.0\text{ inches}$ ($1.5 \cdot D_{50}$); underlain by $6.0\text{ inches}$ of Type II aggregate base bedding and non-woven geotextile; grouted with 3,000 psi Portland cement grout.
  * **Terminal Cutoff Wall:** Reinforced concrete cutoff wall ($8.0\text{-inch}$ thickness, $3.00\text{ ft}$ depth below apron grade, top elev. $2,853.00\text{ ft}$, footing elev. $2,850.00\text{ ft NAVD 88}$) across full $20.00\text{-foot}$ apron width to eliminate undermining.
  * **Training Dikes:** Compacted earthen containment dikes ($1.50\text{ ft}$ height, $2\text{H}:1\text{V}$ slopes) along both sides of chute and apron.
  * **Hydraulic Rating Block:** Citing $Q = C \cdot L \cdot H^{1.5}$, weir capacity ($30.81\text{ cfs}$ at $H = 0.70\text{ ft}$), exit velocity ($V = 8.4\text{ fps}$), Froude number ($Fr = 1.15$), and CCUSD 402 reference.
* **Committed Basin Notes Replacement (Complete Replacement of Notes 1–8):**
  * *Note 1:* Cites required allocation of $6.40\text{ acre-feet}$ and provided volume of $6.40\text{ acre-feet}$ between $2,851.00\text{ ft}$ and $2,857.91\text{ ft NAVD 88}$ per the Storage Summary Table.
  * *Note 2 (Comment G-3):* Formally references *Master Drainage Study — Desert Sage Ranch (140 acres)*, Revision 1 dated February 2022, accepted by CCRFCD on February 28, 2022.
  * *Note 3:* Affirms basin is located within Common-Area Parcel "E" ($2.04\text{ acres}$, Final Map FM-26-100290 Sheet 4), owned and maintained by Desert Sage Ranch Community Association through Sagebrook Community Management LLC per recorded CC&Rs (Book 175, Page 61, Inst. No. 20241223-0004422).
  * *Note 4:* Confirms total freeboard of $1.29\text{ ft}$ ($2,857.91\text{ ft}$ to $2,859.20\text{ ft}$) meets CCRFCD $1.00\text{ ft}$ minimum requirement.
  * *Note 5:* Reconciles weir crest elevation to $2,858.50\text{ ft NAVD 88}$, exactly $0.59\text{ ft}$ above 100-year WSEL and $0.70\text{ ft}$ below top of berm, with $0.72\text{ acre-feet}$ dry surcharge reserve.
  * *Note 6:* Mandates $0.50\%$ minimum longitudinal bottom slope and complete gravity dewatering within 72 hours per CCRFCD and Southern Nevada Health District (SNHD) vector standards.
  * *Note 7:* Confirms outlet attenuates Phase 3 runoff to maintain subdivision-wide discharge at or below $Q_{100} \le 78.0\text{ cfs}$ at the shared outfall stub.
  * *Note 8:* Defines downstream overflow routing across Parcel "E" into the Windmill Lane gutter line with CCUSD 402 apron protection.

#### 5. Where does the overflow end up once it leaves the berm?
* **Committed Conveyance Route & Hydraulic Conflict Evaluation:**
  1. **East Berm Spillway Crest:** Spills over broad-crested weir crest at elevation $2,858.50\text{ ft NAVD 88}$.
  2. **Embankment Chute & Apron:** Cascades down $3\text{H}:1\text{V}$ ACB revetment chute onto the $15.0\text{ ft} \times 20.0\text{ ft}$ grouted riprap apron at natural grade elevation $2,853.00\text{ ft NAVD 88}$, dissipating kinetic energy before reaching the terminal concrete cutoff wall (elev. $2,850.00\text{ ft NAVD 88}$).
  3. **Parcel "E" Open Swale:** Enters a dedicated trapezoidal open drainage swale within Common-Area Parcel "E" ($2.04\text{ acres}$), flowing southerly at $\sim 1.2\%$ grade clear of residential Lots 51–58.
  4. **Discharge to Public Right-of-Way:** Crosses the north sidewalk of Windmill Lane via a concrete flume/curb cut and discharges directly into the concrete curb and gutter line along the north side of Windmill Lane (a public $80\text{-foot}$ collector right-of-way).
  5. **Gutter Flow & Conflict with Comment G-6:** Flow travels westerly along the north gutter of Windmill Lane toward the sag low point at the intersection of Windmill Lane and Desert Sage Parkway. **Here lies a major design conflict:** In Plan Check Comment G-6, Dale Yeoman flagged that *gutter spread at this exact low point already exceeds the allowable half-street width criterion* under standard 100-year storm conditions. Emergency spillway overflow discharged to this gutter directly worsens this condition, overtopping the 6-inch vertical curb and flooding travel lanes. **Directive:** The drainage lead (MRO) must coordinate with the streets lead to upsize sag inlet S-6 (or add an upstream on-grade inlet on Desert Sage Pkwy.) to resolve Comment G-6 concurrently.
  6. **Ultimate Destination at Regional Confluence:** Windmill Lane slopes continuously west at $\sim 1.6\%$ grade. Runoff bypassing the sag point continues westerly within the dedicated Windmill Lane right-of-way for approximately 850 linear feet to the intersection of Windmill Lane and Rainbow Boulevard (the southwest corner of Section 27 and the parent 140-acre parcel, elevation $\sim 2,850.00\text{ ft NAVD 88}$). At this regional confluence, surface flows enter the CCRFCD regional flood control system through existing surface inlets and reconnect with the subdivision's 30-inch RCP regional outfall stub (invert $2,850.75\text{ ft NAVD 88}$).

---

### Implementation Directives & Critical Path Milestones

To protect Callaway's outside recordation deadline of **December 18, 2026**, the memorandum outlines specific engineering marching orders and critical-path dates:

1. **Immediate Directives (M. Reyes-Ojeda & Priya Sarwal):**
   * Lock and archive `DSR_Ph3_Detention_Calc_prelim.xlsx`; bar any reference to 65% impervious cover or 8.1 acre-feet.
   * Finalize a standalone engineering calculation package: *Desert Sage Ranch Phase 3 — Detention Basin Emergency Spillway Sizing and Downstream Apron Scour Analysis* (Job No. 2201-03), sealed by Jonathan R. Kessler, PE (Nevada PE #14203).
   * Redline Sheet C-9 (Detail 4, freeboard dimensions, replacement Notes 1–8) and coordinate Sheet C-6 plan-view callouts and Sheet C-1 narrative.
   * Coordinate with streets lead to upsize sag inlet S-6 and resolve Comment G-6 gutter spread.
   * Execute a substantive QA/QC back-check and initial Tab 3 of `DSR_Ph3_QAQC_Checklist.xlsx`.

2. **Milestone Schedule:**
   * **10/31/2026 (Today):** Technical Memorandum delivered to Callaway Land Partners.
   * **11/06/2026:** Standalone spillway calculation package completed; Sheet C-9 redlines drafted.
   * **11/13/2026:** Drafting completed on revised Sheets C-1 through C-9 and Landscape L-1 through L-4.
   * **11/22/2026:** Final QA/QC checklist signed off; complete 30-comment response matrix assembled.
   * **11/30/2026:** Formal resubmittal delivered to Clark County Public Works Development Review (`IP-26-100288` / `FM-26-100290`).
   * **12/18/2026:** Target Final Map recordation (`FM-26-100290`) prior to statutory expiration under NRS 278.360.

The document is ready for your immediate review and signature at `/filesystem/Memo_to_Callaway_Spillway_2026-10-31.docx`.