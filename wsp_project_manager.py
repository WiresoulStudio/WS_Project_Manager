# type: ignore



"""
Author: Vit Prochazka (3.2023)
"""

bl_info = {
    "name": "WS Project Manager",
    "author": "Wiresoul",
    "version": (4, 1),
    "blender": (5, 0, 0),
    "location": "View3D > Properties > WS Tools",
    "description": "Manage files and versioning",
    "category": "Scene",
}

#pylint: disable=wrong-import-position
#pylint: disable=no-name-in-module
#pylint: disable=assignment-from-no-return
#pylint: disable=invalid-name

import os
import inspect
import sys
import subprocess
import time
import datetime
import bpy                             # type: ignore[reportMissingModuleSource]
from bpy.app.handlers import persistent

################################################################################
#
#   ALL PROPERTIES
#

class VersionEntry(bpy.types.PropertyGroup):
    """ Numeric version index (e.g., 1, 2, 3) """
    version_number: bpy.props.IntProperty(
        name="Version",
        description="Numeric version index",
        default=0,
        min=0
    ) # type: ignore

    # Absolute path to the version .blend file
    filepath: bpy.props.StringProperty(
        name="File path",
        description="Absolute path to this version .blend",
        subtype='FILE_PATH',
        default=""
    ) # type: ignore

    # Commit comment stored inside the version file (text block)
    comment: bpy.props.StringProperty(
        name="Comment",
        description="Commit comment for this version",
        default=""
    ) # type: ignore

class WSPData(bpy.types.PropertyGroup):
    """Collection of common properties for scene"""

    wsp_project_path: bpy.props.StringProperty(
        name="    ",
        description="Save project to this folder",
        subtype="DIR_PATH"
    ) # type: ignore

    wsp_project_name: bpy.props.StringProperty(
        name="    ",
        description="",
        subtype="FILE_NAME"
    ) # type: ignore

    wsp_setup_type: bpy.props.EnumProperty(
    name="Project Type",
    description="Choose project folder structure",
    items=[
        ('MINIMAL', "Minimal setup", "Lightweight folder structure"),
        ('EMPTY', "Empty setup", "Single folder"),
        ('PRODUCTION', "Production setup", "Full production folder structure"),
        ('VFX', "VFX setup", "Folder structure for VFX"),
    ],
    default='EMPTY'
    )   # type: ignore    

    wsp_commit_comment: bpy.props.StringProperty(
        name="Commit Comment",
        description="Comment for the next version save",
        default=""
    ) # type: ignore

    versions: bpy.props.CollectionProperty(type=VersionEntry) # type: ignore
    active_version: bpy.props.IntProperty() # type: ignore # index for UIList

    current_project_name: bpy.props.StringProperty(
        name="Current Project Name",
        default=""
    ) # type: ignore

    current_project_type: bpy.props.StringProperty(
        name="Current Project Type",
        default=""
    ) # type: ignore

    current_project_folder: bpy.props.StringProperty(
        name="Current Project Folder",
        default="",
        subtype="DIR_PATH"
    ) # type: ignore

    data_source_file: bpy.props.StringProperty(
        name="Data Source File",
        description="Blend file to copy render/output settings from",
        subtype="FILE_PATH"
    )  # type: ignore

    session_start_time: bpy.props.FloatProperty(
        name="Session Start Time",
        description="Unix timestamp marking when the current work session began",
        default=0.0
    ) # type: ignore

    render_start_time: bpy.props.FloatProperty(default=0.0) # type: ignore
    render_time_minutes: bpy.props.FloatProperty(default=0.0) # type: ignore


# MAIN PARENT PANEL

    """Project Manager Panel"""
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = "WSTools"
    bl_label = "Project Manager"

    def draw(self, context):
        layout = self.layout
        wsp = context.scene.wspData

        if wsp.current_project_name:
            layout.label(text=f"Current Project: {wsp.current_project_name}")
            layout.label(text=f"    Type: {wsp.current_project_type}")
        else:
            layout.label(text="Current Project: None")


################################################################################
#
#   CREATE NEW PROJECT
#

