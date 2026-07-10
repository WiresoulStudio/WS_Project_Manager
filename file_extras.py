"""
Helper operators
"""

import os
import sys
import subprocess
import bpy                                                         #type: ignore

def open_folder_in_explorer(folder):
    

    if sys.platform.startswith("win"):
        os.startfile(folder)
    elif sys.platform == "darwin":  # macOS
        subprocess.Popen(["open", folder])
    else:  # Linux and others
        subprocess.Popen(["xdg-open", folder])

class WspOpenBlendInExplorer(bpy.types.Operator):
    """Open Blend File Location in Explorer"""
    bl_idname = "wsp.open_f_explorer"
    bl_label = "Reveal in Explorer"
    bl_options = {'REGISTER'}

    def execute(self, context):
        filepath = bpy.data.filepath
        if not filepath:
            self.report({'WARNING'}, "File not saved yet")
            return {'CANCELLED'}
        folder = os.path.dirname(bpy.path.abspath(filepath))
        open_folder_in_explorer(folder)

        return {"FINISHED"}
    
class WspOpenProjInExplorer(bpy.types.Operator):
    """Open Project Root Location in Explorer"""
    bl_idname = "wsp.open_p_explorer"
    bl_label = "Open in Explorer"
    bl_options = {'REGISTER'}

    def execute(self, context):
        wsp = context.scene.wspData
        filepath = wsp.current_project_root
        if not filepath:
            self.report({'WARNING'}, "Project not saved")
            return {'CANCELLED'}
        folder = bpy.path.abspath(filepath)
        open_folder_in_explorer(folder)

        return {"FINISHED"}

class WSP_PT_FilePanel(bpy.types.Panel):
    """File Extras Panel"""
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = "WSTools"
    bl_label = "File Extras"
    bl_parent_id = "WSP_PT_ProjectPanel"

    def draw(self, context):
        layout: bpy.types.UILayout = self.layout                   #type: ignore
        wsp = context.scene.wspData

        if bpy.data.filepath:
            layout.operator("wsp.open_f_explorer", icon='FILE_FOLDER')

def register_file_extras():
    """Register calsses to Blender"""
    bpy.utils.register_class(WspOpenBlendInExplorer)
    bpy.utils.register_class(WSP_PT_FilePanel)

def unregister_file_extras():
    """Unregister calsses from Blender"""

    bpy.utils.unregister_class(WSP_PT_FilePanel)
    bpy.utils.unregister_class(WspOpenBlendInExplorer)
