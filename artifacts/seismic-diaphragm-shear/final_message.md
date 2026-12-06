The delegated lateral design package for **Building B at the Continental Divide Data Center** has been completed, thoroughly verified against the project documents and reference protocol DAP-2, and packaged into the deliverable archive.

The deliverable is located at:
`/filesystem/final_batch4__structural_task6_seismic_diaphragm_shear__blind/output/submission.zip`

The zip archive contains the following five files directly at its root (no enclosing folder):

| Deliverable File | Description | Key Content & Results |
|---|---|---|
| `design_record.json` | Machine-readable design & reported quantities | System: `intermediate_precast` ($R=4, \Omega_0=2.0, C_d=4$); Format: `LRFD`; Diaphragm Method: ASCE 7-22 Section 12.10.1 & 12.10.2; $S_{DS}=0.44g, S_{D1}=0.24g, I_e=1.25, C_s=0.1375$; $W=2,270.50$ kips, $V=312.19$ kips; As-built piers (incorporating D-3 at 15.5 ft, L-2 at 16 ft recast, EY-1 at 44 ft); Zoned deck patterns (Z1, Z9: `P5`; Z2–Z5, Z8, Z10–Z12: `P4`; Z6, Z7: `P3`); All 20 chord/collector lines: `C1`; Joint connectors: `JC1` (2/joint); Base tie-downs: `BA1` on S, N, E and `BA2` on W; Wall anchors: `WA1` @ 6 ft o.c.; Subdiaphragm span = 30 ft, depth = 15 ft; Erection bracing = 12 kips @ 20 ft; Full multi-model envelope wall line forces, zone shears, and $A_x$ across all 12 load cases; Total installed cost: **$359,334.00 USD**. |
| `diaphragm_plan.dxf` | Delegated design roof plan drawings | Two distinct plan views in feet: E-W Seismic Loading Plan and N-S Seismic Loading Plan. Displays distributed force $w_{px}$ (1,105.2 plf in E-W, 946.9 plf in N-S), design unit shear in each zone Z1–Z12, exterior shear wall loads $F_x$ in kips, chord/collector/trimmer runs with design axial forces, deck zone boundaries with assigned patterns, grid lines/bubbles, and title/revision block with clear LRFD statement. Fully populated layers: `DIAPHRAGM_SHEAR`, `WALL_FORCE`, `CHORD`, `COLLECTOR`, `DECK_ZONE`, `GRID`, `TITLE`, `OPENING`. |
| `seismic_calculations.xlsx` | Comprehensive calculation package | Six dedicated sheets: `WEIGHTS` (net deck DL 784k, RTUs 45k, tributary walls 1,441.5k, total $W = 2,270.5$k); `BASE_SHEAR` (criteria, $T_a = 0.2438$s, governing $C_s = 0.1375$, base shear $V = 312.19$k, vertical distribution $C_{vx} = 1.0, F_1 = 312.19$k); `DIAPHRAGM_FORCES` ($w_{px}, F_{px}$, span, $w_{px}$ in plf for base, future, and erection stages); `WALL_FORCES` (forces on lines S, N, W, E and torsional factor $A_x$ for all 12 design cases S01–S12); `PARAPET_ANCHORAGE` ($k_a = 2.0, F_p = 858.04$ plf, parapet transfer $= 316.07$ plf, WA1 anchor demand 5.15k vs. capacity 7.05k); `CHORD_FORCES` (axial demands, $\Omega_0 = 2.0$ amplification on collectors, C1 capacity 92.66k). |
| `constraint_register.xlsx` | Regulatory & criteria register | 34 governing constraint families (21 hard, 13 soft) with document number, clause/section/table, exact design value, items bound, and hard/soft designation. Superseded documents (GEO-2019-118, SM-2019-04, A-101 Rev 1) are excluded. |
| `design_basis.md` | Narrative design basis | Covers all 9 required sections: 1. Seismic basis; 2. SFRS selection and cost efficiency; 3. As-built geometry and resolution of all 8 document conflicts; 4. DAP-2 Stage A and Stage B finite element analysis protocol, accidental torsion, and envelope derivation; 5. Governing diaphragm and wall forces; 6. Wall anchorage, cantilever lever action, and subdiaphragm geometry; 7. Governing check per wall line; 8. Itemized cost breakdown against the $395,000 cap; 9. Alternatives rejected with technical and economic justifications. |

### Summary of Key Results

* **Seismic Force-Resisting System:** Intermediate precast shear walls ($R = 4.0, \Omega_0 = 2.0, C_d = 4.0$) per UFC 3-301-01 Table 3-1 Row A.6 and Footnote b (permitted up to 40 ft in SDC D, enclosing the 28 ft structural height).
* **Diaphragm Shears & Demands:**
  * E-W Direction ($X$): $w_{px} = 1,446.79$ kips, $F_{px} = 198.93$ kips, distributed load $w_{px} = 1,105.2$ plf across the 180 ft span.
  * N-S Direction ($Y$): $w_{px} = 1,652.71$ kips, $F_{px} = 227.25$ kips, distributed load $w_{px} = 946.9$ plf across the 240 ft span.
  * Deck Zoned Patterns: Outer corners Z1 & Z9 carry high shear and use **P5** ($\phi S_n = 1,101$ plf vs. 1,040 plf demand); perimeter zones Z2–Z5, Z8, Z10–Z12 use **P4** ($\phi S_n = 852$ plf vs. 824 plf demand); interior core zones Z6 & Z7 use **P3** ($\phi S_n = 663$ plf vs. 545 plf demand).
* **Shear Wall Applied Loads ($F_x$):**
  * South Wall (Line S): Max $F_x = 103.4$ kips (governed by S09, $100\% X + 30\% Y$ future).
  * North Wall (Line N): Max $F_x = 121.9$ kips (governed by S09, $100\% X + 30\% Y$ future).
  * West Wall (Line W): Max $F_x = 120.9$ kips (governed by S06, $100\% Y + 30\% X$ base) and 119.2 kips under S10.
  * East Wall (Line E): Max $F_x = 125.2$ kips (governed by S08, transverse $Y$ future).
* **Parapet & Anchorage:**
  * Parapet cantilever inertia transfer: $316.07$ plf.
  * Wall seismic weight tributary to roof: $1,716.07$ plf ($h_{trib} = 17.16$ ft).
  * Out-of-plane anchorage force: $F_p = 858.04$ plf ($k_a = 2.0$, minimum code provision $0.2 k_a I_e = 0.50$ governs).
  * Joist seat anchor WA1 at 6'-0" o.c.: Tensile demand $= 5.15$ kips vs. $\phi T_n = 7.05$ kips.
* **Chords & Collectors:**
  * Boundary chords: Max demand $= 38.8$ kips (CH-S). Member C1 (L4x4x3/8) provides $\phi P_n = 92.66$ kips ($> 2.3\times$ capacity).
  * Collectors: Max amplified demand ($\Omega_0 = 2.0$) $= 9.4$ kips (DR-W2). Member C1 provides $> 9.8\times$ capacity.
* **Deflections & Serviceability:**
  * Max amplified diaphragm deflection occurs under temporary erection case S12 at $C_d \delta / I_e = 3.259$ in, satisfying the Owner's slender-wall stability limit of 4.0 in. Supporting wall line drift is under $0.28$ in, far below the allowable story drift limit of 5.04 in.
* **Budget & Economics:**
  * Total installed cost: **$359,334.00 USD**, providing a **$35,666.00 USD (9.0%)** budget contingency beneath the project capital cap of $395,000.00 USD.