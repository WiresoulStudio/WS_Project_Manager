"""
Author: Wiresoul (7.2026)
"""

bl_info = {
    "name": "WS Project Manager",
    "author": "Wiresoul",
    "version": (5, 0, 0),
    "blender": (5, 1, 2),
    "location": "View3D > Sidebar > WS Tools",
    "description": "Project creation, folder management, versioning",
    "category": "Scene",
}

import bpy                                                         #type: ignore
from .project_data import register_project_data, unregister_project_data
from .version_manager import register_version_manager, unregister_version_manager
from .file_extras import register_file_extras, unregister_file_extras, WspOpenProjInExplorer

class WSP_PT_ProjectPanel(bpy.types.Panel):
    """Project Manager Panel"""
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = "WSTools"
    bl_label = "Project Manager"

    def draw(self, context):
        layout: bpy.types.UILayout = self.layout                   #type: ignore
        wsp = context.scene.wspData

        if wsp.current_project_name:
            layout.label(text=f"Current Project: {wsp.current_project_name}")
            layout.label(text=f"    Setup: {wsp.current_project_setup}")
            layout.operator("wsp.open_p_explorer", icon='FILE_FOLDER')
        else:
            layout.label(text="Current Project: None")

def register():
    """Register calsses to Blender"""
    #pylint: disable=assignment-from-no-return
    bpy.utils.register_class(WspOpenProjInExplorer)
    bpy.utils.register_class(WSP_PT_ProjectPanel)
    register_project_data()
    register_file_extras()
    register_version_manager()

def unregister():
    """Unregister calsses from Blender"""
    unregister_version_manager()
    unregister_file_extras()
    unregister_project_data()
    bpy.utils.unregister_class(WSP_PT_ProjectPanel)
    bpy.utils.unregister_class(WspOpenProjInExplorer)

if __name__ == "__main__":
    register()
