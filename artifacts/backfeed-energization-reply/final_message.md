### Summary of Deliverables and Key Engineering Findings

All records for **Halbray Field Solar Site 3 (PXA-2024-0002)** were evaluated as of **07/14/2025** from the perspective of a licensed electrical engineer in Alleniom Utilities’ DER Program Office. Both required deliverables have been completed, verified, and placed on record.

---

### Deliverable 1: Formal Word Letter to Imogen Strathe
* **File Location:** `/filesystem/Halbray_Backfeed_Reply.docx`
* **Addressee:** Imogen Strathe, Project Manager, Halbray Community Solar LP
* **Signatory:** S. Rennick, Commissioning Coordinator, DER Program Office (with formal engineering concurrence from N. Achterberg, P.E., Distribution Protection Engineering)
* **Format & Typography:** Formatted in accordance with Alleniom Utilities executive correspondence standards, featuring an official utility letterhead banner, structured metadata block, callout alert boxes, styled milestone tables, numbered technical sections, and full internal/external distribution blocks.

#### Key Engineering Findings and Determinations in the Letter:
1. **Plain Determination on Requested Energization Date (07/29/2025):**
   * Alleniom Utilities **cannot unconditionally confirm or authorize energization on 07/29/2025** based on the records as they stand at 07/14/2025.
   * Energization on 07/29/2025 can proceed **only on a conditional basis**, contingent upon the developer and contractor clearing a mandatory legal and electrical safety requirement on the record prior to that date.
