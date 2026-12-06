### Cattail Run Data Campus — Phase 1 Foundation Strategy Deliverables Summary

The Phase 1 foundation strategy package for the Cattail Run Data Campus (Pads `CR-P1` through `CR-P6`) has been fully evaluated, dimensioned, scheduled, and cost-optimised. All final deliverables have been generated and archived into:

**`/filesystem/dc_structural__foundation_strategy__blind/output/submission.zip`**

The archive is 31 KB (well under the 25 MB limit) and contains exactly the six required files at the archive root:

---

### Deliverables Breakdown

1. **`foundation_geometry.json`** (`output/foundation_geometry.json`):
   - **Schema & Conformance:** Formatted strictly in compliance with the owner's BIM foundation parameter standard Rev. 2. Contains all 6 building pads and all 36 foundation units (5 isolated footings and 1 continuous shear-wall footing per pad).
   - **Project Level Parameters:** Campus total foundation package cost: **$403,177.63**; Frost depth: **42 in**; 100-year Air-Freezing Index: **556 °F-days**.
   - **Pad & Foundation Level Parameters:** Every plan dimension ($B$, $L$), thickness ($t$), and bearing depth ($D_f = 42\text{ in}$) is dimensioned to the nearest 3-inch increment on Stratum I. Construction dewatering days are zero for all pads since the 42-inch bearing depth lies well above the site groundwater table ($8.0\text{–}21.0\text{ ft}$).
   - **Shear-Wall Footings (`W1`):** Includes computed stability metrics: sliding factors of safety ($FS_{sliding} \ge 2.21 > 2.00$ under $0.6D + W$), resultant eccentricities ($e \le 8.5\text{ in} \ll L/6 = 48.0\text{ in}$, within the middle third), and uplift factors of safety ($FS_{uplift} \ge 2.80 > 1.00$).

2. **`ground_improvement_plan.json`** (`output/ground_improvement_plan.json`):
   - **Parameters:** Adopted stress concentration ratio $n_s = 10.0$ (per FHWA GEC 13 Section 4.2.1 and RFI-011) and 30-inch diameter aggregate piers.
   - **Mobilisation Programme:** **2 rigs mobilised** at **$80,000.00** total mobilisation cost. Each rig is utilized to its maximum milestone capacity of 2 building pads:
     - `RIG-1`: Serves `CR-P1` and `CR-P2`.
     - `RIG-2`: Serves `CR-P4` and `CR-P6`.
   - **Pads Improved:** `CR-P1` (108 piers, 9 ft depth, 972 LF, $k_g = 165\text{ pci}$), `CR-P2` (116 piers, 10 ft depth, 1,160 LF, $k_g = 140\text{ pci}$), `CR-P4` (58 piers, 8 ft depth, 464 LF, $k_g = 195\text{ pci}$), and `CR-P6` (110 piers, 9 ft depth, 990 LF, $k_g = 155\text{ pci}$).
   - **Verification Testing:** 1 production modulus test assigned per improved pad (4 tests total).