def create_folders (wsp_data) -> None:
    """Creates the project folder structure"""
    base_path = os.path.join(wsp_data.wsp_project_path, wsp_data.wsp_project_name)
    base_path = bpy.path.abspath(base_path)

    os.makedirs(os.path.join(base_path, "_Ref"))
    os.makedirs(os.path.join(base_path, "Assets", "_Versions"))
    os.makedirs(os.path.join(base_path, "Assets", "Audio", "Music"))
    os.makedirs(os.path.join(base_path, "Assets", "Audio", "Sund"))
    os.makedirs(os.path.join(base_path, "Assets", "Textures", "HDRi"))
    os.makedirs(os.path.join(base_path, "Assets", "Textures", "PBR"))
    os.makedirs(os.path.join(base_path, "Assets", "Textures", "Custom"))
    os.makedirs(os.path.join(base_path, "Scenes"))
    os.makedirs(os.path.join(base_path, "Incub"))
    os.makedirs(os.path.join(base_path, "RnD"))
    os.makedirs(os.path.join(base_path, "Progress"))
    os.makedirs(os.path.join(base_path, "Render", "SQC"))
    os.makedirs(os.path.join(base_path, "Render", "Stills"))
    os.makedirs(os.path.join(base_path, "Render", "Video"))
    os.makedirs(os.path.join(base_path, "Wrap"))

def create_folders_min (wsp_data) -> None:
    """Creates the project folder structure"""
    base_path = os.path.join(wsp_data.wsp_project_path, wsp_data.wsp_project_name)
    base_path = bpy.path.abspath(base_path)

    os.makedirs(os.path.join(base_path, "_Input"))
    os.makedirs(os.path.join(base_path, "_Ref"))
    os.makedirs(os.path.join(base_path, "Assets"))
    os.makedirs(os.path.join(base_path, "Out"))
    os.makedirs(os.path.join(base_path, "Wrap"))

def create_folders_empty (wsp_data) -> None:
    """Creates the project folder structure"""
    base_path = os.path.join(wsp_data.wsp_project_path, wsp_data.wsp_project_name)
    base_path = bpy.path.abspath(base_path)

    os.makedirs(base_path)

def create_folders_vfx (wsp_data) -> None:
    """Creates the project folder structure"""
    base_path = os.path.join(wsp_data.wsp_project_path, wsp_data.wsp_project_name)
    base_path = bpy.path.abspath(base_path)

    os.makedirs(os.path.join(base_path, "_Input"))
    os.makedirs(os.path.join(base_path, "_HDRs"))
    os.makedirs(os.path.join(base_path, "Assets"))
    os.makedirs(os.path.join(base_path, "BGD_SQC"))
    os.makedirs(os.path.join(base_path, "Out"))
    os.makedirs(os.path.join(base_path, "Wrap"))

def write_project_marker(base_path: str, setup_type: str, project_name: str):
    marker_path = os.path.join(base_path, "wsp_project")
    with open(marker_path, "w", encoding="utf-8") as f:
        f.write(f"name={project_name}\n")
        f.write(f"setup={setup_type}\n")


class WspCreateProject(bpy.types.Operator):
    """Setup project folders"""
    bl_idname = "wsp.create_project"
    bl_label = "Create New Project"
    bl_options = {'REGISTER'}

    def invoke(self, context, event):
        # This opens a centered dialog with your draw() content
        return context.window_manager.invoke_props_dialog(self)

    def draw(self, context):
        c_wsp_data = context.scene.wspData
        layout = self.layout

        layout.label(text="Project Name:")
        layout.prop(c_wsp_data, "wsp_project_name", text="")
        if not c_wsp_data.wsp_project_name.strip():
            layout.label(text="Project name required", icon='ERROR')

        layout.label(text="Project Location:")
        layout.prop(c_wsp_data, "wsp_project_path", text="")
        abs_path = bpy.path.abspath(c_wsp_data.wsp_project_path)
        if not os.path.isdir(abs_path):
            layout.label(text="Invalid folder path", icon='ERROR')

        elif os.path.isdir(os.path.join(abs_path, c_wsp_data.wsp_project_name)):
            layout.label(text="This project already exists!")

        layout.prop(c_wsp_data, "wsp_setup_type", text="Setup")

    def execute(self, context):
        wsp_data = context.scene.wspData

        abs_path = bpy.path.abspath(wsp_data.wsp_project_path)
        if not os.path.isdir(abs_path):
            self.report({'ERROR'}, "Invalid folder path")
            return {'CANCELLED'}
        if not wsp_data.wsp_project_name.strip():
            self.report({'ERROR'}, "Project name is empty")
            return {'CANCELLED'}

        if wsp_data.wsp_setup_type == 'EMPTY':
            create_folders_empty(wsp_data)
        elif wsp_data.wsp_setup_type == 'MINIMAL':
            create_folders_min(wsp_data)
        elif wsp_data.wsp_setup_type == 'VFX':
            create_folders_vfx(wsp_data)
        else:
            create_folders(wsp_data)
        

        project_root = os.path.join(abs_path, wsp_data.wsp_project_name)
        
        write_project_marker(project_root, wsp_data.wsp_setup_type, wsp_data.wsp_project_name)

        bpy.ops.wm.save_as_mainfile(
            'INVOKE_DEFAULT',
            filepath=os.path.join(project_root, "untitled.blend")
        )

        self.report({'INFO'}, f"Project created at {project_root}")
        return {"FINISHED"}

