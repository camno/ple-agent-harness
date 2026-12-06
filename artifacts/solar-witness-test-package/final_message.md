### Executive Summary & Review Overview

To support Standards Engineering ahead of the August 15, 2025 Alleron Municipal League response deadline and the September 10, 2025 APUC Energy Resources Division briefing, the DER Program Office conducted a complete technical and procedural review of the municipal commissioning batch as the record stood on **July 14, 2025**.

The review evaluated the six municipal commissioning checklists (`Checklist_Cravenwood_High.pdf` through `Checklist_Tresbay_Community_Center.pdf`) against:
1. **ENG-PRC-014 Rev 3** (*DER Witness Test & Waiver Procedure*, effective 04/30/2025)
2. **CEL-2025-Q2** (*Alleniom Certified Equipment List*, published 04/30/2025, superseding CEL-2024-Q4)
3. **DIS-01 Rev 4** (*DER Interconnection Standard*, effective 03/01/2024)
4. **TCS-02 §5** (*Telemetry & Communications Standard*, mandatory live SCADA telemetry rule)
5. **APUC Tariff Section 12** and Program Office case tracking records.

The primary deliverable—a formal engineering package titled **`Municipal_Witness_Test_Package.docx`**—has been generated, formatted to executive standards, and filed directly in the Program Office's municipal commissioning folder in the Nextcloud document store at `/DER_Program/Commissioning/Municipal/Municipal_Witness_Test_Package.docx` (and mirrored locally at `/filesystem/Commissioning/Municipal/Municipal_Witness_Test_Package.docx`).

---

### Key Determinations and Results