3. **`foundation_schedule.xlsx`** (`output/foundation_schedule.xlsx`):
   - Populated on the owner's template sheet (`FOUNDATION SCHEDULE`) with all 19 defined columns for all 36 foundations.
   - SPREAD footings (`CR-P3` and `CR-P5`) carry zeros in all pier columns.
   - Values for footing dimensions, concrete strengths ($f'_c = 4000\text{–}5000\text{ psi}$), maximum $w/cm$ ($0.40\text{–}0.50$), reinforcement ratios ($\rho \ge 0.0018$, bars #4 to #8 at spacings $\le 12\text{ in}$), settlement, and governing constraints agree with the geometry parameter file.

4. **`foundation_feasibility_matrix.md`** (`output/foundation_feasibility_matrix.md`):
   - Details the service demand, factored structural demand, bearing capacity check ($q_{net} \le q_{all,net}$), predicted settlement ($s \le 1.0\text{ in}$), and angular distortion ($\Delta s / \Delta x \le 1/500$) for every foundation unit.
   - Summarizes the shear-wall footing stability checks (sliding, middle-third kern, uplift).
   - Provides a cost comparison of **both** shallow spread footings alone versus spread footings over rammed aggregate piers for each pad, documenting the governing constraint and decision.

5. **`constraint_register.xlsx`** (`output/constraint_register.xlsx`):
   - Built on the owner's template sheet (`CONSTRAINT REGISTER`) containing **52 substantive rows** (well within the 96-row parsing limit).
   - Captures all HARD requirement families (frost depth, presumptive bearing prohibition, bearing capacity factors of safety, minimum widths, thickness and dimensioning grid, settlement and angular distortion limits, groundwater corrections, sliding/overturning/uplift, concrete durability and exposure classes, rebar minimums and shear, aggregate pier replacement ratio, stress ratio, stiffness modulus, treatment depth, and rig mobilisation terms).
   - Documents all 9 cancelled/superseded predecessor criteria (e.g., UFC 3-220-10N, UFC 3-220-01N, GDR Addendum 1, Broadview Commons Report, BOD Rev 1, NOAA 1951-1980 tables, EM 1110-2-2104 Table 3-1, preliminary 3,000 psf presumptive bearing, and 1.5B spacing guideline) with their resolution explicitly stated as `SET ASIDE`.

6. **`design_basis.md`** (`output/design_basis.md`):
   - Opens with the required fenced ` ```json ` block containing the frost indices, pad decisions and alternative costs, campus rig programme, and rejected criteria.
   - Contains a comprehensive narrative covering:
     - Governing criteria and documents set aside with reasons.
     - Drained effective-stress bearing capacity methodology (Meyerhof/Hansen/Terzaghi) and layered elastic settlement analysis (FHWA GEC 13 Eq. 5-14 / RFI-019).
     - Basis of bearing factors of safety (Table 2-3 of UFC 3-220-01 based on occupancy classification).
     - Tolerable movement limits (1.0-in total settlement, 1/500 angular distortion).
     - Ground improvement parameters ($n_s = 10.0$, $R_a \ge 0.33$, $q_g \le 18,000\text{ psf}$).
     - Document conflict resolutions (e.g., governing 1981–2010 AFI product giving 556 °F-days $\rightarrow$ 42-in frost depth).
     - Campus procurement logic: improving `CR-P1`, `CR-P2`, `CR-P4`, and `CR-P6` while leaving `CR-P3` and `CR-P5` on shallow spread footings fully utilizes 2 mobilised rigs, captures $158,904 in net savings, and minimizes total campus cost.

---

### Key Campus Results Summary

| Pad ID | Occupancy Classification | Foundation Decision | Bearing FS | Concrete Mix ($f'_c$ / max $w/cm$) | Spread-Only Cost | Improved Spread Cost | Net Pad Savings / Status |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **CR-P1** | Light Industrial, Public | **IMPROVED_SPREAD** | 3.5 | 4000 psi / 0.50 | Infeasible ($>$ $285k) | **$74,951.50** | SPREAD exceeds 1.0 in limit; Ground Improvement required |
| **CR-P2** | Light Industrial, Public | **IMPROVED_SPREAD** | 3.5 | 4500 psi / 0.45 | Infeasible ($>$ $342k) | **$82,136.26** | SPREAD exceeds 1.0 in limit; Ground Improvement required |
| **CR-P3** | Light Industrial, Public | **SPREAD** | 3.5 | 4000 psi / 0.50 | **$30,192.01** | $40,305.20 | SPREAD compliant ($s \le 0.995\text{ in}$); saves $10,113.19 |
| **CR-P4** | Apartments, Office | **IMPROVED_SPREAD** | 3.0 | 4000 psi / 0.50 | $58,910.86 | **$42,564.36** | Ground Improvement saves $16,346.50 (zero added rig mobilisation) |
| **CR-P5** | Warehouse | **SPREAD** | 2.5 | 5000 psi / 0.40 | **$15,866.78** | $31,965.20 | SPREAD compliant ($s \le 0.832\text{ in}$); saves $16,098.42 |
| **CR-P6** | Light Industrial, Public | **IMPROVED_SPREAD** | 3.5 | 4500 psi / 0.45 | $196,610.46 | **$77,466.72** | Ground Improvement saves $119,143.74; prevents footing overlap |

- **Subtotal Pad Foundation Package:** $323,177.63
- **Rig Mobilisation (2 Rigs @ $40,000):** $80,000.00
- **Total Phase 1 Foundation Package Cost:** **$403,177.63**