#pylint: disable=invalid-name
class WSP_PT_SetterPanel(bpy.types.Panel):
    """Creates panel for the new project in 3DView"""
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = "WSTools"
    bl_label = "New Project"
    bl_parent_id = "WSP_PT_ProjectPanel"

    def draw(self, context):
        layout = self.layout
        c_wsp_data = context.scene.wspData

        layout.operator(operator=WspCreateProject.bl_idname)



################################################################################
#
#   FILE EXTRAS
#

def copy_rna_properties(src, dst):
    for prop in src.bl_rna.properties:
        ident = prop.identifier

        if prop.is_readonly or ident == "rna_type":
            continue

        try:
            value = src.get(ident, None) if prop.is_idproperty else getattr(src, ident)
        except:
            continue

        if value is None:
            continue

        try:
            setattr(dst, ident, value)
        except:
            continue



class WspLoadAllRenderSettings(bpy.types.Operator):
    """Load all render/output/display settings from data source blend file"""
    bl_idname = "wsp.load_all_settings"
    bl_label = "Load All Render Settings"
    bl_options = {'REGISTER'}

    def execute(self, context):
        wsp = context.scene.wspData
        filepath = bpy.path.abspath(wsp.data_source_file)

        if not os.path.isfile(filepath):
            self.report({'ERROR'}, "Invalid data source file")
            return {'CANCELLED'}

        try:
            # Load the first scene from the external file
            with bpy.data.libraries.load(filepath, link=False) as (data_from, data_to):
                if data_from.scenes:
                    data_to.scenes = [data_from.scenes[0]]

            src_scene = data_to.scenes[0]
            dst_scene = context.scene

            # Copy settings groups
            copy_rna_properties(src_scene.render, dst_scene.render)
            if hasattr(src_scene, "cycles") and hasattr(dst_scene, "cycles"):
                copy_rna_properties(src_scene.cycles, dst_scene.cycles)
            if hasattr(src_scene, "eevee") and hasattr(dst_scene, "eevee"):
                copy_rna_properties(src_scene.eevee, dst_scene.eevee)
            copy_rna_properties(src_scene.display, dst_scene.display)
            copy_rna_properties(src_scene.view_settings, dst_scene.view_settings)

            # Clean up the temporary scene
            bpy.data.scenes.remove(src_scene)
            bpy.ops.outliner.orphans_purge()

        except Exception as e:
            self.report({'ERROR'}, f"Failed to load settings: {e}")
            return {'CANCELLED'}

        

        self.report({'INFO'}, "All settings loaded from data source")
        return {'FINISHED'}


class WspCopyPropertyFromSource(bpy.types.Operator):
    """Copy this property from data source blend file"""
    bl_idname = "wsp.copy_property_from_source"
    bl_label = "Copy From Data Source"
    bl_options = {'REGISTER', 'UNDO'}

    data_path: bpy.props.StringProperty()
    prop_name: bpy.props.StringProperty()

    def execute(self, context):
        wsp = context.scene.wspData
        filepath = bpy.path.abspath(wsp.data_source_file)

        if not filepath or not os.path.isfile(filepath):
            self.report({'ERROR'}, "Invalid data source file")
            return {'CANCELLED'}

        try:
            # Load first scene from source file
            with bpy.data.libraries.load(filepath, link=False) as (data_from, data_to):
                if data_from.scenes:
                    data_to.scenes = [data_from.scenes[0]]

            src_scene = data_to.scenes[0]
            dst_scene = context.scene

            # Resolve the property path
            src_ptr = src_scene.path_resolve(self.data_path, False)
            dst_ptr = dst_scene.path_resolve(self.data_path, False)

            if src_ptr and dst_ptr and hasattr(src_ptr, self.prop_name) and hasattr(dst_ptr, self.prop_name):
                setattr(dst_ptr, self.prop_name, getattr(src_ptr, self.prop_name))
                self.report({'INFO'}, f"Copied {self.prop_name} from source")
            else:
                self.report({'WARNING'}, f"Property {self.prop_name} not found in source")

            bpy.data.scenes.remove(src_scene)

        except Exception as e:
            self.report({'ERROR'}, f"Failed: {e}")
            return {'CANCELLED'}

        return {'FINISHED'}



