import bpy

def save(filepath, scene):
    camera_rig = bpy.data.objects.get("Camera Rig")
    camera_target = bpy.data.objects.get("Camera Target")

    if not camera_rig or not camera_target:
        return {"CANCELLED"}

    cam_action = camera_rig.animation_data.action
    tgt_action = camera_target.animation_data.action

    if not cam_action or not tgt_action:
        return {"CANCELLED"}

    with open(filepath + ".txt", "w") as file:
        for fcurve in (cam_action, tgt_action):
            for keyframe in fcurve.keyframe_points:
                frame = int(keyframe.co.x)
                value = keyframe.co.y
                file.write(f"{frame}: {value}\n")

    return {"FINISHED"}
