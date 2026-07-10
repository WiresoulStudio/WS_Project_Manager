"""
Version manager
"""

import os
import sys
import subprocess
import bpy                                                         #type: ignore

class VersionEntry(bpy.types.PropertyGroup):
    """ Numeric version index (e.g., 1, 2, 3) """
    version_number: bpy.props.IntProperty(
        name="Version",
        description="Numeric version index",
        default=0,
        min=0
    ) #type: ignore

    filepath: bpy.props.StringProperty(
        name="File path",
        description="Absolute path to this version .blend",
        subtype='FILE_PATH',
        default=""
    ) #type: ignore

    # Commit comment stored inside the version file (text block)
    comment: bpy.props.StringProperty(
        name="Comment",
        description="Commit comment for this version",
        default=""
    ) #type: ignore

class WSVData(bpy.types.PropertyGroup):
    """Collection of common properties for scene"""  

    versions: bpy.props.CollectionProperty(type=VersionEntry)      #type: ignore
    active_version: bpy.props.IntProperty()                        #type: ignore

    commit_comment: bpy.props.StringProperty(
        name="Commit Comment",
        description="Comment for the next version save",
        default=""
    ) #type: ignore

    current_comment: bpy.props.StringProperty(
        name="Current Comment",
        description="Comment of the current version",
        default="Initial Commit"
    ) #type: ignore

    current_version: bpy.props.IntProperty(
        name="Current Version",
        description="Numeric version index",
        default=1
    ) #type: ignore

def clear_all_assets():
    # Objects
    for ob in bpy.data.objects:
        ob.asset_clear()
    # Collections
    for col in bpy.data.collections:
        col.asset_clear()
    # Materials
    for mat in bpy.data.materials:
        mat.asset_clear()
    # Node groups
    for ng in bpy.data.node_groups:
        ng.asset_clear()
    # Images
    for img in bpy.data.images:
        img.asset_clear()
    # Worlds
    for world in bpy.data.worlds:
        world.asset_clear()
    # Actions
    for act in bpy.data.actions:
        act.asset_clear()
    # Brushes
    for brush in bpy.data.brushes:
        brush.asset_clear()
    # Texts
    for txt in bpy.data.texts:
        txt.asset_clear()


class WsvSaveNewVersion(bpy.types.Operator):
    """Save incremental version with comment"""
    bl_idname = "wsv.save_version"
    bl_label = "Save New Version"
    bl_options = {'REGISTER'}

    def execute(self, context):
        wsv = context.scene.wsvData

        # Ensure file is saved at least once
        current_path = bpy.data.filepath
        if not current_path:
            self.report({'ERROR'}, "File must be saved before creating versions")
            return {'CANCELLED'}

        # Save the current file "as is"
        bpy.ops.wm.save_mainfile()

        # Paths
        folder = os.path.dirname(current_path)
        filename = os.path.basename(current_path)
        name, ext = os.path.splitext(filename)

        versions_dir = os.path.join(folder, "_Versions")
        os.makedirs(versions_dir, exist_ok=True)

        new_filename = f"{name}_v{wsv.current_version:03d}{ext}"
        new_path = os.path.join(versions_dir, new_filename)
        new_comment = wsv.commit_comment
        wsv.commit_comment = ""

        clear_all_assets()

        bpy.ops.wm.save_as_mainfile(filepath=new_path, copy=True, compress=True)
        bpy.ops.wm.revert_mainfile()

        wsv = context.scene.wsvData

        entry = wsv.versions.add()
        entry.version_number = wsv.current_version
        entry.filepath = new_path
        entry.comment = wsv.current_comment

        wsv.current_comment = new_comment
        wsv.current_version += 1

        bpy.ops.wm.save_mainfile()
        return {"FINISHED"}

class WsvOpenVersion(bpy.types.Operator):
    """Open the selected version in a new Blender instance"""
    bl_idname = "wsv.open_version"
    bl_label = "Open Selected Version"
    bl_options = {'REGISTER'}

    def execute(self, context):
        wsv = context.scene.wsvData

        # Ensure a valid selection
        if not (0 <= wsv.active_version < len(wsv.versions)):
            self.report({'WARNING'}, "No version selected")
            return {'CANCELLED'}

        entry = wsv.versions[wsv.active_version]
        filepath = entry.filepath

        if not os.path.isfile(filepath):
            self.report({'ERROR'}, f"Version file not found:\n{filepath}")
            return {'CANCELLED'}

        # Launch new Blender instance with the selected file
        try:
            subprocess.Popen([sys.argv[0], filepath])
        except Exception as e:
            self.report({'ERROR'}, f"Could not open Blender: {e}")
            return {'CANCELLED'}

        self.report({'INFO'}, f"Opening version v{entry.version_number:03d}")
        return {'FINISHED'}
    
class WSV_UL_versions(bpy.types.UIList):
    """List of saved versions with comments"""

    def draw_item(self, context, layout, data, item, icon, active_data, active_propname, index):
        # item is a VersionEntry
        if self.layout_type in {'DEFAULT', 'COMPACT'}:
            layout.label(text=f"{item.version_number:03d}: {item.comment}")
        elif self.layout_type == 'GRID':
            layout.alignment = 'CENTER'
            layout.label(text=f"{item.version_number:03d}")
    
class WSV_PT_VersionPanel(bpy.types.Panel):
    """Version Control Panel"""
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = "WSTools"
    bl_label = "Version Control"
    bl_parent_id = "WSP_PT_ProjectPanel"

    def draw(self, context):
        layout: bpy.types.UILayout = self.layout                   #type: ignore
        wsv = context.scene.wsvData

        if not bpy.data.filepath:
            layout.label(text="File not saved!")
            return


        # Commit comment input
        layout.label(text="Version Comment:")
        layout.prop(wsv, "commit_comment", text="")

        # Buttons row
        has_comment = bool(wsv.commit_comment.strip())
        row = layout.row()
        if has_comment:
            row.operator("wsv.save_version", icon='FILE_TICK', text="Save New Version")
        else:
            row.enabled = False
            row.operator("wsv.save_version", icon='FILE_TICK', text="Cannot Save Without Comment!")

        # Version list
        layout.template_list(
            "WSV_UL_versions", "",  # list type and unique ID
            wsv, "versions",        # data source
            wsv, "active_version",  # active index
            rows=4
        )

    
        row = layout.row()
        # Open Version button enabled only if a version is selected
        row.enabled = (0 <= wsv.active_version < len(wsv.versions))
        row.operator("wsv.open_version", icon='FILE_BLEND')

def register_version_manager():
    """Register calsses to Blender"""
    bpy.utils.register_class(VersionEntry)
    bpy.utils.register_class(WSVData)
    bpy.types.Scene.wsvData = bpy.props.PointerProperty(type=WSVData)#type: ignore
    bpy.utils.register_class(WsvSaveNewVersion)
    bpy.utils.register_class(WsvOpenVersion)
    bpy.utils.register_class(WSV_UL_versions)
    bpy.utils.register_class(WSV_PT_VersionPanel)


def unregister_version_manager():
    """Unregister calsses from Blender"""

    bpy.utils.unregister_class(WSV_PT_VersionPanel)
    bpy.utils.unregister_class(WSV_UL_versions)
    bpy.utils.unregister_class(WsvOpenVersion)
    bpy.utils.unregister_class(WsvSaveNewVersion)
    del bpy.types.Scene.wsvData                                    #type: ignore
    bpy.utils.unregister_class(WSVData)
    bpy.utils.unregister_class(VersionEntry)