def wsp_button_context(self, context):
    wsp = context.scene.wspData
    if not wsp.data_source_file or not os.path.isfile(bpy.path.abspath(wsp.data_source_file)):
        return

    ptr = context.button_pointer
    prop = context.button_prop
    if ptr and prop:
        op = self.layout.operator("wsp.copy_property_from_source", text="Copy From Data Source")
        op.data_path = ptr.path_from_id()
        op.prop_name = prop.identifier




class WspOpenExplorer(bpy.types.Operator):
    """Open File in Explorer"""
    bl_idname = "wsp.open_explorer"
    bl_label = "Open File Explorer"
    bl_options = {'REGISTER'}

    def execute(self, context):
        filepath = bpy.data.filepath
        if not filepath:
            self.report({'WARNING'}, "File not saved yet")
            return {'CANCELLED'}
        folder = os.path.dirname(bpy.path.abspath(filepath))

        if sys.platform.startswith("win"):
            os.startfile(folder)
        elif sys.platform == "darwin":  # macOS
            subprocess.Popen(["open", folder])
        else:  # Linux and others
            subprocess.Popen(["xdg-open", folder])

        return {"FINISHED"}

class WSP_PT_FilePanel(bpy.types.Panel):
    """File Extras Panel"""
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = "WSTools"
    bl_label = "File Extras"
    bl_parent_id = "WSP_PT_ProjectPanel"

    def draw(self, context):
        layout = self.layout
        wsp = context.scene.wspData

        if bpy.data.filepath:
            layout.operator("wsp.open_explorer", icon='FILE_FOLDER')

        layout.label(text="Data Source Blend:")
        layout.prop(wsp, "data_source_file", text="")

        # If valid .blend file, show operators
        if wsp.data_source_file and os.path.isfile(bpy.path.abspath(wsp.data_source_file)):
            row = layout.row()
            row.operator("wsp.load_all_settings", icon='IMPORT')

        


################################################################################
#
#   VERSION CONTROL
#

def read_version_comment(filepath: str) -> str:
    """Read commit comment from a .blend file's __VersionComment__ text block."""
    comment = ""
    try:
        with bpy.data.libraries.load(filepath, link=False) as (data_from, data_to):
            if "__VersionComment__" in data_from.texts:
                data_to.texts = ["__VersionComment__"]

        if data_to.texts:
            txt = data_to.texts[0]
            comment = txt.as_string().strip()
            # cleanup
            bpy.data.texts.remove(txt)
    except Exception as e:
        comment = f"Error: {e}"
    return comment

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

def UpdateVersions(context=None):
    """Refresh the versions list in Scene.wspData."""
    if context is None:
        context = bpy.context
    scene = context.scene
    wsp = scene.wspData

    # Clear old entries
    wsp.versions.clear()

    current_path = bpy.data.filepath
    if not current_path:
        return  # file not saved yet

    folder = os.path.dirname(current_path)
    filename = os.path.basename(current_path)
    name, ext = os.path.splitext(filename)

    versions_dir = os.path.join(folder, "_Versions")
    if not os.path.isdir(versions_dir):
        return  # no versions folder yet

    # Collect version files
    files = [f for f in os.listdir(versions_dir)
             if f.startswith(name + "_v") and f.endswith(ext)]
    files.sort()

    for f in files:
        path = os.path.join(versions_dir, f)
        # Extract version number
        try:
            num_str = f[len(name)+2:-len(ext)]  # slice out digits after "_v"
            version_number = int(num_str)
        except ValueError:
            version_number = 0

        comment = read_version_comment(path)

        entry = wsp.versions.add()
        entry.version_number = version_number
        entry.filepath = path
        entry.comment = comment

    # Reset active index if needed
    if wsp.versions:
        wsp.active_version = len(wsp.versions) - 1
    else:
        wsp.active_version = -1


    # Force UI redraw
    for window in bpy.context.window_manager.windows:
        for area in window.screen.areas:
            if area.type == 'VIEW_3D':
                area.tag_redraw()

