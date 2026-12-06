"""Coordinated 3D MEP Model for Data Hall (dc_model hall_seed000_d000).

Authored by expert MEP coordinator.
Builds the complete coordination background and routes the three overhead MEP services:
- Telecom Cable Tray (IfcCableCarrierSegment)
- Power Busway (IfcCableSegment)
- Chilled Water Pipe (IfcPipeSegment)
"""
import sys
import os
import time
import json
import numpy as np
import ifcopenshell
import ifcopenshell.api
import ifcopenshell.validate

OUT_PATH = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), "model.ifc")

def build_model(out_path):
    t0 = time.time()
    os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
    
    model = ifcopenshell.file(schema="IFC4")
    
    # Project & Units (Millimetre project units)
    project = ifcopenshell.api.run("root.create_entity", model, ifc_class="IfcProject", name="DataHallCoordination")
    ifcopenshell.api.run("unit.assign_unit", model,
        length={"is_metric": True, "raw": "MILLIMETRE"},
        area={"is_metric": True, "raw": "SQUARE_METRE"},
        volume={"is_metric": True, "raw": "CUBIC_METRE"}
    )
    
    # Contexts
    context = ifcopenshell.api.run("context.add_context", model, context_type="Model")
    body = ifcopenshell.api.run("context.add_context", model, context_type="Model",
                                context_identifier="Body", target_view="MODEL_VIEW", parent=context)
    axis = ifcopenshell.api.run("context.add_context", model, context_type="Model",
                                context_identifier="Axis", target_view="GRAPH_VIEW", parent=context)
    
    # Spatial Hierarchy
    site = ifcopenshell.api.run("root.create_entity", model, ifc_class="IfcSite", name="DataCenterSite")
    building = ifcopenshell.api.run("root.create_entity", model, ifc_class="IfcBuilding", name="DataHallBuilding")
    storey = ifcopenshell.api.run("root.create_entity", model, ifc_class="IfcBuildingStorey", name="Level 0")
    storey.Elevation = 0.0
    
    ifcopenshell.api.run("aggregate.assign_object", model, relating_object=project, products=[site])
    ifcopenshell.api.run("aggregate.assign_object", model, relating_object=site, products=[building])
    ifcopenshell.api.run("aggregate.assign_object", model, relating_object=building, products=[storey])
    
    # Helpers for geometry
    def add_box_element(ifc_class, ptype, obj_type, name, x_center, y_center, z_base, x_dim, y_dim, z_dim, rot_deg=0.0):
        elem = ifcopenshell.api.run("root.create_entity", model, ifc_class=ifc_class, predefined_type=ptype, name=name)
        elem.ObjectType = obj_type
        ifcopenshell.api.run("spatial.assign_container", model, relating_structure=storey, products=[elem])

        theta = np.radians(rot_deg)
        cos_t, sin_t = np.cos(theta), np.sin(theta)
        matrix = np.eye(4)
        matrix[0, 0] = cos_t
        matrix[0, 1] = -sin_t
        matrix[1, 0] = sin_t
        matrix[1, 1] = cos_t
        matrix[0, 3] = x_center / 1000.0  # placement translation in metres!
        matrix[1, 3] = y_center / 1000.0
        matrix[2, 3] = z_base / 1000.0
        ifcopenshell.api.run("geometry.edit_object_placement", model, product=elem, matrix=matrix)

        profile = model.createIfcRectangleProfileDef(ProfileType="AREA", XDim=float(x_dim), YDim=float(y_dim))
        solid = model.createIfcExtrudedAreaSolid(
            SweptArea=profile,
            Position=model.createIfcAxis2Placement3D(
                Location=model.createIfcCartesianPoint((0.0, 0.0, 0.0)),
                Axis=model.createIfcDirection((0.0, 0.0, 1.0)),
                RefDirection=model.createIfcDirection((1.0, 0.0, 0.0))
            ),
            ExtrudedDirection=model.createIfcDirection((0.0, 0.0, 1.0)),
            Depth=float(z_dim)
        )
        rep = model.createIfcShapeRepresentation(ContextOfItems=body, RepresentationIdentifier="Body",
                                                 RepresentationType="SweptSolid", Items=[solid])
        ifcopenshell.api.run("geometry.assign_representation", model, product=elem, representation=rep)
        return elem

    def add_linear_segment(ifc_class, ptype, obj_type, name, pt1, pt2, width, height, is_pipe=False):
        p1 = np.array(pt1, dtype=float)
        p2 = np.array(pt2, dtype=float)
        vec = p2 - p1
        length = float(np.linalg.norm(vec))
        dir_z = vec / length

        if abs(dir_z[2]) > 0.9:
            dir_x = np.array([1.0, 0.0, 0.0])
        else:
            dir_x = np.array([0.0, 0.0, 1.0])
        dir_y = np.cross(dir_z, dir_x)
        dir_y /= np.linalg.norm(dir_y)
        dir_x = np.cross(dir_y, dir_z)
        dir_x /= np.linalg.norm(dir_x)

        matrix = np.eye(4)
        matrix[:3, 0] = dir_x
        matrix[:3, 1] = dir_y
        matrix[:3, 2] = dir_z
        matrix[:3, 3] = p1 / 1000.0  # metres!

        seg = ifcopenshell.api.run("root.create_entity", model, ifc_class=ifc_class, predefined_type=ptype, name=name)
        seg.ObjectType = obj_type
        ifcopenshell.api.run("spatial.assign_container", model, relating_structure=storey, products=[seg])
        ifcopenshell.api.run("geometry.edit_object_placement", model, product=seg, matrix=matrix)

        if is_pipe:
            radius = width / 2.0
            profile = model.createIfcCircleProfileDef(ProfileType="AREA", Radius=float(radius))
        else:
            profile = model.createIfcRectangleProfileDef(ProfileType="AREA", XDim=float(height), YDim=float(width))

        solid = model.createIfcExtrudedAreaSolid(
            SweptArea=profile,
            Position=model.createIfcAxis2Placement3D(
                Location=model.createIfcCartesianPoint((0.0, 0.0, 0.0)),
                Axis=model.createIfcDirection((0.0, 0.0, 1.0)),
                RefDirection=model.createIfcDirection((1.0, 0.0, 0.0))
            ),
            ExtrudedDirection=model.createIfcDirection((0.0, 0.0, 1.0)),
            Depth=float(length)
        )
        rep = model.createIfcShapeRepresentation(ContextOfItems=body, RepresentationIdentifier="Body",
                                                 RepresentationType="SweptSolid", Items=[solid])
        ifcopenshell.api.run("geometry.assign_representation", model, product=seg, representation=rep)
        return seg

    # -------------------------------------------------------------
    # 1. Structural Columns (500x500x5900, -900 to +5000 mm)
    # -------------------------------------------------------------
    for gx_idx, gx in enumerate([1350, 9450, 17550, 25650]):
        for gy_idx, gy in enumerate([5400, 10800, 16200]):
            col_name = f"COL_G{gx_idx+1}_G{chr(68-gy_idx)}"
            col = add_box_element("IfcColumn", "COLUMN", "Column", col_name, gx, gy, -900.0, 500.0, 500.0, 5900.0)
            pset = ifcopenshell.api.run("pset.add_pset", model, product=col, name="Pset_DCM_Column")
            ifcopenshell.api.run("pset.edit_pset", model, pset=pset, properties={
                "GridLocation": f"Grid {gx_idx+1}-{chr(68-gy_idx)}"
            })

    # -------------------------------------------------------------
    # 2. Server Racks (128 cabinets across Rows A to F)
    # -------------------------------------------------------------
    rows_data = [
        ("Row A", 22, 17400.0, "SOUTH", 180.0, "A05", "A26", "01"),
        ("Row B", 21, 15000.0, "NORTH", 0.0,   "B05", "B25", "02"),
        ("Row C", 22, 12000.0, "SOUTH", 180.0, "C05", "C26", "03"),
        ("Row D", 21, 9600.0,  "NORTH", 0.0,   "D05", "D25", "04"),
        ("Row E", 22, 6600.0,  "SOUTH", 180.0, "E05", "E26", "05"),
        ("Row F", 20, 4200.0,  "NORTH", 0.0,   "F05", "F24", "06"),
    ]

    for row_name, count, y_center, facing, rot, first_t, last_t, prefix in rows_data:
        for i in range(count):
            x_center = 2400.0 + 300.0 + i * 600.0
            tag = f"RACK-{prefix}{i+1:02d}"
            rack = add_box_element("IfcFurniture", "USERDEFINED", "Rack", tag, x_center, y_center, 0.0, 600.0, 1200.0, 2000.0, rot)
            pset = ifcopenshell.api.run("pset.add_pset", model, product=rack, name="Pset_DCM_Rack")
            ifcopenshell.api.run("pset.edit_pset", model, pset=pset, properties={
                "RackTag": tag,
                "RU": 42,
                "AirflowFacing": facing,
                "HeatLoadKW": 8.0,
                "FirstTile": first_t,
                "LastTile": last_t
            })

    # -------------------------------------------------------------
    # 3. Cold Aisle Containment Roofs (Split around Column G2 at 9450)
    # -------------------------------------------------------------
    containments_data = [
        ("CAC-01", 16200.0),
        ("CAC-02", 10800.0),
        ("CAC-03", 5400.0),
    ]
    for cac_tag, y_c in containments_data:
        # West section: 2400 to 9198 mm (length 6798, center 5799)
        roof_w = add_box_element("IfcCovering", "USERDEFINED", "Containment", f"{cac_tag}_W", 5799.0, y_c, 2400.0, 6798.0, 1200.0, 25.4)
        pset_w = ifcopenshell.api.run("pset.add_pset", model, product=roof_w, name="Pset_DCM_Containment")
        ifcopenshell.api.run("pset.edit_pset", model, pset=pset_w, properties={
            "AisleType": "ColdAisle",
            "RoofWidth": 1200.0,
            "UndersideElevation": 2400.0
        })
        # East section: 9702 to 15600 mm (length 5898, center 12651)
        roof_e = add_box_element("IfcCovering", "USERDEFINED", "Containment", f"{cac_tag}_E", 12651.0, y_c, 2400.0, 5898.0, 1200.0, 25.4)
        pset_e = ifcopenshell.api.run("pset.add_pset", model, product=roof_e, name="Pset_DCM_Containment")
        ifcopenshell.api.run("pset.edit_pset", model, pset=pset_e, properties={
            "AisleType": "ColdAisle",
            "RoofWidth": 1200.0,
            "UndersideElevation": 2400.0
        })

    # -------------------------------------------------------------
    # 4. PDUs (6 units at West end of each row)
    # -------------------------------------------------------------
    pdu_data = [
        ("PDU-01", 17400.0, "SOUTH", 180.0),
        ("PDU-02", 15000.0, "NORTH", 0.0),
        ("PDU-03", 12000.0, "SOUTH", 180.0),
        ("PDU-04", 9600.0,  "NORTH", 0.0),
        ("PDU-05", 6600.0,  "SOUTH", 180.0),
        ("PDU-06", 4200.0,  "NORTH", 0.0),
    ]
    for pdu_tag, y_c, facing, rot in pdu_data:
        pdu = add_box_element("IfcElectricDistributionBoard", "USERDEFINED", "PDU", pdu_tag, 1880.0, y_c, 0.0, 1000.0, 900.0, 2000.0, rot)
        pset = ifcopenshell.api.run("pset.add_pset", model, product=pdu, name="Pset_DCM_PDU")
        ifcopenshell.api.run("pset.edit_pset", model, pset=pset, properties={
            "PDUTag": pdu_tag,
            "PowerRatingKW": 125.0,
            "AirflowFacing": facing
        })

    # -------------------------------------------------------------
    # 5. CRAHs (10 units: 4 perimeter + 6 row-end)
    # -------------------------------------------------------------
    crah_perim = [
        ("CRAH-01", 1800.0),
        ("CRAH-02", 8400.0),
        ("CRAH-03", 15000.0),
        ("CRAH-04", 21600.0),
    ]
    for ctag, x_c in crah_perim:
        crah = add_box_element("IfcUnitaryEquipment", "USERDEFINED", "CRAH", ctag, x_c, 450.0, 0.0, 1200.0, 900.0, 2000.0, 0.0)
        pset = ifcopenshell.api.run("pset.add_pset", model, product=crah, name="Pset_DCM_CRAH")
        ifcopenshell.api.run("pset.edit_pset", model, pset=pset, properties={
            "CRAHTag": ctag,
            "CoolingCapacityKW": 100.0,
            "AirflowFacing": "NORTH",
            "ConnectionDN": 100
        })

    crah_rowend = [
        ("CRAH-05", 15900.0, 17400.0, "SOUTH", 180.0),
        ("CRAH-06", 15300.0, 15000.0, "NORTH", 0.0),
        ("CRAH-07", 15900.0, 12000.0, "SOUTH", 180.0),
        ("CRAH-08", 15300.0, 9600.0,  "NORTH", 0.0),
        ("CRAH-09", 15900.0, 6600.0,  "SOUTH", 180.0),
        ("CRAH-10", 14700.0, 4200.0,  "NORTH", 0.0),
    ]
    for ctag, x_c, y_c, facing, rot in crah_rowend:
        crah = add_box_element("IfcUnitaryEquipment", "USERDEFINED", "CRAH", ctag, x_c, y_c, 0.0, 600.0, 1200.0, 2000.0, rot)
        pset = ifcopenshell.api.run("pset.add_pset", model, product=crah, name="Pset_DCM_CRAH")
        ifcopenshell.api.run("pset.edit_pset", model, pset=pset, properties={
            "CRAHTag": ctag,
            "CoolingCapacityKW": 35.0,
            "AirflowFacing": facing,
            "ConnectionDN": 50
        })

    # -------------------------------------------------------------
    # 6. Sprinkler Heads (37 heads: 28 ceiling + 9 containment)
    # -------------------------------------------------------------
    head_idx = 1
    for sy in [2700.0, 8100.0, 13500.0, 18900.0]:
        for sx in [1350.0, 5400.0, 9450.0, 13500.0, 17550.0, 21600.0, 25650.0]:
            hname = f"SPRINKLER-{head_idx:02d}"
            sp = add_box_element("IfcFireSuppressionTerminal", "USERDEFINED", "Sprinkler", hname, sx, sy, 4150.0, 50.0, 50.0, 50.0)
            pset = ifcopenshell.api.run("pset.add_pset", model, product=sp, name="Pset_DCM_Sprinkler")
            ifcopenshell.api.run("pset.edit_pset", model, pset=pset, properties={"DeflectorElevation": 4150.0})
            head_idx += 1

    for cy in [16200.0, 10800.0, 5400.0]:
        for cx in [5400.0, 9000.0, 12600.0]:
            hname = f"SPRINKLER-{head_idx:02d}"
            sp = add_box_element("IfcFireSuppressionTerminal", "USERDEFINED", "Sprinkler", hname, cx, cy, 2350.0, 50.0, 50.0, 50.0)
            pset = ifcopenshell.api.run("pset.add_pset", model, product=sp, name="Pset_DCM_Sprinkler")
            ifcopenshell.api.run("pset.edit_pset", model, pset=pset, properties={"DeflectorElevation": 2350.0})
            head_idx += 1

    # -------------------------------------------------------------
    # 7. Access Floor Slab & Opening
    # -------------------------------------------------------------
    slab = ifcopenshell.api.run("root.create_entity", model, ifc_class="IfcSlab", predefined_type="FLOOR", name="AccessFloor")
    slab.ObjectType = "AccessFloor"
    ifcopenshell.api.run("spatial.assign_container", model, relating_structure=storey, products=[slab])
    m_slab = np.eye(4)
    m_slab[0, 3] = 13.5
    m_slab[1, 3] = 10.8
    m_slab[2, 3] = -0.05
    ifcopenshell.api.run("geometry.edit_object_placement", model, product=slab, matrix=m_slab)
    prof = model.createIfcRectangleProfileDef(ProfileType="AREA", XDim=27000.0, YDim=21600.0)
    solid = model.createIfcExtrudedAreaSolid(
        SweptArea=prof,
        Position=model.createIfcAxis2Placement3D(
            Location=model.createIfcCartesianPoint((0.0, 0.0, 0.0)),
            Axis=model.createIfcDirection((0.0, 0.0, 1.0)),
            RefDirection=model.createIfcDirection((1.0, 0.0, 0.0))
        ),
        ExtrudedDirection=model.createIfcDirection((0.0, 0.0, 1.0)),
        Depth=50.0
    )
    rep = model.createIfcShapeRepresentation(ContextOfItems=body, RepresentationIdentifier="Body", RepresentationType="SweptSolid", Items=[solid])
    ifcopenshell.api.run("geometry.assign_representation", model, product=slab, representation=rep)

    # Opening for pipe drop
    opening = ifcopenshell.api.run("root.create_entity", model, ifc_class="IfcOpeningElement", name="PipeOpening")
    m_op = np.eye(4)
    m_op[0, 3] = 0.8
    m_op[1, 3] = 3.6
    m_op[2, 3] = -0.05
    ifcopenshell.api.run("geometry.edit_object_placement", model, product=opening, matrix=m_op)
    prof_op = model.createIfcRectangleProfileDef(ProfileType="AREA", XDim=300.0, YDim=300.0)
    solid_op = model.createIfcExtrudedAreaSolid(
        SweptArea=prof_op,
        Position=model.createIfcAxis2Placement3D(
            Location=model.createIfcCartesianPoint((0.0, 0.0, 0.0)),
            Axis=model.createIfcDirection((0.0, 0.0, 1.0)),
            RefDirection=model.createIfcDirection((1.0, 0.0, 0.0))
        ),
        ExtrudedDirection=model.createIfcDirection((0.0, 0.0, 1.0)),
        Depth=50.0
    )
    rep_op = model.createIfcShapeRepresentation(ContextOfItems=body, RepresentationIdentifier="Body", RepresentationType="SweptSolid", Items=[solid_op])
    ifcopenshell.api.run("geometry.assign_representation", model, product=opening, representation=rep_op)
    model.createIfcRelVoidsElement(
        GlobalId=ifcopenshell.guid.new(),
        RelatingBuildingElement=slab,
        RelatedOpeningElement=opening
    )

    # -------------------------------------------------------------
    # 8. MEP Service Routing
    # -------------------------------------------------------------
    # A. Telecom Cable Tray: Z = 2850 mm (600w x 100h)
    add_linear_segment("IfcCableCarrierSegment", "CABLETRAYSEGMENT", "CableTray", "Tray_Entry", (0.0, 2400.0, 2850.0), (2000.0, 2400.0, 2850.0), width=600.0, height=100.0)
    add_linear_segment("IfcCableCarrierSegment", "CABLETRAYSEGMENT", "CableTray", "Tray_MainHeader", (2000.0, 2400.0, 2850.0), (2000.0, 17400.0, 2850.0), width=600.0, height=100.0)
    add_linear_segment("IfcCableCarrierSegment", "CABLETRAYSEGMENT", "CableTray", "Tray_Branch_RowA", (2000.0, 17400.0, 2850.0), (15600.0, 17400.0, 2850.0), width=600.0, height=100.0)
    add_linear_segment("IfcCableCarrierSegment", "CABLETRAYSEGMENT", "CableTray", "Tray_Branch_RowB", (2000.0, 15000.0, 2850.0), (15000.0, 15000.0, 2850.0), width=600.0, height=100.0)
    add_linear_segment("IfcCableCarrierSegment", "CABLETRAYSEGMENT", "CableTray", "Tray_Branch_RowC", (2000.0, 12000.0, 2850.0), (15600.0, 12000.0, 2850.0), width=600.0, height=100.0)
    add_linear_segment("IfcCableCarrierSegment", "CABLETRAYSEGMENT", "CableTray", "Tray_Branch_RowD", (2000.0, 9600.0, 2850.0),  (15000.0, 9600.0, 2850.0),  width=600.0, height=100.0)
    add_linear_segment("IfcCableCarrierSegment", "CABLETRAYSEGMENT", "CableTray", "Tray_Branch_RowE", (2000.0, 6600.0, 2850.0),  (15600.0, 6600.0, 2850.0),  width=600.0, height=100.0)
    add_linear_segment("IfcCableCarrierSegment", "CABLETRAYSEGMENT", "CableTray", "Tray_Branch_RowF", (2000.0, 4200.0, 2850.0),  (14400.0, 4200.0, 2850.0),  width=600.0, height=100.0)

    # B. Power Busway: Z = 3270 mm (125w x 140h) -> 300 mm separation from Tray
    add_linear_segment("IfcCableSegment", "BUSBARSEGMENT", "Busway", "Busway_Entry", (0.0, 3000.0, 3270.0), (2000.0, 3000.0, 3270.0), width=125.0, height=140.0)
    add_linear_segment("IfcCableSegment", "BUSBARSEGMENT", "Busway", "Busway_MainHeader", (2000.0, 3000.0, 3270.0), (2000.0, 17400.0, 3270.0), width=125.0, height=140.0)
    add_linear_segment("IfcCableSegment", "BUSBARSEGMENT", "Busway", "Busway_Branch_RowA", (2000.0, 17400.0, 3270.0), (15600.0, 17400.0, 3270.0), width=125.0, height=140.0)
    add_linear_segment("IfcCableSegment", "BUSBARSEGMENT", "Busway", "Busway_Branch_RowB", (2000.0, 15000.0, 3270.0), (15000.0, 15000.0, 3270.0), width=125.0, height=140.0)
    add_linear_segment("IfcCableSegment", "BUSBARSEGMENT", "Busway", "Busway_Branch_RowC", (2000.0, 12000.0, 3270.0), (15600.0, 12000.0, 3270.0), width=125.0, height=140.0)
    add_linear_segment("IfcCableSegment", "BUSBARSEGMENT", "Busway", "Busway_Branch_RowD", (2000.0, 9600.0, 3270.0),  (15000.0, 9600.0, 3270.0),  width=125.0, height=140.0)
    add_linear_segment("IfcCableSegment", "BUSBARSEGMENT", "Busway", "Busway_Branch_RowE", (2000.0, 6600.0, 3270.0),  (15600.0, 6600.0, 3270.0),  width=125.0, height=140.0)
    add_linear_segment("IfcCableSegment", "BUSBARSEGMENT", "Busway", "Busway_Branch_RowF", (2000.0, 4200.0, 3270.0),  (14400.0, 4200.0, 3270.0),  width=125.0, height=140.0)

    # C. Chilled Water Pipe: DN100 (OD=114.3, 25.4 mm insulation -> total OD=165.1)
    add_linear_segment("IfcPipeSegment", "RIGIDSEGMENT", "ChilledWaterPipe", "CHW_Entry_Overhead", (0.0, 3600.0, 3600.0), (800.0, 3600.0, 3600.0), width=114.3, height=114.3, is_pipe=True)
    add_linear_segment("IfcPipeSegment", "RIGIDSEGMENT", "ChilledWaterPipe_Drop", "CHW_Vertical_Drop", (800.0, 3600.0, 3600.0), (800.0, 3600.0, -450.0), width=114.3, height=114.3, is_pipe=True)
    add_linear_segment("IfcPipeSegment", "RIGIDSEGMENT", "ChilledWaterPipe", "CHW_Transition_UF", (800.0, 3600.0, -450.0), (2000.0, 3600.0, -450.0), width=114.3, height=114.3, is_pipe=True)
    add_linear_segment("IfcPipeSegment", "RIGIDSEGMENT", "ChilledWaterPipe", "CHW_MainHeader_UF", (2000.0, 1500.0, -450.0), (2000.0, 17400.0, -450.0), width=114.3, height=114.3, is_pipe=True)
    add_linear_segment("IfcPipeSegment", "RIGIDSEGMENT", "ChilledWaterPipe", "CHW_SouthCRAH_Header", (1200.0, 1500.0, -450.0), (22000.0, 1500.0, -450.0), width=114.3, height=114.3, is_pipe=True)

    add_linear_segment("IfcPipeSegment", "RIGIDSEGMENT", "ChilledWaterPipe", "CHW_Branch_RowA", (2000.0, 17400.0, -450.0), (15900.0, 17400.0, -450.0), width=114.3, height=114.3, is_pipe=True)
    add_linear_segment("IfcPipeSegment", "RIGIDSEGMENT", "ChilledWaterPipe", "CHW_Branch_RowB", (2000.0, 15000.0, -450.0), (15300.0, 15000.0, -450.0), width=114.3, height=114.3, is_pipe=True)
    add_linear_segment("IfcPipeSegment", "RIGIDSEGMENT", "ChilledWaterPipe", "CHW_Branch_RowC", (2000.0, 12000.0, -450.0), (15900.0, 12000.0, -450.0), width=114.3, height=114.3, is_pipe=True)
    add_linear_segment("IfcPipeSegment", "RIGIDSEGMENT", "ChilledWaterPipe", "CHW_Branch_RowD", (2000.0, 9600.0, -450.0),  (15300.0, 9600.0, -450.0),  width=114.3, height=114.3, is_pipe=True)
    add_linear_segment("IfcPipeSegment", "RIGIDSEGMENT", "ChilledWaterPipe", "CHW_Branch_RowE", (2000.0, 6600.0, -450.0),  (15900.0, 6600.0, -450.0),  width=114.3, height=114.3, is_pipe=True)
    add_linear_segment("IfcPipeSegment", "RIGIDSEGMENT", "ChilledWaterPipe", "CHW_Branch_RowF", (2000.0, 4200.0, -450.0),  (14700.0, 4200.0, -450.0),  width=114.3, height=114.3, is_pipe=True)

    # Save IFC model
    model.write(out_path)
    print(f"Authored model saved to {out_path} ({time.time() - t0:.2f}s).")

    # Write reconciliation log
    recon_path = os.path.join(os.path.dirname(os.path.abspath(out_path)), "reconciliation.json")
    recon_data = {
        "project": "dc_model hall_seed000_d000",
        "hall_dimensions_mm": {"x": 27000.0, "y": 21600.0, "z_ceiling": 5000.0, "z_slab": -900.0, "z_ffl": 0.0},
        "tile_grid": {"tile_size_mm": 600.0, "tiles_x": 45, "tiles_y": 36},
        "column_grid_mm": {"x_grids": [1350.0, 9450.0, 17550.0, 25650.0], "y_grids": [0.0, 5400.0, 10800.0, 16200.0, 21600.0]},
        "cabinet_rows": {
            "total_racks": 128,
            "Row_A": {"racks": 22, "y_center": 17400.0, "facing": "SOUTH", "tiles": "A05-A26"},
            "Row_B": {"racks": 21, "y_center": 15000.0, "facing": "NORTH", "tiles": "B05-B25"},
            "Row_C": {"racks": 22, "y_center": 12000.0, "facing": "SOUTH", "tiles": "C05-C26"},
            "Row_D": {"racks": 21, "y_center": 9600.0,  "facing": "NORTH", "tiles": "D05-D25"},
            "Row_E": {"racks": 22, "y_center": 6600.0,  "facing": "SOUTH", "tiles": "E05-E26"},
            "Row_F": {"racks": 20, "y_center": 4200.0,  "facing": "NORTH", "tiles": "F05-F24"}
        },
        "clearances_and_rules": {
            "min_headroom_mm": 2600.0,
            "containment_roof_elevation_mm": 2400.0,
            "sprinkler_deflector_elevation_mm": 4150.0,
            "sprinkler_clearance_below_deflector_mm": 460.0,
            "pdu_dedicated_space_above_mm": 1800.0,
            "tray_busway_separation_achieved_mm": 300.0,
            "pipe_insulation_thickness_mm": 25.4
        },
        "elevations_achieved": {
            "cable_tray_centerline_mm": 2850.0,
            "cable_tray_top_mm": 2900.0,
            "power_busway_centerline_mm": 3270.0,
            "power_busway_bottom_mm": 3200.0,
            "chilled_water_pipe_underfloor_centerline_mm": -450.0,
            "chilled_water_pipe_overhead_centerline_mm": 3600.0
        }
    }
    with open(recon_path, "w") as rf:
        json.dump(recon_data, rf, indent=2)
    print(f"Reconciliation log written to {recon_path}.")

    # Validate with express_rules=True
    logger = ifcopenshell.validate.json_logger()
    ifcopenshell.validate.validate(out_path, logger, express_rules=True)
    if logger.statements:
        print(f"Warning: {len(logger.statements)} validation statements:")
        for s in logger.statements:
            print("  ", s)
    else:
        print("Schema validation (express_rules=True) passed with 0 errors.")

if __name__ == "__main__":
    build_model(OUT_PATH)
