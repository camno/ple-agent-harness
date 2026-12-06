### Coordination Summary & Deliverables

#### Key Deliverables
1. **Model Script**: `output/solution.py`
   - Self-contained executable script that reconstructs the data hall coordination background and routes all three overhead MEP services using `ifcopenshell==0.8.4` and `numpy`.
   - Runs headless and deterministically in under 1 second (well within the 300 s threshold) without any network access or runtime PNG dependencies.
   - Accepts an optional output path via `sys.argv[1]`, defaulting to `output/model.ifc`.
2. **Coordinated 3D Model**: `output/model.ifc`
   - Fully compliant IFC4 building model containing 227 physical elements and complete property sets.
   - Validated cleanly via `ifcopenshell.validate.validate(..., express_rules=True)` with **0 schema or rule violations**.
3. **Drawing-Note Reconciliation Log**: `output/reconciliation.json`
   - Sidecar diagnostics file detailing room geometry, grid and tile offsets, equipment schedules, clear headroom, and service elevations extracted from drawing sheets `A-101`, `A-301`, `A-601`, `A-602`, `E-101`, `M-101`, and `F-101`.

---

### Key Technical Results & Compliance Verification

- **Room Geometry & Spatial Hierarchy**:
  - Interior bounds: 27,000 mm (X, East-West, 45 tiles × 600 mm) by 21,600 mm (Y, North-South, 36 tiles × 600 mm).
  - Vertical datum: Finished Floor Level (FFL) at $Z = 0.000\text{ mm}$, top of structural slab at $Z = -900\text{ mm}$, underside of ceiling deck / soffit at $Z = +5,000\text{ mm}$.
  - Hierarchy: `IfcProject` $\rightarrow$ `IfcSite` $\rightarrow$ `IfcBuilding` $\rightarrow$ `IfcBuildingStorey` ("Level 0"). All element placements use metre translation matrices scaled to project millimetre units.

- **Coordination Background Elements**:
  - **Structural Columns**: 12 interior $500 \times 500\text{ mm}$ columns running full clear height from $Z = -900\text{ mm}$ to $+5,000\text{ mm}$ across Grids 1–4 ($X \in \{1350, 9450, 17550, 25650\}\text{ mm}$) and Grids B–D ($Y \in \{5400, 10800, 16200\}\text{ mm}$) with `Pset_DCM_Column`.
  - **Server Racks**: 128 cabinets modeled as `IfcFurniture`/`USERDEFINED`/`"Rack"` ($600 \times 1200 \times 2000\text{ mm}$, 42 RU) across Rows A to F:
    - Row A (22 racks, $Y = 17,400\text{ mm}$, Facing: `SOUTH`, Tiles A05–A26)
    - Row B (21 racks, $Y = 15,000\text{ mm}$, Facing: `NORTH`, Tiles B05–B25)
    - Row C (22 racks, $Y = 12,000\text{ mm}$, Facing: `SOUTH`, Tiles C05–C26)
    - Row D (21 racks, $Y = 9,600\text{ mm}$, Facing: `NORTH`, Tiles D05–D25)
    - Row E (22 racks, $Y = 6,600\text{ mm}$, Facing: `SOUTH`, Tiles E05–E26)
    - Row F (20 racks, $Y = 4,200\text{ mm}$, Facing: `NORTH`, Tiles F05–F24)
    - Each rack populated with `Pset_DCM_Rack` (`RackTag`, `RU`, `AirflowFacing`, `HeatLoadKW`, `FirstTile`, `LastTile`).
  - **Cold Aisle Containment**: 3 containment roofs over cold aisles A–B ($Y = 16,200\text{ mm}$), C–D ($Y = 10,800\text{ mm}$), and E–F ($Y = 5,400\text{ mm}$) at underside elevation $Z = 2,400\text{ mm}$ (width 1,200 mm, thickness 25.4 mm), split cleanly around Grid 2 column to avoid clashes.
  - **PDUs**: 6 units ($1000\text{ W} \times 900\text{ D} \times 2000\text{ H mm}$) positioned at the West end of each row ($X = 1,880\text{ mm}$) with `Pset_DCM_PDU`. The $1,800\text{ mm}$ dedicated overhead space ($Z = 2,000$ to $3,800\text{ mm}$) is preserved clash-free.
  - **CRAH Units**: 10 units with `Pset_DCM_CRAH`:
    - 4 perimeter units along the South wall ($Y = 450\text{ mm}$, $1200 \times 900 \times 2000\text{ mm}$, 100 kW, DN100).
    - 6 in-row CRAHs at the East end of each rack row ($600 \times 1200 \times 2000\text{ mm}$, 35 kW, DN50).
  - **Sprinkler Grid**: 37 sprinkler heads with `Pset_DCM_Sprinkler`:
    - 28 ceiling heads at deflector elevation $Z = 4,150\text{ mm}$ on a $4 \times 7$ grid.
    - 9 cold aisle containment heads (3 per aisle) at deflector elevation $Z = 2,350\text{ mm}$.
  - **Access Floor & Voids**: `IfcSlab` floor ($Z = -50$ to $0\text{ mm}$) featuring an `IfcOpeningElement` with `IfcRelVoidsElement` at the chilled water vertical penetration ($X = 800\text{ mm}, Y = 3,600\text{ mm}$).