class WspSaveNewVersion(bpy.types.Operator):
    """Save incremental version with comment"""
    bl_idname = "wsp.save_version"
    bl_label = "Save New Version"
    bl_options = {'REGISTER'}

    def execute(self, context):
        scene = context.scene
        wsp = scene.wspData

        # Ensure file is saved at least once
        current_path = bpy.data.filepath
        if not current_path:
            self.report({'ERROR'}, "File must be saved before creating versions")
            return {'CANCELLED'}

        bpy.ops.wm.save_mainfile()

        # Paths
        folder = os.path.dirname(current_path)
        filename = os.path.basename(current_path)
        name, ext = os.path.splitext(filename)

        versions_dir = os.path.join(folder, "_Versions")
        os.makedirs(versions_dir, exist_ok=True)

        # Find max version number among existing files
        max_version = 0
        for f in os.listdir(versions_dir):
            if f.startswith(name + "_v") and f.endswith(ext):
                try:
                    num_str = f[len(name)+2:-len(ext)]  # slice out the number
                    num = int(num_str)
                    max_version = max(max_version, num)
                except ValueError:
                    pass

        new_version = max_version + 1
        new_filename = f"{name}_v{new_version:03d}{ext}"
        new_path = os.path.join(versions_dir, new_filename)

        # --- Write commit comment into a text block ---
        txt_name = "__VersionComment__"
        if txt_name in bpy.data.texts:
            txt = bpy.data.texts[txt_name]
            txt.clear()
        else:
            txt = bpy.data.texts.new(txt_name)
        txt.write(wsp.wsp_commit_comment.strip())

        clear_all_assets()

        # Save a compressed copy to _Versions, keep working in original file
        bpy.ops.wm.save_as_mainfile(filepath=new_path, copy=True, compress=True)
        bpy.ops.wm.revert_mainfile()
        # Refresh cached version list
        context.scene.wspData.wsp_commit_comment = ""
        UpdateVersions(context)


        # Save current file (like Ctrl+S)
        bpy.ops.wm.save_mainfile()

        #self.report({'INFO'}, f"Saved {new_filename} with comment: {wsp.wsp_commit_comment}")
        return {"FINISHED"}

class WspOpenVersion(bpy.types.Operator):
    """Open the selected version in a new Blender instance"""
    bl_idname = "wsp.open_version"
    bl_label = "Open Selected Version"
    bl_options = {'REGISTER'}

    def execute(self, context):
        wsp = context.scene.wspData

        # Ensure a valid selection
        if not (0 <= wsp.active_version < len(wsp.versions)):
            self.report({'WARNING'}, "No version selected")
            return {'CANCELLED'}

        entry = wsp.versions[wsp.active_version]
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

class WSP_UL_versions(bpy.types.UIList):
    """List of saved versions with comments"""

    def draw_item(self, context, layout, data, item, icon, active_data, active_propname, index):
        # item is a VersionEntry
        if self.layout_type in {'DEFAULT', 'COMPACT'}:
            layout.label(text=f"{item.version_number:03d}: {item.comment}")
        elif self.layout_type == 'GRID':
            layout.alignment = 'CENTER'
            layout.label(text=f"{item.version_number:03d}")

