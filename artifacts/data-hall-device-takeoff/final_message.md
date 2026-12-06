### Deliverable Summary

The device takeoff and priced Bill of Materials for Data Hall 1 (`ec_0205_d100`, Meridian Data Center — Phase 1) has been assembled, priced, verified, and packaged into `/filesystem/final_batch4__electrical_task17_ec_0205_d100__blind/output/submission.zip`.

---

### Deliverables Included in `output/submission.zip`

1. **`takeoff.csv`** (13 active type marks)
   - Schema: `type_mark, description, quantity`
   - Complete census of scheduled device types across parent device plans (`E-201`, `E-202`, `E-203`, `E-204`), the fire alarm plan (`E-211`), enlarged plans (`E-231`, `E-232`, `E-233`), keyed notes, and Addendum No. 02.
   - **Summary of Device Counts:**
     - `D1` (Duct smoke detector installation): **27**
     - `F1` (Visible notification appliance): **8**
     - `F2` (Audible-visible notification appliance): **6**
     - `F3` (Manual fire alarm station): **3**
     - `F4` (Ceiling photoelectric smoke detector): **6**
     - `J1` (Concealed 100 mm square junction box): **38**
     - `P1` (Surface pull box 300x300x150 mm): **6**
     - `R1` (Duplex receptacle, 20 A, 125 V): **47**
     - `R2` (Quadraplex receptacle, 20 A, 125 V): **8**
     - `R3` (GFCI receptacle, 20 A, 125 V): **7**
     - `R4` (Isolated ground receptacle, 20 A, 125 V): **6**
     - `R5` (Weather-resistant receptacle with extra-duty cover): **10**
     - `R7` (Recessed floor box, two-gang): **8**
     - *Total Scheduled Devices:* **180**

2. **`locations.csv`** (139 aggregated rows)
   - Schema: `sheet, type_mark, grid_bay, condition, count`
   - Fully aggregated by structural grid bay (`A1` through `D4`), reporting the exact location and condition of every device.
   - Per-(sheet, type mark) sums strictly equal takeoff quantities.

3. **`bom.csv`** (83 rows: 67 attribution rows + 16 purchase rows)
   - Schema: `line_item, description, for_type_mark, condition, quantity, unit, unit_price, extended_price`
   - **Attribution Rows (67 rows):** Attributes each required assembly component (boxes, plaster rings, intumescent firestop pads, isolated grounding conductors, and wiring devices) to its specific `(for_type_mark, condition)` unit of work.
   - **Purchase Rows (16 rows):** Reports the required procurement quantities under `for_type_mark = (PURCHASE)` and `condition = (STOCK)`, incorporating the mandatory 5% Owner's spare stock and rounded up to whole package cartons per the 2026 Q2 project price list.
   - **Unit Pricing:** Every row is priced at the exact band earned by that line item's required work quantity (before spare stock and carton rounding).
   - **Basket Total (Sum of Attribution Extended Prices):** **$13,147.32**

4. **`register.csv`** (23 rows)
   - Schema: `family, document, clause, value, how_satisfied`
   - Complete traceability register satisfying all 23 criteria clauses (`E-01` through `E-22`, including `E-04b`).

5. **`basis.md`**
   - Detailed basis of estimate documenting:
     - The counting conventions (C1–C9).
     - Governing issues and addenda (Addendum No. 02, dated 2026-08-07, governing deletions and additions on sheet `E-201` in Grid Bay `A1`).
     - Unresolved symbols listed with sheet and location (Sheet `E-211` at Grid Bays `A1` and `A3`, carried at zero quantity per Clause E-04).
     - Full condition derivation matrix (`DRY-STUD`, `DRY-MASONRY`, `RATED-2HR`, `DAMP`, `CEILING`, `ACCESS-FLOOR`, `IG`, `EMERGENCY`).
     - Assembly configurations with governing specification references (Divisions 07, 26, and 28).
     - Formal notice that while-in-use hoods are specified but not listed in the manufacturer catalogue, thus carrying no material line item.
     - Procurement method, spare stock, carton rounding, and basket total calculation.