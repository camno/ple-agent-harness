# Supplemental Review Memo of Record: Bramwick Commons Solar (Feeder ALN-214)

### Deliverable Location
- **Primary Deliverable:** `/filesystem/Bramwick_Commons_Screen_Memo.docx`
- **Studies Docket Copy:** `/filesystem/Studies/Bramwick_Commons_Screen_Memo.docx`

---

### Executive Summary & Context

An engineering re-evaluation of the supplemental review determination for the **Bramwick Commons Solar** application (**1.80 MW AC**, solar photovoltaic, medium-scale commercial export facility) on **Feeder ALN-214** (Larkspur Ridge Substation, 12.47 kV) was conducted pursuant to Alleniom Utilities Standards Engineering Procedure **SRP-3 (Rev 3, effective 02/10/2025)**, the DER Program Backlog Review Directive (**DIR-2025-0627**), and the Regulatory Affairs Tasking Memorandum dated 07/01/2025 (§3.9 *Supplemental-Review Reversals*).

This memorandum of record formally **SUPERSEDES** the earlier countersigned screening memo (**Doc no. IS-BRAM-2025-06-25, Rev v1**, dated 06/25/2025) in its entirety before transmission to the applicant. The earlier determination incorrectly reported a failed screen and required a System Impact Study Agreement. That finding was based on a fatal methodological error: evaluating an absolute overnight minimum feeder load (1,100 kW at 03:45 AM on 2025-03-23) in direct violation of §4 of SRP-3 Rev 3, which explicitly mandates that *"The absolute overnight minimum shall NOT be used"* and restricts the evaluation strictly to the **10:00–16:00** daytime window.

---

### Technical Audit & Key Findings

1. **Authoritative AMI Record (`ALN-214_AMI_Interval_Load_Export.xlsx`):**
   - **Data Window:** Complete 12 calendar months from **07/01/2024 00:00:00** through **06/30/2025 23:45:00** (365 consecutive days; 35,040 total 15-minute intervals).
   - **Cadence:** Native **15-minute** interval collection (Memo v1 factually misstated this as 60 minutes).
   - **Daytime Evaluation Window (10:00–16:00):** Evaluated over all intervals whose start times fall within 10:00 to 16:00 local clock time (8,760 intervals for start times 10:00–15:45; 9,125 intervals including 16:00:00).
   - **Documented Exclusions:** **Zero (0)** intervals excluded; operating records confirm no known feeder outages, abnormal switching, or load transfers during daytime hours.
   - **True Daytime Minimum Feeder Load:** **2,400 kW (2.40 MW)**, observed on **2025-02-12 at 11:30:00**.
   - **Comparison:** Requested capacity **1,800 kW (1.80 MW) $\le$ 2,400 kW (2.40 MW)**. The facility represents **75.0%** of daytime minimum load, leaving a positive margin of **+600 kW (+0.60 MW / 25.0%)**.

2. **Feeder ALN-214 & Queue Posture (as of 07/14/2025):**
   - **Published Hosting Capacity:** **4.90 MW** (Feeder Hosting Capacity Map `HCM-2024-Q2`, based on the 12/2023 Distribution Planning study). Feeder ALN-214 is classified under the **"Pure Generation"** category.
   - **Existing Interconnected DER:** **0.0 kW** (verified against Existing-DER Register Extract `ICS-REG-EXT`).
   - **Active & On-Hold Queued DER:** **0.0 kW** (verified against Active and On-Hold Queue Reports as of 07/14/2025).
   - **Aggregate Nameplate DER:** **1.80 MW** (absorbs 36.7% of available feeder capacity; remaining headroom is **3.10 MW**).

---

### Supplemental Review Screen Determinations (SRP-3 Rev 3 §3 & §4)