class WspRemoveVersion(bpy.types.Operator):
    """Remove selected version and renumber later ones"""
    bl_idname = "wsp.remove_version"
    bl_label = "Remove Version"
    bl_options = {'REGISTER'}

    def invoke(self, context, event):
        # This opens a centered dialog with your draw() content
        return context.window_manager.invoke_props_dialog(self)

    def draw(self, context):
        layout = self.layout
        layout.label(text="Are you sure you want to delete this version?")
        layout.label(text="This action cannot be undone.", icon='ERROR')

    def execute(self, context):
        wsp = context.scene.wspData

        # Ensure a valid selection
        if not (0 <= wsp.active_version < len(wsp.versions)):
            self.report({'WARNING'}, "No version selected")
            return {'CANCELLED'}

        entry = wsp.versions[wsp.active_version]
        filepath = entry.filepath

        # Delete the file if it exists
        if os.path.isfile(filepath):
            try:
                os.remove(filepath)
            except Exception as e:
                self.report({'ERROR'}, f"Could not delete file: {e}")
                return {'CANCELLED'}

        # Remove from collection
        removed_version = entry.version_number
        wsp.versions.remove(wsp.active_version)

        # Renumber later versions (both filenames and collection entries)
        for i in range(wsp.active_version, len(wsp.versions)):
            v = wsp.versions[i]
            old_path = v.filepath
            folder = os.path.dirname(old_path)
            name, ext = os.path.splitext(os.path.basename(old_path))

            # Rebuild filename with decremented version number
            new_version = v.version_number - 1
            base_name = name.split("_v")[0]
            new_filename = f"{base_name}_v{new_version:03d}{ext}"
            new_path = os.path.join(folder, new_filename)

            # Rename file on disk
            if os.path.exists(old_path):
                os.rename(old_path, new_path)

            # Update entry
            v.version_number = new_version
            v.filepath = new_path

        # Adjust active index
        if wsp.active_version >= len(wsp.versions):
            wsp.active_version = len(wsp.versions) - 1

        self.report({'INFO'}, f"Removed version v{removed_version:03d}")
        return {'FINISHED'}

class WSP_PT_VersionPanel(bpy.types.Panel):
    """Version Control Panel"""
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = "WSTools"
    bl_label = "Version Control"
    bl_parent_id = "WSP_PT_ProjectPanel"

    def draw(self, context):
        layout = self.layout
        wsp = context.scene.wspData

        if not bpy.data.filepath:
            layout.label(text="File not saved!")
            return

        

        # Commit comment input
        layout.label(text="Commit Comment:")
        layout.prop(wsp, "wsp_commit_comment", text="")

        # Buttons row
        has_comment = bool(wsp.wsp_commit_comment.strip())
        row = layout.row()
        if has_comment:
            row.operator("wsp.save_version", icon='FILE_TICK', text="Save New Version")
        else:
            row.enabled = False
            row.operator("wsp.save_version", icon='FILE_TICK', text="Cannot Save Without Comment!")

        # Version list
        layout.template_list(
            "WSP_UL_versions", "",  # list type and unique ID
            wsp, "versions",        # data source
            wsp, "active_version",  # active index
            rows=4
        )

    
        row = layout.row()
        # Open Version button enabled only if a version is selected
        row.enabled = (0 <= wsp.active_version < len(wsp.versions))
        row.operator("wsp.open_version", icon='FILE_BLEND')

        row = layout.row()
        row.enabled = (0 <= wsp.active_version < len(wsp.versions))
        row.operator("wsp.remove_version", icon='TRASH')


################################################################################
#
#   TIME TRACKER
#

def elapsed_time(wsp):
    """
    Compute how many minutes were worked in this session,
    split by calendar day.

    Returns:
        dict: { "YYYY.MM.DD": minutes_float }
    """
    start_ts = wsp.session_start_time
    if start_ts <= 0:
        return {}

    end_ts = time.time()

    # If somehow end < start (clock change, etc.), ignore
    if end_ts <= start_ts:
        return {}

    results = {}

    # Convert timestamps to datetime objects
    start_dt = datetime.datetime.fromtimestamp(start_ts)
    end_dt = datetime.datetime.fromtimestamp(end_ts)

    # Iterate day by day
    current = start_dt

    while current.date() <= end_dt.date():
        day_start = datetime.datetime.combine(current.date(), datetime.time.min)
        day_end   = datetime.datetime.combine(current.date(), datetime.time.max)

        # Clamp the interval to the session boundaries
        interval_start = max(current, start_dt)
        interval_end   = min(day_end, end_dt)

        if interval_end > interval_start:
            seconds = (interval_end - interval_start).total_seconds()
            hours = seconds / 60.0

            date_key = current.strftime("%Y.%m.%d")
            results[date_key] = results.get(date_key, 0.0) + hours

        # Move to next day
        current = day_start + datetime.timedelta(days=1)

    return results