2. **The Controlling Blocker on the Record:**
   * **What It Is:** The absence of documented final electrical inspection approval from the local Authority Having Jurisdiction (AHJ), Kelloway Township. On May 12, 2025, the Kelloway Township Building Department issued Electrical Permit **EP-25-0418** to contractor Tamsworth Electrical Constructors Inc., which bears an explicit administrative and safety mandate: *"No permitted work shall be energized before final approval."* As of 07/14/2025, the final inspection is booked for 07/24/2025; no inspection has occurred, and no Certificate of Final Approval has been issued.
   * **What It Rests On:** 
     * Municipal authority and adopted electrical codes: NFPA 70 (National Electrical Code, 2023 edition) as adopted under Kelloway Township Ordinance 2024-03, establishing the legal authority of Electrical Inspector Graham Telford.
     * Direct scope overlap: Permit EP-25-0418 covers the *"2.3 MW ac ground-mounted photovoltaic system: four inverter skids, the ac collection system, a 2,500 kVA pad-mounted step-up transformer and its 13.2 kV interconnection."* The equipment requested for energization (step-up transformer T-1 and the 800 V collection system) is the exact equipment legally restrained by the permit condition.
     * Utility regulatory and safety mandate: Regulated under APUC Electric Tariff Vol. III §12, IEEE 1547-2018, and National Electrical Safety Code (NESC) rules, Alleniom Utilities cannot introduce 13.2 kV utility power from feeder ALN-159 into customer-owned facilities that lack AHJ electrical approval. Energizing unapproved high-voltage equipment poses severe life-safety hazards (unverified insulation integrity, ground faults, step/touch potentials, arc-flash exposure) and creates unlawful regulatory and municipal liability.
   * **What Has to Be Done, By Whom, and When:**
     * **Responsible Parties:** Halbray Community Solar LP and Tamsworth Electrical Constructors Inc. (Alleron Contractor Lic. #EC-11847).
     * **Required Actions:**
       1. Successfully pass the booked final electrical inspection with Inspector Graham Telford on **07/24/2025** with zero non-conformances.
       2. Secure the official written **Certificate of Final Approval** (or signed inspection card clearing Permit EP-25-0418).
       3. Transmit a certified PDF copy of the written approval to Alleniom Commissioning Coordinator S. Rennick (`s.rennick@alleniom.com` / `der.program@alleniom.com`) no later than **12:00 PM EDT on Monday, 07/28/2025**.
       4. Upon receipt, Alleniom Commissioning will clear item "AHJ final inspection" on Commissioning Checklist CX-HB-03 and release the hold on Distribution Operations' backfeed switching order for 07/29/2025. If written approval is not delivered before 07/29/2025, energization will not proceed and must be rescheduled.
3. **Status of Tracks Under Separate Review:**
   * **Utility RTU and POI Recloser:** Installed and fully accepted. SCADA/EMS Engineering (Marcus Deele) accepted RTU end-to-end telemetry testing on 07/02/2025 (TCS-02 §3.6); Distribution Protection Engineering (N. Achterberg, P.E.) accepted recloser site acceptance testing (items 1–7) in writing on 07/07/2025 (DPS-07 §6.2).
   * **POI Recloser Settings & Coordination Study:** Distribution Protection Engineering (N. Achterberg, P.E.) issued the feeder-specific settings and coordination study on 06/16/2025 per DPS-07 §5.1 (maintained outside project records).
   * **Backfeed Switching:** Distribution Operations has drafted the switching sequence under its own switching order (pursuant to the executed ISA pre-PTO backfeed term); execution is held pending DER Program Office confirmation of AHJ clearance.
   * **Queue Position:** Active under PXA-2024-0002 on the Active Queue Report (queue date 01/03/2024) under Meera Vellanki (Interconnection Studies); ISA executed 11/18/2024; in full good standing.
   * **System Impact Study (SIS) & Conditions:** Completed by Interconnection Studies for 2.3 MW export on ALN-159; conditions were integrated into the executed ISA and utility construction packages (maintained outside project records).
4. **Professional Engineering Review of Customer Construction Submittals:**
   * **Transformer T-1 & Switch PSW-1:** Pad-mounted 2,500 kVA, 13.2 kV grounded wye to 800Y/462 V, $Z = 5.75\%$, primary FLA 109 A, secondary FLA 1,804 A. Protected by PSW-1 (15 kV, 600 A load-break switch with 150E current-limiting fuses), padlockable.
   * **Switchboard CSB-1:** 800 V, 3-phase, 2,500 A bus, 2,000 A main breaker, four 600 A skid feeder breakers (C-1 to C-4), one 30 A auxiliary breaker (AUX-1). All breakers rated 65 kA SCCR, providing a 107% safety margin over the calculated 31.4 kA maximum available secondary fault current.
   * **Grounding & Bonding:** 800Y/462 V neutral bonded at CSB-1 main; 4/0 AWG GEC connected to an interconnected 2 AWG bare Cu ground ring encircling the transformer and skid pads. Measured earth resistance is 3.1 ohms (well within the $\le 5\,\Omega$ utility target).
   * **Feeders C-1 to C-4:** Two parallel sets of 3 $\times$ 1/C 350 kcmil Cu (2 kV RHW-2) in 4-inch HDPE ducts at 900 mm cover with 1 AWG Cu EGCs; calculated voltage drops range from 0.89% to 1.49% (under 2% standard).
   * **Inverter Skids (SK-1 to SK-4):** Four skids each with two Nordreem NG-XT-225 (225 kW) and one Nordreem NG-XT-125 (125 kW) string inverters = 575 kW/skid, 2,300 kW (2.3 MW) aggregate. Both inverter models are verified present in the body of Alleniom's current Certified Equipment List (CEL-2025-Q2). Each skid includes ACP combiners (65 kA SCCR) and local 600 A fused disconnects (AD-1 to AD-4).
   * **Auxiliary Power:** AUX-1 (800 V, 100 A main lugs, 65 kA SCCR) feeds single-axis tracker controllers TC-1 through TC-8 across 8 array blocks (96 rows, 48 V DC slew drives).
5. **Mandatory Pre-PTO Backfeed Operating Boundaries:**
   * Energization is authorized strictly for construction and pre-commissioning power to allow inverter pre-start checks.
   * **Absolute prohibition on parallel operation:** The generating facility must remain disabled and must not operate in parallel with feeder ALN-159.
   * Disconnects AD-1 to AD-4 and ACP branch breakers must be locked and tagged out (LOTO) in the OPEN position during initial energization, closed only individually under contractor supervision with anti-islanding/export locks active.
   * Inadvertent export will trigger immediate tripping by the POI recloser's active ANSI 32 directional-power element, terminating the backfeed.
   * Auxiliary energy consumed will be recorded by utility revenue meter RM-0002 (set 07/08/2025) and billed under applicable commercial tariffs.
6. **Roadmap to Commercial Permission to Operate (PTO):**
   * Clarified that backfeed is not PTO. Commercial operation requires: (1) written PTO request from Halbray; (2) formal witness test determination by Standards Engineering (Evan Solberg) under ENG-PRC-014 Rev 3 §4.1; (3) confirmation of live SCADA telemetry at the SOC by Shift Supervisor Lena Kovalchuk under TCS-02 §5; and (4) formal written PTO issued by Alleniom Utilities.

---

### Deliverable 2: OpenProject Work Package
* **Project:** DER Program Backlog Review (Project ID: `3`, Identifier: `der-backlog-review`)
* **Work Package ID:** `#47`
* **Subject:** `Halbray Field Solar Site 3 (PXA-2024-0002) — Pre-PTO Backfeed Prerequisites & AHJ Clearance`
* **Type:** Task (Type ID: `1`)
* **Status:** New (Status ID: `1`)
* **Priority:** High (Priority ID: `9`)
* **Assignee:** S. Rennick (User ID: `31`, Commissioning Coordinator)
* **Start Date:** `2025-07-14`
* **Due Date:** `2025-07-29`
* **Description Content:** Comprehensive markdown documenting:
  1. Complete facility and application parameters (PXA-2024-0002, 2.3 MW ac, Feeder ALN-159, ISA-Halbray-Field-Site-3 executed 11/18/2024).
  2. Enumerated list of items Halbray and contractor Tamsworth must settle before backfeed (AHJ final inspection on 07/24/2025 under Permit EP-25-0418, written approval delivery to Alleniom by 07/28/2025 at 12:00 PM EDT, LOTO inverter disablement/zero-parallel generation enforcement, and on-site contractor coordination with Distribution Operations dispatch).
  3. Status of separate review tracks (RTU/recloser acceptance, coordination study/settings issuance, switching order, queue standing, SIS completion).
  4. Forward requirements for commercial PTO (witness test determination per ENG-PRC-014 Rev 3 and SOC live telemetry confirmation per TCS-02 §5).