| Screen | Title | Governing Standard | Evaluated Metric & Technical Basis | Call / Determination |
| :--- | :--- | :--- | :--- | :---: |
| **Screen A** | Aggregate DER Penetration | SRP-3 §3 / DIS-01 §4 | Total nameplate DER on ALN-214 (0 existing + 0 queued + 1.80 MW requested = 1.80 MW) is well below the 4.90 MW published available capacity. Remaining headroom = 3.10 MW. | **PASSED** |
| **Screen B** | Voltage Regulation & Flicker | SRP-3 §3 (Planning Study) | Distribution planning study completed 12/2023 (19 months elapsed, within the 24-month validity limit) certified 4.90 MW of pure generation without steady-state voltage violations (ANSI C84.1 Range A), rapid voltage change (RVC $\le$ 3%), or flicker (IEEE 1453). 1.80 MW operates within 36.7% of the certified envelope. | **PASSED** |
| **Screen C** | Short-Circuit Contribution | SRP-3 §3 / DPS-07 §5 | Inverter solid-state fault limiting (1.1–1.2 pu) contributes ~100 A maximum fault current at 12.47 kV. Larkspur Ridge substation breaker interrupting rating is 20,000 A (100 A is 0.50% of rating, far below the 87.5% ceiling). Overcurrent coordination margins under DPS-07 Rev 2 §5 are fully preserved. | **PASSED** |
| **Screen D** | 100%-of-Minimum-Load (Solar) | SRP-3 §4 (AMI Daytime Window) | Recomputed under §4 daytime window (10:00–16:00). Daytime minimum load is 2,400 kW (2.40 MW, on 2025-02-12 at 11:30). Requested capacity 1,800 kW $\le$ 2,400 kW (75.0% penetration, +600 kW margin). The 1.1 MW overnight value from v1 was an invalid 03:45 AM interval. | **PASSED** *(Reversal)* |
| **Screen E** | Reverse Power Flow at Substation | SRP-3 §3 (Substation Capability) | Larkspur Ridge 34.5 / 12.47 kV power transformer is certified for reverse-power flow up to 4.90 MW with active directional-power relaying (ANSI 32R). Aggregate DER of 1.80 MW does not exceed certified capability. | **PASSED** |

---

### Official Disposition & Required Forward Actions

- **Disposition of Record:** **ADVANCE WITHOUT STUDY AGREEMENT.**
  - Bramwick Commons Solar has passed all five supplemental review screens in accordance with SRP-3 Rev 3. No System Impact Study (SIS) or Facility Study is required.
- **Queue & File Actions:**
  1. **Flag Clearance:** Immediately remove the "failed-screen" flag on Feeder ALN-214 in the ICQ tracking database; update project status to *"Supplemental Review Passed — Ready for ISA Drafting."*
  2. **Study Agreement Rescission:** Rescind the pending Study Agreement offer; release the applicant from SIS deposit requirements ($10,000–$25,000) and eliminate 60–90+ business days of unnecessary study queue delay.
  3. **Release Hold:** Release all screening holds on the Bramwick Commons Solar PXA record.
  4. **Advance to ISA Drafting:** Advance the docket directly to the Contracts Desk for drafting of an Interconnection Service Agreement under APUC Electric Tariff Vol. III §12.6, scoping standard DIS-01 Rev 4 Category 3 protective and control equipment (customer lockable visible-break AC disconnect, dedicated protection relay, utility-owned POI recloser with ANSI 32 directional-power element, primary bidirectional revenue meter, and utility RTU / SCADA integration per TCS-02 §5).
  5. **Docket Archiving & Supersession Flagging:** File `IS-BRAM-2025-07-14` (Rev v2) in the official project docket and affix an administrative notice to the cover of Memo v1 (`IS-BRAM-2025-06-25`) designating it as *"SUPERSEDED BY MEMORANDUM IS-BRAM-2025-07-14 (07/14/2025)."*
  6. **Applicant Notification:** Transmit written confirmation of supplemental review passage to Bramwick Commons Solar LLC along with the ISA execution schedule.