def update_wsp_project_log(wsp, chunks):
    """
    Update the wsp_project file with new time chunks.
    chunks: dict { "YYYY.MM.DD": minutes_float }
    """

    if not chunks:
        return

    project_root = wsp.current_project_folder
    if not project_root:
        return

    marker_path = os.path.join(project_root, "wsp_project")
    if not os.path.isfile(marker_path):
        return

    # Read file
    with open(marker_path, "r", encoding="utf-8") as f:
        lines = f.read().splitlines()

    # Find the "Time Tracker" marker
    try:
        marker_index = lines.index("Time Tracker")
    except ValueError:
        # Marker not found → append it at the end
        lines.append("Time Tracker")
        marker_index = len(lines) - 1

    header = lines[:marker_index + 1]
    log_lines = lines[marker_index + 1:]

    # Parse existing logs into a dict
    # key: (date, name) → (hours, render)
    log_dict = {}

    for line in log_lines:
        parts = [p.strip() for p in line.split(",")]
        if len(parts) != 4:
            continue  # skip malformed lines

        date, name, minutes_str, render_str = parts
        try:
            minutes = float(minutes_str)
            render = float(render_str)
        except ValueError:
            continue

        log_dict[(date, name)] = [minutes, render]

    # Current file name (without extension)
    filepath = bpy.data.filepath
    filename = os.path.splitext(os.path.basename(filepath))[0]

    # Merge new chunks
    last_date = max(chunks.keys())
    for date, minutes in chunks.items():
        key = (date, filename)

        work_minutes = minutes
        render_minutes = wsp.render_time_minutes if date == last_date else 0.0

        if key in log_dict:
            log_dict[key][0] += work_minutes
            log_dict[key][1] += render_minutes
        else:
            log_dict[key] = [work_minutes, render_minutes]  # render time = 0 for now

    # Rebuild log lines
    new_log_lines = []
    for (date, name), (minutes, render) in sorted(log_dict.items()):
        new_log_lines.append(f"{date}, {name}, {minutes:.3f}, {render:.3f}")

    # Write back
    with open(marker_path, "w", encoding="utf-8") as f:
        for line in header:
            f.write(line + "\n")
        for line in new_log_lines:
            f.write(line + "\n")


@persistent
def on_render_post(scene):
    wsp = scene.wspData
    rt = scene.render.frame_render_time  # seconds
    wsp.render_time_minutes += rt / 60.0

def minutes_to_hm(minutes):
    minutes = int(minutes)
    h = minutes // 60
    m = minutes % 60
    return f"{h}:{m:02d}"


def compute_time_statistics(wsp):
    """
    Returns:
        (file_work, file_render, project_work, project_render)
        all as formatted "H:MM" strings
    """

    project_root = wsp.current_project_folder
    if not project_root:
        return ("0:00", "0:00", "0:00", "0:00")

    marker_path = os.path.join(project_root, "wsp_project")
    if not os.path.isfile(marker_path):
        return ("0:00", "0:00", "0:00", "0:00")

    # Current file name
    filepath = bpy.data.filepath
    filename = os.path.splitext(os.path.basename(filepath))[0]

    file_work = 0.0
    file_render = 0.0
    project_work = 0.0
    project_render = 0.0

    with open(marker_path, "r", encoding="utf-8") as f:
        lines = f.read().splitlines()

    # Find "Time Tracker"
    try:
        idx = lines.index("Time Tracker")
    except ValueError:
        return ("0:00", "0:00", "0:00", "0:00")

    for line in lines[idx+1:]:
        parts = [p.strip() for p in line.split(",")]
        if len(parts) != 4:
            continue

        date, name, minutes_str, render_str = parts
        try:
            minutes = float(minutes_str)
            render = float(render_str)
        except:
            continue

        # Project totals
        project_work += minutes
        project_render += render

        # File totals
        if name == filename:
            file_work += minutes
            file_render += render

    return (
        minutes_to_hm(file_work),
        minutes_to_hm(file_render),
        minutes_to_hm(project_work),
        minutes_to_hm(project_render),
    )


class WSP_OT_ShowTimes(bpy.types.Operator):
    bl_idname = "wsp.show_times"
    bl_label = "Show Times"
    bl_options = {'REGISTER'}

    def execute(self, context):
        wsp = context.scene.wspData
        wf, rf, wp, rp = compute_time_statistics(wsp)

        def draw(self, context):
            layout = self.layout
            layout.label(text="This File:")
            layout.label(text=f"Work Time: {wf}")
            layout.label(text=f"Render Time: {rf}")
            layout.separator()
            layout.label(text="Whole Project:")
            layout.label(text=f"Work Time: {wp}")
            layout.label(text=f"Render Time: {rp}")

        context.window_manager.popup_menu(draw, title="Time Tracker", icon='TIME')
        return {'FINISHED'}






