bl_info = {
    "name": "SNB Camera Import",
    "author": "DiamondFox2306",
    "version": (1, 0, 0),
    "blender": (2, 80, 0),
    "location": "File > Import > SNB Camera (.snb)",
    "description": "Import SNB camera animation data",
    "category": "Import-Export",
}

import bpy
import struct
import math
from bpy_extras.io_utils import ImportHelper

TRACK_CAM = {
    0x00000101: (0, 1),
    0x00000201: (2, 1),
    0x00000401: (1, -1),
}

TRACK_TGT = {
    0x00040001: (0, 1),
    0x00080001: (2, 1),
    0x00100001: (1, -1),
}

CAMERA_ROLL = 0x00200012

def import_snb(filepath, scene):
    with open(filepath, "rb") as file:
        data = file.read()

    nsmc_offset = struct.unpack_from("<I", data, 12)[0]
    scene_offset = nsmc_offset + struct.unpack_from("<I", data, nsmc_offset + 8)[0]

    start_frame, end_frame, track_count, track_info_offset = struct.unpack_from("<ffII", data, scene_offset + 4)

    tracks = {}
    keyframe_offset = nsmc_offset + 0x10

    for track_index in range(track_count):
        track_info = nsmc_offset + track_info_offset + track_index * 40
        track_id = struct.unpack_from("<I", data, track_info)[0]
        keyframe_count, keyframe_size = struct.unpack_from("<II", data, track_info + 28)

        keyframes = []

        for i in range(keyframe_count):
            if keyframe_size == 8:
                keyframes.append(struct.unpack_from("<ff", data, keyframe_offset))
            else:
                frame, rotation = struct.unpack_from("<Hh", data, keyframe_offset)
                keyframes.append((frame, rotation * 360 / 65536))

            keyframe_offset += keyframe_size

        tracks[track_id] = keyframes

    scene.render.fps = 30
    scene.frame_start = int(start_frame)
    scene.frame_end = int(end_frame)

    def create_empty(name):
        empty = bpy.data.objects.new(name, None)
        scene.collection.objects.link(empty)
        return empty

    camera_rig = create_empty("Camera Rig")
    camera_target = create_empty("Camera Target")

    camera = bpy.data.objects.new("Camera", bpy.data.cameras.new("Camera"))
    camera.data.lens_unit = "FOV"
    camera.data.angle = 1.0472

    scene.collection.objects.link(camera)
    camera.parent = camera_rig

    tracking = camera_rig.constraints.new("TRACK_TO")
    tracking.target = camera_target
    tracking.track_axis = "TRACK_NEGATIVE_Z"
    tracking.up_axis = "UP_Y"

    for obj, position_tracks in ((camera_rig, TRACK_CAM), (camera_target, TRACK_TGT)):
        for track_id, (axis, direction) in position_tracks.items():
            for frame, value in tracks.get(track_id, []):
                obj.location[axis] = value * direction
                obj.keyframe_insert("location", index=axis, frame=frame)
        
    for frame, degrees in tracks.get(CAMERA_ROLL, []):
        camera.rotation_euler[2] = math.radians(degrees)
        camera.keyframe_insert("rotation_euler", index=2, frame=frame)

    for obj in (camera_rig, camera_target, camera):
        if obj.animation_data and obj.animation_data.action:
            for fcurve in obj.animation_data.action.fcurves:
                for keyframe in fcurve.keyframe_points:
                    keyframe.interpolation = "LINEAR"

class IMPORT_OT_snb_camera(bpy.types.Operator, ImportHelper):
    bl_idname = "import_scene.snb_camera"
    bl_label = "Import SNB Camera"
    bl_options = {"UNDO"}

    filename_ext = ".snb"
    filter_glob: bpy.props.StringProperty(default="*.snb;*.SNB", options={"HIDDEN"})

    def execute(self, context):
        import_snb(self.filepath, context.scene)
        return {"FINISHED"}

def menu_func_import(self, context):
    self.layout.operator(IMPORT_OT_snb_camera.bl_idname, text="SNB Camera (.snb)")

def register():
    bpy.utils.register_class(IMPORT_OT_snb_camera)
    bpy.types.TOPBAR_MT_file_import.append(menu_func_import)

def unregister():
    bpy.types.TOPBAR_MT_file_import.remove(menu_func_import)
    bpy.utils.unregister_class(IMPORT_OT_snb_camera)

if __name__ == "__main__":
    register()
