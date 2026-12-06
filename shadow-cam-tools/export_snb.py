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
    roll_keys = []
    if camera.animation_data and camera.animation_data.action:
        action = camera.animation_data.action

        for fcurve in action.fcurves:
            if fcurve.data_path == "rotation_euler" and fcurve.array_index == 2:
                for keyframe in fcurve.keyframe_points:
                    frame = int(keyframe.co.x)
                    value = math.degrees(keyframe.co.y)
                    roll_keys.append((frame, value))
    if roll_keys:
        tracks[CAMERA_ROLL] = roll_keys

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

def write_nsmc(file, keyframe_size, scene_data_offset):
    header = struct.pack(
        "<4s3I",
        b"NSMC",
        keyframe_size,
        scene_data_offset,
        0,
    )

    file.write(header)

def write_tracks(file, tracks):
    for track_id in list(TRACK_CAM) + list(TRACK_TGT):
        for frame, value in tracks[track_id]:
            file.write(struct.pack("<ff", frame, value))
    if CAMERA_ROLL in tracks:
        for frame, value in tracks[CAMERA_ROLL]:
            rotation = round(value * 65536 / 360)
            rotation = ((rotation + 32768) & 0xFFFF) - 32768
            file.write(struct.pack("<Hh", int(frame), rotation))

def write_info(file, tracks, start, end):
    data_offset = 16
    for track_id in tracks:
        keyframes = tracks[track_id]
        size = 4 if track_id == CAMERA_ROLL else 8
        file.write(struct.pack(
            "<IIIffffIII",
            track_id,
            0x00020002,
            0,
            start,
            end,
            keyframes[0][0],
            keyframes[-1][0],
            len(keyframes),
            size,
            data_offset,
        ))
        data_offset += len(keyframes) * size

def write_scene(file, start, end, num_tracks, info_offset):
    file.write(struct.pack("<IffIIfII", 0x10010002, start, end, num_tracks, info_offset, 30.0, 0, 0))

def write_nof0(file, num_tracks, info_offset, scene_data_offset, nof0_size):
    pointers = [info_offset + i * 40 + 36 for i in range(num_tracks)] + [scene_data_offset + 16]
    file.write(struct.pack("<4s3I", b"NOF0", nof0_size - 8, len(pointers), 0))
    for pointer in pointers:
        file.write(struct.pack("<HH", pointer, 0))
    file.write(b"\x00" * (nof0_size - 16 - 4 * len(pointers)))

def write_nend(file):
    nend = struct.pack("<4s3I", b"NEND", 8, 0, 0)
    file.write(nend)

def save(filepath, scene):

    camera = bpy.context.active_object

    if not camera or camera.type != 'CAMERA':
        raise ValueError("Select camera to export")

    camera_rig = camera.parent

    if not camera_rig:
        raise ValueError("Camera has no parent empty")

    camera_target = None

    for constraint in camera_rig.constraints:
        if constraint.type == 'TRACK_TO':
            camera_target = constraint.target
            break

    if not camera_target:
        raise ValueError("No constraint to look target")

    tracks = build_tracks(camera_rig, camera_target, camera)

    has_roll = CAMERA_ROLL in tracks

    num_tracks = len(tracks)

    nsmc_size = 48
    key_bytes = 0

    for track_id, keyframes in tracks.items():
        size = 4 if track_id == CAMERA_ROLL else 8
        key_bytes += len(keyframes) * size

    nsmc_size += key_bytes + (40 * num_tracks)
    nsmc_pad = -nsmc_size % 16
    nsmc_size += nsmc_pad

    nsmc_index = 32
    nof0_index = nsmc_index + nsmc_size

    nof0_size = 16 + 4 * (num_tracks + 1)

    if not has_roll:
        nof0_size += 4

    info_offset = 16 + key_bytes
    scene_data_offset = info_offset + 40 * num_tracks
    keyframe_size = nsmc_size - 8

    start = float(scene.frame_start)
    end = float(scene.frame_end)

    with open(filepath, "wb") as file:
        write_nsif(file, 24, nsmc_index, nsmc_size, nof0_index, nof0_size)
        write_nsmc(file, keyframe_size, scene_data_offset)
        write_tracks(file, tracks)
        write_info(file, tracks, start, end)
        write_scene(file, start, end, num_tracks, info_offset)
        file.write(b"\x00" * nsmc_pad)
        write_nof0(file, num_tracks, info_offset, scene_data_offset, nof0_size)
        write_nend(file)

    return {"FINISHED"}