class WSP_PT_TimeTracker(bpy.types.Panel):
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = "WSTools"
    bl_label = "Time Tracker"
    bl_parent_id = "WSP_PT_ProjectPanel"

    def draw(self, context):
        layout = self.layout
        layout.operator("wsp.show_times", icon='TIME')


################################################################################
#
#   SAVE LOAD
#

def detect_wsp_project(filepath):
    """Return (is_project, name, setup_type, root)"""
    if not filepath:
        return False, None, None, None

    folder = os.path.dirname(bpy.path.abspath(filepath))

    for _ in range(5):
        marker = os.path.join(folder, "wsp_project")
        if os.path.isfile(marker):
            name, setup_type = None, None
            try:
                with open(marker, "r", encoding="utf-8") as f:
                    for line in f:
                        if line.startswith("name="):
                            name = line.split("=", 1)[1].strip()
                        elif line.startswith("setup="):
                            setup_type = line.split("=", 1)[1].strip()
            except Exception:
                pass
            return True, name, setup_type, folder

        parent = os.path.dirname(folder)
        if parent == folder:
            break
        folder = parent

    return False, None, None, None

def update_project_asset_library():
    prefs = bpy.context.preferences
    asset_libs = prefs.filepaths.asset_libraries

    # Remove any previously injected "Current Project" library
    if "Current Project" in asset_libs:
        asset_libs.remove(asset_libs["Current Project"])

    wsp = bpy.context.scene.wspData
    if wsp.current_project_folder:
        assets_path = os.path.join(wsp.current_project_folder, "Assets")
        if os.path.isdir(assets_path):
            lib = asset_libs.new(name="Current Project")
            lib.path = assets_path
            lib.import_method = 'LINK'
            lib.use_relative_path = True

def read_project_data():
    wsp = bpy.context.scene.wspData

    is_proj, name, setup_type, root_folder = detect_wsp_project(bpy.data.filepath)
    if is_proj:
        wsp.current_project_name = name or ""
        wsp.current_project_type = setup_type or ""
        wsp.current_project_folder = root_folder or ""
    else:
        wsp.current_project_name = ""
        wsp.current_project_type = ""
        wsp.current_project_folder = ""


def get_addon_classes():
    this_module = sys.modules[__name__]
    classes = []
    for name, obj in inspect.getmembers(this_module):
        if inspect.isclass(obj) and issubclass(obj, (bpy.types.Operator, bpy.types.Panel, bpy.types.UIList)):
            classes.append(obj)
    # sort by line number in source file
    classes.sort(key=lambda cls: inspect.getsourcelines(cls)[1])
    return classes

@persistent
def on_load(dummy):
    UpdateVersions()
    read_project_data()
    update_project_asset_library()
    # Start new work session
    bpy.context.scene.wspData.session_start_time = time.time()


@persistent
def on_save(dummy):
    UpdateVersions()
    read_project_data()
    wsp = bpy.context.scene.wspData
    chunks = elapsed_time(wsp)
    update_wsp_project_log(wsp, chunks)
    wsp.session_start_time = time.time()
    wsp.render_time_minutes = 0.0

################################################################################
#
#   ADDON REGISTRATION
#

def register():
    """Register calsses to Blender"""
    #pylint: disable=assignment-from-no-return
    bpy.utils.register_class(VersionEntry)
    bpy.utils.register_class(WSPData)
    bpy.types.Scene.wspData = bpy.props.PointerProperty(type=WSPData)

    bpy.app.handlers.render_post.append(on_render_post)
    bpy.app.handlers.load_post.append(on_load)
    bpy.app.handlers.save_post.append(on_save)

    for cls in get_addon_classes():
        bpy.utils.register_class(cls)

    bpy.types.UI_MT_button_context_menu.append(wsp_button_context)

def unregister():
    """Unregister calsses from Blender"""

    bpy.types.UI_MT_button_context_menu.remove(wsp_button_context)

    for cls in reversed(list(get_addon_classes())):
        bpy.utils.unregister_class(cls)

    bpy.app.handlers.load_post.remove(on_load)
    bpy.app.handlers.save_post.remove(on_save)
    bpy.app.handlers.render_post.remove(on_render_post)

    del bpy.types.Scene.wspData
    bpy.utils.unregister_class(WSPData)
    bpy.utils.unregister_class(VersionEntry)


if __name__ == "__main__":
    register()