- **MEP Service Routing & Tiering**:
  - **Telecom Cable Tray** (`IfcCableCarrierSegment`/`CABLETRAYSEGMENT`):
    - Profile: $600\text{ mm}$ wide $\times 100\text{ mm}$ high; centerline $Z = 2,850\text{ mm}$ (elevation band: $2,800$ to $2,900\text{ mm}$).
    - Enters at $(0, 2400, 2850)\text{ mm}$, runs to North-South header at $X = 2,000\text{ mm}$, branching to serve 100% of all 6 rows along their length.
  - **Power Busway** (`IfcCableSegment`/`BUSBARSEGMENT`):
    - Profile: $125\text{ mm}$ wide $\times 140\text{ mm}$ high; centerline $Z = 3,270\text{ mm}$ (elevation band: $3,200$ to $3,340\text{ mm}$).
    - Achieves exactly $300.0\text{ mm}$ vertical clearance above cable tray ($3,200\text{ mm} - 2,900\text{ mm}$).
    - Enters at $(0, 3000, 3270)\text{ mm}$, connects through header at $X = 2,000\text{ mm}$, branching to serve 100% of all 6 rows.
  - **Chilled Water Piping** (`IfcPipeSegment`/`RIGIDSEGMENT`):
    - Steel pipe DN100 (OD $114.3\text{ mm}$) with $25.4\text{ mm}$ insulation ($165.1\text{ mm}$ effective OD).
    - Enters overhead at $(0, 3600, 3600)\text{ mm}$, transitions via vertical drop segment (`ObjectType="ChilledWaterPipe_Drop"`) at $X = 800\text{ mm}$ into under-floor plenum at $Z = -450\text{ mm}$ (clear of slab at $-900\text{ mm}$ and floor at $-50\text{ mm}$).
    - Under-floor header and branches serve 100% of each row (distance $0\text{ mm}$) and reach all 10 CRAHs ($392.9\text{ mm}$ to $670.4\text{ mm}$ clearance, well within the $2,500\text{ mm}$ limit).

- **Mechanical Check Gates**:
  - **Clashes**: **0 hard clashes > 2 mm** across all solid combinations.
  - **PDU Clearance**: **0 violations** of the $1,800\text{ mm}$ dedicated space above all 6 PDUs.
  - **Sprinkler Clearance**: **0 violations** of the $460\text{ mm}$ deflector clearance. Overhead services peak at $Z = 3,340\text{ mm}$ (busway) and $3,682.6\text{ mm}$ (entry pipe), maintaining $\ge 467.4\text{ mm}$ below the $4,150\text{ mm}$ deflectors.
  - **Headroom**: Minimum overhead service clearance is $2,800\text{ mm}$ (bottom of cable tray), exceeding the $2,600\text{ mm}$ code minimum.
  - **Connectivity & Coverage**: 100% coverage across all 6 rows for all 3 services, each forming a single contiguous connected network back to its service entry.