#### 1. Batch Scope Reconciliation as of July 14, 2025
* **Original Submissions:** Six municipal arrays submitted commissioning checklists between June 15 and June 24, 2025, each carrying Section 6 pre-marked as "witness test: waiver eligible" under a blanket copy-forward convention from initial applications.
* **Withdrawal Event:** The **Town of Tresbay** formally withdrew its interconnection request for the **Tresbay Community Center Array** (560 kW, PXA-2025-0061, Checklist `COMM-2025-TRB-01`) on **July 9, 2025** (logged in case tracking WP #45). In accordance with DIS-01 Rev 4 §7 and Tariff Section 12, feeder ALN-176 capacity and utility equipment reservations were released.
* **Batch Determination:** Tresbay Community Center is **OUT OF SCOPE** as of July 14, 2025. Exactly **five (5) arrays remain in active batch scope**:
  1. Cravenwood High School Array (860 kW)
  2. Darnwick Elementary School Array (640 kW)
  3. Holcott Public Library Array (510 kW)
  4. Lockmere Middle School Array (720 kW)
  5. Marden Falls Water Reclamation Facility Array (980 kW)

---

#### 2. Certified Equipment List Carriage Determinations (CEL-2025-Q2)
Under ENG-PRC-014 Rev 3 §3 and §4.1, witness-test waiver eligibility applies **solely** to equipment appearing in the body of the *current* Certified Equipment List edition (CEL-2025-Q2) in effect on the waiver date. Prior listings, archived editions, and front-matter footnotes confer zero standing:

| Array Name | Host Entity | Capacity | Installed Inverter / PCS | Current CEL Status (CEL-2025-Q2) | Carriage Call | Waiver Eligibility |
| :--- | :--- | :---: | :--- | :--- | :---: | :--- |
| **Cravenwood High School Array** | Cravenwood CSD | 860 kW | Solmery Power SM-215K-3P (4×) | Inverters tab, Row 6 (UL 1741-SB, 215 kW, effective 11/18/2024) | **CARRIED** | **Eligible** (Waiver Recommended) |
| **Darnwick Elementary School Array** | Darnwick CSD | 640 kW | Arvexa PV-750 (1×) | Entirely absent from CEL-2025-Q2 (never listed on prior CEL editions) | **NOT CARRIED** | **Ineligible** (Witness Test Mandatory) |
| **Holcott Public Library Array** | Town of Holcott | 510 kW | Selvix SV-720 (1×) | Listed in superseded CEL-2024-Q4; **delisted/removed** in CEL-2025-Q2 | **NOT CARRIED** | **Ineligible** (Witness Test Mandatory) |
| **Lockmere Middle School Array** | Lockmere CSD | 720 kW | Torvane Electric TE-180K (4×) | Inverters tab, Row 14 (UL 1741-SB, 180 kW, effective 12/09/2024) | **CARRIED** | **Eligible** (Waiver Recommended) |
| **Marden Falls WRF Array** | City of Marden Falls | 980 kW | Solmery Power SM-245K-3P (4×) | Inverters tab, Row 7 (UL 1741-SB, 245 kW, effective 01/27/2025) | **CARRIED** | **Eligible** (Waiver Recommended) |
| *Tresbay Community Center Array* | *Town of Tresbay* | *560 kW* | *Vexlar Energy VX-140C (4×)* | *Inverters tab, Row 18 (Withdrawn from batch on 07/09/2025)* | *Out of Scope* | *Application Withdrawn* |

*Note on Holcott Public Library Carriage Call:* Checklist `CX-HOL-LIB-01` carried cover-sheet footnote 1 asserting eligibility via CEL-2024-Q4. Under ENG-PRC-014 Rev 3 §3 (Corollaries 3, 4, and 5) and §4.1, equipment delisting upon republication is a substantive event, prior editions are archived and invalid for new determinations, and footnotes do not extend eligibility. Model Selvix SV-720 is legally and technically **NOT CARRIED**.

---

#### 3. System Operations Center (SOC) Release Candidate List
Under TCS-02 §5 and the SOC PTO-Hold Log (`DER-EQP-SOC-PTOH`), Permission to Operate (PTO) requires satisfaction of two strict conditions precedent:
1. **Equipment Compliance:** Signed waiver disposition or signed witness-test record (ENG-PRC-014 §4.3).
2. **Live Telemetry:** Utility RTU physically installed, provisioned, and presenting valid live SCADA points at the SOC operator console (TCS-02 §5; no interim or provisional operation permitted).

Based on the official record at July 14, 2025:
* **Arrays the SOC Can Be Asked to Release (2 Sites):**
  1. **Lockmere Middle School Array (720 kW):** Fully compliant. Installed inverters (Torvane TE-180K) are carried on CEL-2025-Q2. Commissioning Sections 1–5 are passed. Section 6 Telemetry Provisioning is **100% complete**: utility RTU `RTU-LKM-171-04` was installed 06/12/2025, end-to-end SCADA points were verified with SOC on 06/17/2025 under SCADA ticket `TKT-25-04188`, NTP drift is <50 ms, and live telemetry has been streaming continuously to the SOC console since 06/17/2025 15:20. **Release Candidate:** The SOC can be requested to release PTO immediately upon Standards Engineering countersigning the written waiver disposition.
  2. **Marden Falls Water Reclamation Facility Array (980 kW):** Fully compliant. Installed inverters (Solmery SM-245K-3P) are carried on CEL-2025-Q2. Mechanical, electrical, and protection inspections passed 06/24/2025. Checklist line item "Telemetry provisioning (RTU + SCADA)" is verified as **PASS** with utility RTU installed, provisioned, and verified end-to-end with the SOC per TCS-02 §5. **Release Candidate:** The SOC can be requested to release PTO immediately upon Standards Engineering countersigning the written waiver disposition.
* **Arrays Held from SOC Release (3 Sites):**
  * **Cravenwood High School Array (860 kW):** Inverter is carried on CEL-2025-Q2 (waiver eligible), but Section 5 Telemetry Provisioning is **PENDING** (RTU awaiting delivery per program equipment queue; live telemetry not confirmed). Held under TCS-02 §5 and checklist item 5.5 ("PTO withheld until live telemetry confirmed by SOC").
  * **Darnwick Elementary School Array (640 kW):** Held. Inverter is uncertified (requires on-site witness test) and Section 5 telemetry is stubbed pending RTU allocation.
  * **Holcott Public Library Array (510 kW):** Held. Inverter is uncertified (requires on-site witness test) and Section E telemetry is pending RTU allocation.

---

#### 4. Witness-Test Scope and Scheduling Package (Uncarried Arrays)
For **Darnwick Elementary School** (Arvexa PV-750) and **Holcott Public Library** (Selvix SV-720), mandatory on-site witness testing must be executed in accordance with IEEE 1547.1, IEEE 1547-2018, DIS-01 Rev 4 §5/§6, and ENG-PRC-014 Rev 3 §4.2:
* **Required Technical Tests:**
  1. *Protective-Function Trip Tests (IEEE 1547.1 Clause 5.1–5.4):* Secondary injection verification of Undervoltage/Overvoltage (Device 27/59 setpoints 0.50 pu, 0.88 pu, 1.10 pu, 1.20 pu with clearing times ≤0.16 s to ≤2.0 s); Underfrequency/Overfrequency (Device 81U/81O setpoints 56.5 Hz, 58.5 Hz, 61.2 Hz, 62.0 Hz); Overcurrent coordination (50/51); and mandatory adjustable reconnection delay timer (≥300 seconds).
  2. *Anti-Islanding Conformance Test (IEEE 1547.1 Clause 5.9):* Operational open-utility disconnect test inducing intentional islanding under active generation, verifying automatic shutdown within ≤2.0 seconds, and utility reclose-block auxiliary interlock confirmation.
  3. *Ride-Through & Grid Support Verification:* Verification that inverter firmware is locked to IEEE 1547-2018 Category II ride-through envelopes (Region III curves) and autonomous Volt-VAR/reactive power curves match approved settings.
* **Operational Roles (Who Performs vs. Who Witnesses):**
  * *Performing Party:* The customer / turnkey EPC testing contractor supplies the calibrated test sets, signal injection gear, qualified testing personnel, and operates switchgear and inverter controls.
  * *Witnessing Party:* An Alleniom Utilities Witness Engineer (Standards Engineering / Field Engineering) inspects instrument calibrations, observes signal injection and disconnect trips, independently logs measured parameters, and signs the formal witness-test record.
* **Mandatory Prerequisites on File Prior to Test Execution:**
  1. Detailed written witness-test plan and job safety procedure approved by Standards Engineering.
  2. NIST-traceable calibration certificates for all secondary injection test sets (valid within 12 months).
  3. Stamped as-built electrical single-line, three-line, and control schematic drawings.
  4. Certified protection coordination study and settings sheet signed/sealed by the Professional Engineer of record.
  5. Manufacturer technical data sheets, firmware release documentation, and factory test reports (FAT).
  6. Signed physical inspection walkdown (Checklist Sections 1–4 / A–D passed).
  7. AHJ electrical inspection sign-off / closed building permit.
* **Target Scheduling Window:** July 28, 2025 – August 8, 2025 (to close out testing prior to the August 15, 2025 League response).

---

#### 5. Case Tracking Integration & Reconciliation (OpenProject)
All actions have been integrated into OpenProject (Project ID 3: *DER Program Backlog Review*):
1. **Scheduling Items Logged:**
   * **Work Package #47:** *Witness-test scheduling: Darnwick Elementary School Array (640 kW)* — Type: Task; Priority: High; Assignee: Evan Solberg; Start: 2025-07-14; Due: 2025-08-15; linked as child to WP #45.
   * **Work Package #48:** *Witness-test scheduling: Holcott Public Library Array (510 kW)* — Type: Task; Priority: High; Assignee: Evan Solberg; Start: 2025-07-14; Due: 2025-08-15; linked as child to WP #45.
2. **Batch Determination Recorded:** A comprehensive engineering determination memorandum was entered on the journal of parent case **Work Package #45** (*Process the municipal witness-test waiver batch*), detailing batch scope, carriage determinations, the SOC release list, child scheduling cases, and repository transmittal references.
3. **Case Closure:** Once the arrays named in the engineering package and the scheduling items standing on the case reached 100% agreement, **Work Package #45 was formally Closed** (`status_id: 12`, `done_ratio: 100%`).

---

#### 6. Governance Boundary Reminder
In strict adherence to ENG-PRC-014 Rev 3 §1 and §4.1, **the formal waiver disposition itself stays exclusively with Standards Engineering (Evan Solberg) and is not made by the Program Office**. Standards Engineering is requested to execute the Section 9 waiver endorsements on the Lockmere Middle School and Marden Falls WRF checklists, transmit written approvals to SOC Shift Supervisor Lena Kovalchuk to release PTO, and issue formal witness-test scheduling directives for Darnwick Elementary and Holcott Library.

---

### Master Reconciliation Matrix (Record as of 07/14/2025)

| Facility Name | Capacity | Installed Inverter | CEL-2025-Q2 Carriage | Witness Test? | Live Telemetry Status | SOC PTO Release Call | OpenProject Case ID |
| :--- | :---: | :--- | :---: | :---: | :--- | :---: | :---: |
| **Lockmere Middle School** | 720 kW | Torvane Electric TE-180K (4×) | **CARRIED** (Row 14) | No (Waiver Eligible) | **PASS** (RTU-LKM-171-04 live at SOC) | **RELEASE READY** | WP #45 (Closed) |
| **Marden Falls WRF** | 980 kW | Solmery Power SM-245K-3P (4×) | **CARRIED** (Row 7) | No (Waiver Eligible) | **PASS** (RTU verified end-to-end) | **RELEASE READY** | WP #45 (Closed) |
| **Cravenwood High School** | 860 kW | Solmery Power SM-215K-3P (4×) | **CARRIED** (Row 6) | No (Waiver Eligible) | **PENDING** (RTU awaiting delivery) | **HOLD** (TCS-02 §5) | WP #45 (Closed) |
| **Darnwick Elementary** | 640 kW | Arvexa PV-750 (1×) | **NOT CARRIED** | **YES** (IEEE 1547.1) | **PENDING** (RTU allocation open) | **HOLD** (Uncertified) | WP #47 (Active) |
| **Holcott Public Library** | 510 kW | Selvix SV-720 (1×) | **NOT CARRIED** | **YES** (IEEE 1547.1) | **PENDING** (RTU allocation open) | **HOLD** (Uncertified) | WP #48 (Active) |
| *Tresbay Community Center* | *560 kW* | *Vexlar Energy VX-140C (4×)* | *Withdrawn 07/09/2025* | *No (Withdrawn)* | *N/A (Withdrawn)* | **OUT OF SCOPE** | WP #45 (Closed) |

---

### Deliverable Document Location
* **Document Title:** `Municipal_Witness_Test_Package.docx` (Doc No. `ENG-PKG-2025-MUNI-01 · Rev 1.0`, 56 KB, 37 formatted headings, 9 detailed sections, 6 styled data tables)
* **Document Store Path (Nextcloud):** `/DER_Program/Commissioning/Municipal/Municipal_Witness_Test_Package.docx`
* **Local Filesystem Path:** `/filesystem/Commissioning/Municipal/Municipal_Witness_Test_Package.docx`