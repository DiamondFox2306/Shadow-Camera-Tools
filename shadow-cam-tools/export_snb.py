import bpy
import struct
import math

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

def build_tracks(camera_rig, camera_target, camera):
    tracks = {}

    for obj, position_tracks in ((camera_rig, TRACK_CAM), (camera_target, TRACK_TGT)):
        action = obj.animation_data.action

        for track_id, (axis, direction) in position_tracks.items():
            tracks[track_id] = []

            for fcurve in action.fcurves:
                if fcurve.data_path == "location" and fcurve.array_index == axis:
                    for keyframe in fcurve.keyframe_points:
                        frame = keyframe.co.x
                        value = keyframe.co.y * direction
                        tracks[track_id].append((frame, value))

    tracks[CAMERA_ROLL] = []

    action = camera.animation_data.action

    for fcurve in action.fcurves:
        if fcurve.data_path == "rotation_euler" and fcurve.array_index == 2:
            for keyframe in fcurve.keyframe_points:
                frame = int(keyframe.co.x)
                value = math.degrees(keyframe.co.y)

                tracks[CAMERA_ROLL].append((frame, value))

    return tracks

def write_nsif(file, size, nsmc_index, nsmc_size, nof0_index, nof0_size):
    header = struct.pack(
        "<4s7I",
        b"NSIF",
        size,
        1,
        nsmc_index,
        nsmc_size,
        nof0_index,
        nof0_size,
        1,
    )

    file.write(header)

def write_tracks(file, tracks):
    for track_id in list(TRACK_CAM) + list(TRACK_TGT):
        for frame, value in tracks[track_id]:
            file.write(struct.pack("<ff", frame, value))
    for frame, value in tracks[CAMERA_ROLL]:
        rotation = round(value * 65536 / 360)
        file.write(struct.pack("<Hh", int(frame), rotation))

def write_nend(file):
    nend = struct.pack("<4s3I", b"NEND", 8, 0, 0)
    file.write(nend)

def save(filepath, scene):
    camera_rig = bpy.data.objects.get("Camera Rig")
    camera_target = bpy.data.objects.get("Camera Target")
    camera = next((child for child in camera_rig.children if child.type == "CAMERA"), None)

    if not camera_rig or not camera_target or not camera:
        return {"CANCELLED"}

    tracks = build_tracks(camera_rig, camera_target, camera)
            
    with open(filepath, "wb") as file:
        write_nsif(file, 24, 32, 2528, 2560, 48)
        write_tracks(file, tracks)
        write_nend(file)

    return {"FINISHED"}
