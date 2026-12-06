
bl_info = {
    "name": "Shadow SNB Camera Tools",
    "author": "DiamondFox2306",
    "version": (1, 0, 0),
    "blender": (5, 0, 1), # Will bump down when i've verified older versions
    "location": "File > Import/Export",
    "description": "Import and export SNB camera animation data",
    "category": "Import-Export",
}

import bpy
from bpy.props import StringProperty
from bpy_extras.io_utils import ImportHelper, ExportHelper

if "bpy" in locals():
    import importlib

    if "import_snb" in locals():
        importlib.reload(import_snb)

    if "export_snb" in locals():
        importlib.reload(export_snb)

class IMPORT_OT_snb_camera(bpy.types.Operator, ImportHelper):
    bl_idname = "import_scene.snb_camera"
    bl_label = "Import SNB Camera"
    bl_options = {"PRESET", "UNDO"}

    filename_ext = ".snb"
    filter_glob: StringProperty(default="*.snb;*.SNB", options={"HIDDEN"})

    def execute(self, context):
        from . import import_snb
        return import_snb.import_snb(self.filepath, context.scene)

class EXPORT_OT_snb_camera(bpy.types.Operator, ExportHelper):
    bl_idname = "export_scene.snb_camera"
    bl_label = "Export SNB Camera"
    bl_options = {"PRESET"}

    filename_ext = ".snb"
    filter_glob: StringProperty(default="*.snb;*.SNB", options={"HIDDEN"})

    def execute(self, context):
        from . import export_snb
        return export_snb.save(self.filepath, context.scene)

def menu_func_import(self, context):
    self.layout.operator(IMPORT_OT_snb_camera.bl_idname, text="Shadow SNB Camera (.snb)")

def menu_func_export(self, context):
    self.layout.operator(EXPORT_OT_snb_camera.bl_idname, text="Shadow SNB Camera (.snb)")


def register():
    bpy.utils.register_class(IMPORT_OT_snb_camera)
    bpy.utils.register_class(EXPORT_OT_snb_camera)

    bpy.types.TOPBAR_MT_file_import.append(menu_func_import)
    bpy.types.TOPBAR_MT_file_export.append(menu_func_export)


def unregister():
    bpy.types.TOPBAR_MT_file_export.remove(menu_func_export)
    bpy.types.TOPBAR_MT_file_import.remove(menu_func_import)

    bpy.utils.unregister_class(EXPORT_OT_snb_camera)
    bpy.utils.unregister_class(IMPORT_OT_snb_camera)


if __name__ == "__main__":
    register()
