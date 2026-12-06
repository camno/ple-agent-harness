The roof deck design for Building A of the DC-2 Helena Data Centre has been completed, fully checked against all governing documents and published standards, and packaged into the required deliverable file:

`/filesystem/final_batch4__structural_task7_roof_deck_design__blind/output/submission.zip`

### Summary of Deliverables in `submission.zip`

1. **`deck_design.xlsx`**
   - **`Zones`**: The 42,192 sq ft roof (net of framed openings RO-1, RO-2, RO-3) is partitioned into two zones across 11 non-overlapping rectangles strictly aligned to the 6 ft framing and sidelap grid:
     - **Zone Z1** (End bands, 6,480 sf): 18 gage Type B-36 deck, `36/9` support fastener pattern, `SCREW-10` sidelap connectors at `4` per span ($G' = 37.8\text{ kip/in}$, design shear capacity $1,039.5\text{ plf}$, net uplift capacity $126.1\text{ psf}$).
     - **Zone Z2** (Central body, 35,712 sf): 18 gage Type B-36 deck, `36/7` support fastener pattern, `SCREW-10` sidelap connectors at `4` per span ($G' = 33.8\text{ kip/in}$, design shear capacity $905.1\text{ plf}$, net uplift capacity $99.4\text{ psf}$).
   - **`DesignBasis`**: Complete parameter set based on governing criteria:
     `PG_PSF` = 63.0, `CE` = 0.90, `CT` = 1.0, `IS` = 1.10, `PF_PSF` = 43.66, `GAMMA_PCF` = 22.19, `LR_PSF` = 20.0, `QH_PSF` = 29.93, `A_ZONE_FT` = 12.8, `SDS` = 0.44, `IE` = 1.25, `R` = 3.25, `W_SEISMIC_PSF` = 26.73, `FPX_KIP` = 195.43, `WIND_X_KIP` = 118.0, `WIND_Y_KIP` = 152.0, `DIAPHRAGM_CLASS` = `SEMI-RIGID`.
   - **`Drifts`**: Evaluated under governing windward/leeward rules across all four wind directions:
     - `MEP-PH-1` face `W`: Peak surcharge = $104.28\text{ psf}$, band $x = 60.0\text{ ft}$ to $41.20\text{ ft}$ ($w = 18.80\text{ ft}$).
     - `SCR-N` face `S`: Peak surcharge = $89.48\text{ psf}$, band $y = 164.0\text{ ft}$ to $147.85\text{ ft}$ ($w = 16.15\text{ ft}$).
     - `PARAPET` face `N`: Peak surcharge = $34.01\text{ psf}$, band $y = 180.0\text{ ft}$ to $167.74\text{ ft}$ ($w = 12.26\text{ ft}$).
     - `RTU-1` face `E`: Peak surcharge = $98.17\text{ psf}$, band $x = 36.0\text{ ft}$ to $53.70\text{ ft}$ ($w = 17.70\text{ ft}$).
   - **`CalcSummary`**: Peak demand vs. design capacity for each zone:
     - **Z1**: Governed by `S08` (Seismic Y shear $894.5\text{ plf} \le 1,039.5\text{ plf}$ capacity; uplift demand $101.2\text{ psf} \le 126.1\text{ psf}$; gravity demand $90.7\text{ psf} \le 177.0\text{ psf}$).
     - **Z2**: Governed by `S02` (Gravity under MEP-PH-1 drift $160.9\text{ psf} \le 177.0\text{ psf}$ capacity; shear demand $788.4\text{ plf} \le 905.1\text{ plf}$; uplift demand $74.2\text{ psf} \le 99.4\text{ psf}$).
   - **`Diaphragm`**: Grillage finite-element model re-analysis results:
     - `S05` (Wind X): Max shear $321.8\text{ plf}$, deflection $0.440\text{ in}$, chord force $14.88\text{ kip}$, collector force $14.88\text{ kip}$, `SEMI-RIGID`.
     - `S06` (Wind Y): Max shear $684.2\text{ plf}$, deflection $0.906\text{ in}$, chord force $16.94\text{ kip}$, collector force $16.94\text{ kip}$, `SEMI-RIGID`.
     - `S07` (Seismic X): Max shear $568.7\text{ plf}$, deflection $0.724\text{ in}$, chord force $27.81\text{ kip}$, collector force $27.81\text{ kip}$, `SEMI-RIGID`.
     - `S08` (Seismic Y): Max shear $894.5\text{ plf}$, deflection $1.187\text{ in}$, chord force $22.40\text{ kip}$, collector force $22.40\text{ kip}$, `SEMI-RIGID`.
     - `S10` (Seismic X amplified): Max shear $568.7\text{ plf}$, deflection $0.724\text{ in}$, chord force $27.81\text{ kip}$, collector force $55.62\text{ kip} \le 58.0\text{ kip}$ splice limit, `SEMI-RIGID`.
   - **`BOM`**:
     - `deck area 18 gage`: $42,192\text{ sf}$
     - `support fasteners`: $17,128\text{ ea}$
     - `sidelap connectors`: $9,376\text{ ea}$

2. **`roof_deck_plan.dxf`**
   - Placed in project coordinates in feet.
   - Contains 11 closed `LWPOLYLINE` boundaries on layer `S-DECK-ZONE`.
   - Zone labels `Z1` at $(9.0, 90.0)$ and `Z2` at $(120.0, 100.0)$ on layer `S-DECK-TEXT`.
   - Complete framing layout (joists, girders, columns, braced frames, edge members) on layer `S-FRAMING`.
   - Structural roof openings RO-1, RO-2, and RO-3 on layer `S-OPENING`.

3. **`constraint_register.xlsx`**
   - 125 active rows on sheet `Register` citing governing document titles, specific clauses/tables, verbatim numbers with units, and bound requirements across all 28 constraint families without citing superseded revisions or exceeding numerical limits.

4. **`design_basis.md`**
   - Technical narrative detailing governing document precedence (Transmittal T-118, IFC Model Rev C, EOR Criteria Rev 2), site snow and drift physics, seismic effective weight calculation (including 20% snow), diaphragm grillage analysis, classification justification ($\Delta_{\text{MDD}} < 2.0 \Delta_{\text{ADVE}}$), and commercial optimization within constructability limits.