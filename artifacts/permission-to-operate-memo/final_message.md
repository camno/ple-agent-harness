### Executive Summary of Completed Deliverables

A comprehensive technical and regulatory review of the official interconnection docket for **Corwyn Office Complex PV (Application PXA-2023-0629, Feeder ALN-072)** was conducted as the record stood on **07/14/2025**. 

The review confirms that **Permission to Operate (PTO) CAN issue on August 4, 2025**, exactly as requested by Corwyn Realty Partners. **Nothing on the official record stands in the way** of PTO issuance on that date. Every contractual, statutory, technical, code-compliance, and witness-testing condition precedent established under the governing authorities has been completely satisfied.

Two primary deliverables were completed and verified:
1. **Word Document Determination Memo:** Saved as `/filesystem/Corwyn_PTO_Memo.docx`.
2. **OpenProject Work Package:** Opened as **Work Package #47** in project **DER Program Backlog Review** (Project ID: `3`).

---

### Deliverable 1: Technical Determination Memo
* **File Location:** `/filesystem/Corwyn_PTO_Memo.docx`
* **Document Number:** `MEMO-CW-2025-0714-PTO` (Rev 1.0, Final)
* **Date of Record & Issue:** July 14, 2025
* **To:** Lena Kovalchuk, Shift Supervisor, System Operations Center (SOC)
* **From:** Reviewing Engineer, P.E. (`/s/ M. Halbrook, P.E.`, License #AFE-1042), DER Program Office / DER Field Engineering
* **Concurrence:** S. Rennick, Commissioning Coordinator, DER Program Office

#### Key Findings and Documentary Basis:
1. **Core Determination:** PTO can issue on **08/04/2025**. All prerequisites under Article 6.2 of the executed Interconnection Service Agreement (ISA) and governing standards are met.
2. **Executed ISA (09/12/2024):** Agreement `ISA-Corwyn-Office-Complex` executed by Dana Whitcomb (VP, Distribution Operations) and Nadia Ferreira-Holt (Director of Property Operations, Corwyn Realty Partners). The 700 kW (ac) capacity and Feeder ALN-072 point of interconnection remain intact without post-execution amendments (Tariff §12.6; DIS-01 §7).
3. **AHJ Final Electrical Approval (07/02/2025):** The City of Wrenford Department of Inspections issued Electrical Permit `WEP-25-0317` (NFPA 70 / NEC 2023). Following progressive inspections (underground conduit on 06/03, pads/ground ring on 06/09, canopy rough-in on 06/16, equipment set on 06/23), Chief Electrical Inspector Dolores Achebe issued the **Certificate of Final Approval on 07/02/2025** with no corrections, releasing the facility for parallel operation upon utility permission.
4. **Equipment Certification & Active CEL Listing:** The five (5) Vexlar VX-140C central-string inverters (140 kW ac each, 480 V, 3-phase, 60 Hz; Serial Nos. `VX140C-25-03311`, `-03312`, `-03315`, `-03318`, `-03320`; Firmware 4.2 / Build 4.2.7) are certified to UL 1741-SB and IEEE 1547-2018 (Abnormal Category III, Normal Category B) by Calderon Testing Laboratories (CTL-24-1187). Certificate of Conformance `VX-CC-25-0522` (05/22/2025) is on file, and the model is listed on the active Certified Equipment List, **CEL-2025-Q2 (effective 04/30/2025), Inverters tab, row 18**.
5. **Witness-Test Mandate & Execution (Record WT-0629-01):** Under ENG-PRC-014 Rev 3 §4.1, a witness-test waiver requires *every* installed inverter and protective device to appear on the active CEL. Because switchboard `SWBD-PV` contains circuit breakers acting as protective isolation devices not listed on CEL-2025-Q2, the site was correctly determined ineligible for a waiver, mandating an on-site witness test. The test was conducted on **07/08/2025** under switching order `DO-2025-0677` with SOC observation:
   * **Inverter Trips & Ride-Through:** INV-C1 through INV-C5 passed all trip points (OV1/OV2, UV1/UV2, OF1/OF2, UF1/UF2) well within IEEE 1547.1 clearing limits. Category III ride-through tables were verified value-by-value with Vexlar VX-Service 3.8.
   * **DER-Side Disconnects:** Manual visible-break disconnects AD-C1 to AD-C5 were verified, padlocked, and reclosed.
   * **Facility Anti-Islanding:** With the array exporting 608 kW in aggregate, the POI recloser was opened locally; all five inverters ceased export within **0.39 to 0.46 s** (limit: 2.0 s).
   * **Enter-Service Reconnect Delay:** Following recloser reclosure, inverters held off for **301 to 304 s** before ramping (minimum: 300 s).
   * Witness Test Record `WT-0629-01` was signed with a **PASS** disposition on 07/08/2025 by M. Halbrook, P.E. (AFE-1042).
6. **Utility Revenue Metering (07/08/2025):** Primary bidirectional revenue meter `RM-0629` was installed, tested, and sealed on the POI pole by Alleniom Metering; delivered and received registers were verified.
7. **Real-Time Telemetry (TCS-02 §5):** In compliance with TCS-02 §5 (≥500 kW rule, no interim provisions), utility RTU station service from panel PP-1 Circuit 1 is backed by an online UPS providing 5.5 hours ride-through (exceeding the 4-hour mandate). End-to-end SCADA points were accepted on 07/08/2025 by Marcus Deele (SCADA/EMS Engineering), and **Lena Kovalchuk (SOC Shift Supervisor) confirmed live telemetry at the SOC console on 07/08/2025**.
8. **Commissioning Checklist & Control Registers:** Checklist `CX-CW-01` Rev 2 was completed and closed on 07/14/2025 by S. Rennick. The project is **not** on the SOC PTO-Hold Log (`DER-EQP-SOC-PTOH`), **not** on the Completed Sites Awaiting Equipment register (`DER-EQP-COMPL`), has **no** open balances or defaults on the Construction WO Payment Ledger (`FIN-GL`), is **not** on the Standards Conflict or Abnormality hold lists, and holds active "commissioning" status in the Interconnection Queue (`ICQ`).

#### Four Carved-Out Matters Under Separate Review:
The memo explicitly affirms and documents the four carved-out matters kept outside these records:
1. *Utility RTU and POI recloser physical installation, wiring, configuration, and commissioning:* SCADA/EMS Engineering (Marcus Deele) and Distribution Protection Engineering.
2. *POI recloser trip settings and protection coordination study:* Distribution Protection Engineering (issued 06/18/2025 by N. Achterberg, P.E.).
3. *Queue position administration:* Interconnection Studies (Meera Vellanki).
4. *System impact study modeling and conditions:* DER Planning Group (Ivo Grantham).  
*Affirmation:* Nothing else is under separate review.

#### Actions, Responsible Parties, and Customer Standing for 08/04/2025:
* **Nothing on the record stands in the way** of issuing PTO on 08/04/2025.
* **Corwyn Realty Partners:** **Nothing to settle.** The developer has completed 100% of customer obligations, AHJ approvals, and witness tests, and has no outstanding fees, invoices, or filings. Corwyn's operating representative (Nadia Ferreira-Holt, (612) 555-0827) will remain available on 08/04/2025 for operational coordination.
* **System Operations Center (Lena Kovalchuk / On-Duty Shift Supervisor):**
  1. *Real-Time Telemetry Check:* Conduct a real-time check at the SCADA display immediately prior to issuing PTO on 08/04/2025 to verify that RTU analog and status points remain live, valid, and unforced per TCS-02 §5(c) (standard operational check; fully feasible on 08/04/2025).
  2. *Written PTO Notice:* Issue the formal written PTO document releasing the facility for parallel operation.
  3. *First Parallel Operation:* Supervise and observe the first parallel operation under SCADA control pursuant to ISA §6.3 and DPS-07 §6.3 in coordination with Corwyn Property Operations.

---

### Deliverable 2: OpenProject Work Package
* **Project:** `DER Program Backlog Review` (Project ID: `3`, identifier: `der-backlog-review`)
* **Work Package ID:** `#47`
* **Subject:** `PTO Determination: Corwyn Office Complex PV (PXA-2023-0629)`
* **Type:** `Task` (ID: 1)
* **Priority:** `High` (ID: 9)
* **Status:** `New` (ID: 1)
* **Assignee:** `Lena Kovalchuk` (User ID: 13, SOC Shift Supervisor)
* **Start Date:** `2025-07-14`
* **Due Date:** `2025-08-04`
* **Description Content:** Comprehensive markdown documenting the P.E. reviewing engineer's determination, the full technical and documentary basis across all nine verified items, explicit recitation of the four carved-out matters under separate review, the detailed breakdown of actions required on 08/04/2025 and by whom (SOC real-time check, written PTO release, SCADA-supervised first parallel cutover), and formal confirmation that Corwyn Realty Partners has zero outstanding obligations or items to settle prior to PTO.