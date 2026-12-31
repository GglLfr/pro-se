bl_info = {
    "name": "Global Ribbon Curve Exporter",
    "author": "Chime Tian",
    "version": (1, 0, 2),
    "blender": (5, 2, 0),
    "location": "File > Export > glTF 2.0",
    "description": "Scans scene curves and embeds them into glTF root extras.",
    "category": "Import-Export",
}

import bpy
from mathutils import Vector

class glTF2ExportUserExtension:
    def __init__(self):
        pass

    def gather_gltf_hook(self, gltf2_object, export_settings):
        all_curves_data = {}

        for obj in bpy.context.scene.objects:
            if obj.type == 'CURVE':
                curve_data = obj.data
                extrude_value = curve_data.extrude
                splines_data = []

                for spline in curve_data.splines:
                    points_data = []

                    if spline.type == 'BEZIER':
                        for p in spline.bezier_points:
                            co = obj.matrix_world @ p.co
                            h_left = obj.matrix_world @ p.handle_left
                            h_right = obj.matrix_world @ p.handle_right

                            points_data.append({
                                "co": [co.x, co.y, co.z],
                                "handle_left": [h_left.x, h_left.y, h_left.z],
                                "handle_right": [h_right.x, h_right.y, h_right.z],
                                "tilt": p.tilt,
                                "handle_type_left": str(p.handle_type_left),
                                "handle_type_right": str(p.handle_type_right)
                            })
                    else:
                        for p in spline.points:
                            co = obj.matrix_world @ Vector(p.co[:3])
                            points_data.append({
                                "co": [co.x, co.y, co.z],
                                "radius": p.radius,
                                "tilt": p.tilt
                            })

                    splines_data.append({
                        "spline_type": spline.type,
                        "cyclic": spline.use_cyclic_u,
                        "points": points_data
                    })

                all_curves_data[obj.name] = {
                    "extrude": extrude_value,
                    "splines": splines_data
                }

        # Inject curve data into the root glTF extras container
        if all_curves_data:
            if gltf2_object.extras is None:
                gltf2_object.extras = {}
            gltf2_object.extras["scene_curves"] = all_curves_data
            print("Successfully embedded curve data into glTF root extras!")

def register():
    pass

def unregister():
    pass
