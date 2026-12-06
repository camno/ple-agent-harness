### Deliverable Summary

**File Delivered**: `submission/model.ifc`  
**Standard**: IFC4 (ISO-10303-21 STEP Physical File)  
**Campus Layout Instance**: `p6_002`

---

### Key Results and Compliance

1. **Building Footprints & 3D Massing (Addendum A & Program)**:
   - **DH_P1** (Phase 1, south area): Footprint $[70, 160] \times [25, 75]$ ($4\,500\,\text{m}^2$, aspect ratio $1.8 \le 2.5$). Two storeys at elevations $0.0\,\text{m}$ and $4.5\,\text{m}$ (height $9.0\,\text{m}$, floor-to-floor $4.5\,\text{m}$ within $[3.2, 5.5]\,\text{m}$), providing $\text{GFA} = 9\,000\,\text{m}^2 \ge 7\,200\,\text{m}^2$.
   - **DH_P2** (Phase 2, north area): Footprint $[70, 160] \times [205, 255]$ ($4\,500\,\text{m}^2$, aspect ratio $1.8 \le 2.5$). Two storeys at elevations $0.0\,\text{m}$ and $4.5\,\text{m}$ (height $9.0\,\text{m}$, floor-to-floor $4.5\,\text{m}$), providing $\text{GFA} = 9\,000\,\text{m}^2 \ge 7\,200\,\text{m}^2$.
   - **SUB** (Phase 1, north area): Footprint $[192, 232] \times [185, 210]$ ($1\,000\,\text{m}^2$, height $6.0\,\text{m}$).
   - **CTP** (Phase 1, north area): Footprint $[192, 232] \times [220, 240]$ ($800\,\text{m}^2$, height $6.0\,\text{m}$, $L_w = 100.0\,\text{dB}$).
   - **GEN** (Phase 1, north area): Footprint $[262, 287] \times [215, 235]$ ($500\,\text{m}^2$, height $4.0\,\text{m}$, $L_w = 106.0\,\text{dB}$).
   - **BRM** (Phase 1, north area): Footprint $[250, 285] \times [195, 205]$ ($350\,\text{m}^2 \ge 300\,\text{m}^2$, height $6.0\,\text{m}$).
   - **RET** (Phase 1, southwest area): Footprint $[12, 62] \times [12, 47]$ ($1\,750\,\text{m}^2$, height $0.0\,\text{m}$, extruded from $z = -0.3\,\text{m}$ to $0.0\,\text{m}$).

2. **17 Binding Conditions of Approval Verified**:
   - **c1 (Setbacks $\ge 18\,\text{m}$)**: Minimum building setback from parcel boundaries is $25.0\,\text{m}$ (RET and BRM exempt per §2.3).
   - **c2 (Lot coverage $\le 15.1\%$)**: Aggregate building footprint is $11\,300\,\text{m}^2$ ($12.61\%$ of the $89\,600\,\text{m}^2$ parcel).
   - **c3 (Apparatus access $\le 18\,\text{m}$)**: Conforming access road passes within $16.0\,\text{m}$ of DH_P1, $16.0\,\text{m}$ of DH_P2, $16.0\,\text{m}$ of SUB, $0.0\,\text{m}$ of CTP, and $12.0\,\text{m}$ of GEN.
   - **c4 (Hazard separation $\ge 28\,\text{m}$)**: Separation between GEN (Class H-1) and all occupied buildings is $\ge 30.0\,\text{m}$ ($30.0\,\text{m}$ to SUB and CTP, $102.0\,\text{m}$ to DH_P2, $173.0\,\text{m}$ to DH_P1).
   - **c5 (Approved south frontage entrance)**: Main road begins at $(176, 0)$ on the south frontage edge ($y = 0$, within $2\,\text{m}$ per §8.4).
   - **c6 & c8 (Wetland buffers $\ge 8\,\text{m}$)**: Minimum distance to WET1 is $15.0\,\text{m}$ and to WET2 is $24.0\,\text{m}$ across all structures and road polylines.
   - **c7 (Stormwater retention $\ge 11.8\%$)**: Total impervious surface is $13\,124\,\text{m}^2$ (roofs: $11\,300\,\text{m}^2$, paved roads: $1\,824\,\text{m}^2$), requiring $1\,548.6\,\text{m}^2$ retention; provided basin area is $1\,750.0\,\text{m}^2$.
   - **c9 (Acoustic limit $\le 42.35\,\text{dB(A)}$)**:
     - Phase 1: R1 = $42.11\,\text{dB(A)}$, R2 = $38.62\,\text{dB(A)}$.
     - Full build-out: R1 = $37.62\,\text{dB(A)}$, R2 = $38.63\,\text{dB(A)}$.
   - **c10 (Generator visual screening)**: 3D lines of sight from R1 ($z = 1.7\,\text{m}$) and R2 ($z = 1.7\,\text{m}$) to all corners, top, and base of GEN are completely intercepted by SUB, CTP, and BRM in both Phase 1 and full build-out.
   - **c11 (MV minimum drawn length)**: Total drawn MV length ($246.6\,\text{m}$) exceeds maximum served straight-line distance ($176.5\,\text{m}$).
   - **c12 (Total design-to-cost cap $\le 473$)**: Weighted utility quantity is $1.0 \times 246.6\,\text{m} + 0.3 \times 304.0\,\text{m} = 337.83 \le 473$ (well below reference cost $454.7$).
   - **c13 (MV continuous routing & graph)**: Continuous path from utility entry $(320, 195)$ via `mv_util` to SUB, and from SUB via `mv_p1_dh1` and `mv_p2_dh2` to DH_P1 and DH_P2, with typed graph edges (`utility_feed`, `power_feed`).
   - **c14 (Phase 1 utility cost cap $\le 314$)**: Weighted Phase 1 quantity is $1.0 \times 212.2\,\text{m} + 0.3 \times 304.0\,\text{m} = 303.39 \le 314$.
   - **c15 (Phase 1 standalone compliance)**: All Phase 1 scope independently complies with all applicable requirements.
   - **c16 (Phase 1 scope allocation)**: Phase 2 scope contains only DH_P2; Phase 1 contains only Phase 1 buildings.
   - **c17 (Utility cross-phase separation)**: No utility line is routed beneath any building of a different phase.

3. **IFC4 BIM Formatting**:
   - Every building is modeled as an `IfcBuilding` with an `IfcExtrudedAreaSolid` (`'Body','SweptSolid'`).
   - `DCD_Layout` identity property sets attached to each building with `LayoutId`, `LayoutType`, `Phase`, `HeightM`, and `GrossFloorAreaM2`.
   - `IfcBuildingStorey` entities aggregated under each building with elevations strictly inside solid volumes.
   - `DCD_Networks` property set embedded on `IfcSite` containing the serialized JSON networks and graph payload.