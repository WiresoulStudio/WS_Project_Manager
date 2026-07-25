"""
Handling of project creation and its folder structure
"""

import os
import bpy                                                         #type: ignore
from bpy.app.handlers import persistent                            #type: ignore

class WSPData(bpy.types.PropertyGroup):
    """Collection of common properties for scene"""

    wsp_project_path: bpy.props.StringProperty(
        name="    ",
        description="Save project to this folder",
        subtype="DIR_PATH"
    )                                                              #type: ignore

    wsp_project_name: bpy.props.StringProperty(
        name="    ",
        description="",
        subtype="FILE_NAME"
    )                                                              #type: ignore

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
    )                                                              #type: ignore    

    current_project_name: bpy.props.StringProperty(
        name="Current Project Name",
        default=""
    )                                                              #type: ignore

    current_project_setup: bpy.props.StringProperty(
        name="Current Project Type",
        default=""
    )                                                              #type: ignore

    current_project_root: bpy.props.StringProperty(
        name="Current Project Folder",
        default="",
        subtype="DIR_PATH"
    )                                                              #type: ignore


def create_folders (wsp_data) -> None:
    """Creates the project folder structure"""
    base_path = os.path.join(wsp_data.wsp_project_path, wsp_data.wsp_project_name)
    base_path = bpy.path.abspath(base_path)

    if wsp_data.wsp_setup_type == "EMPTY":
        os.makedirs(base_path)
    
    elif wsp_data.wsp_setup_type == "MINIMAL":
        os.makedirs(os.path.join(base_path, "_Input"))
        os.makedirs(os.path.join(base_path, "_Ref"))
        os.makedirs(os.path.join(base_path, "Assets"))
        os.makedirs(os.path.join(base_path, "Out"))
        os.makedirs(os.path.join(base_path, "Wrap"))

    elif wsp_data.wsp_setup_type == "VFX":
        os.makedirs(os.path.join(base_path, "_Input"))
        os.makedirs(os.path.join(base_path, "_HDRs"))
        os.makedirs(os.path.join(base_path, "Assets"))
        os.makedirs(os.path.join(base_path, "BGD_SQC"))
        os.makedirs(os.path.join(base_path, "Out_SQC"))
        os.makedirs(os.path.join(base_path, "Wrap"))

    elif wsp_data.wsp_setup_type == "PRODUCTION":
        os.makedirs(os.path.join(base_path, "_Input"))
        os.makedirs(os.path.join(base_path, "_Ref"))
        os.makedirs(os.path.join(base_path, "Assets", "Audio", "Music"))
        os.makedirs(os.path.join(base_path, "Assets", "Audio", "Sound"))
        os.makedirs(os.path.join(base_path, "Assets", "Textures", "HDRi"))
        os.makedirs(os.path.join(base_path, "Assets", "Textures", "PBR"))
        os.makedirs(os.path.join(base_path, "Assets", "Textures", "Custom"))
        os.makedirs(os.path.join(base_path, "Scenes"))
        os.makedirs(os.path.join(base_path, "Incub"))
        os.makedirs(os.path.join(base_path, "RnD"))
        os.makedirs(os.path.join(base_path, "Render", "SQC"))
        os.makedirs(os.path.join(base_path, "Render", "Stills"))
        os.makedirs(os.path.join(base_path, "Render", "Video"))
        os.makedirs(os.path.join(base_path, "Wrap"))

def write_project_marker(wsp_data):
    project_name = wsp_data.wsp_project_name
    project_root = os.path.join(bpy.path.abspath(wsp_data.wsp_project_path), project_name)
    marker_path = os.path.join(project_root, f"{project_name}.wsp")
    setup_type = wsp_data.wsp_setup_type
    with open(marker_path, "w", encoding="utf-8") as f:
        f.write(f"name={project_name}\n")
        f.write(f"setup={setup_type}\n")

class WspCreateNewProject(bpy.types.Operator):
    """Setup project folders"""
    bl_idname = "wsp.create_project"
    bl_label = "Create New Project"
    bl_options = {'REGISTER'}

    def invoke(self, context, event):
        # This opens a centered dialog with draw() content
        return context.window_manager.invoke_props_dialog(self)

    def draw(self, context):
        c_wsp_data = context.scene.wspData
        layout: bpy.types.UILayout = self.layout                   #type: ignore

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

        create_folders(wsp_data)

        write_project_marker(wsp_data)

        project_root = os.path.join(
            bpy.path.abspath(wsp_data.wsp_project_path),
            wsp_data.wsp_project_name
        )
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
        layout: bpy.types.UILayout = self.layout                   #type: ignore

        layout.operator(operator=WspCreateNewProject.bl_idname)

################################################################################
#
#   SAVE LOAD
#

def update_project_asset_library():
    prefs = bpy.context.preferences
    asset_libs = prefs.filepaths.asset_libraries

    # Remove any previously injected "Current Project" library
    if "Current Project" in asset_libs:
        asset_libs.remove(asset_libs["Current Project"])

    wsp = bpy.context.scene.wspData
    if wsp.current_project_root:
        assets_path = os.path.join(wsp.current_project_root, "Assets")
        if os.path.isdir(assets_path):
            lib = asset_libs.new(name="Current Project")
            lib.path = assets_path
            lib.import_method = 'LINK'
            lib.use_relative_path = True

def read_project_data():
    
    filepath = bpy.data.filepath
    if not filepath:
        return

    folder = os.path.dirname(bpy.path.abspath(filepath))
    marker = ""
    for _ in range(5):
        if not folder:
            return
        markers = [f for f in os.listdir(folder) if f.lower().endswith(".wsp")]
        if markers:
            marker = os.path.join(folder, markers[0])
            break
        else:
            folder = os.path.dirname(folder)

    if not marker:
        return
    
    project_name = ""
    setup_type = ""

    try:
        with open(marker, "r", encoding="utf-8") as f:
            for line in f:
                if line.startswith("name="):
                    project_name = line.split("=", 1)[1].strip()
                elif line.startswith("setup="):
                    setup_type = line.split("=", 1)[1].strip()
    except Exception as e:
        print(f"Failed to read marker file: {e}")
        return False

    # Update scene properties
    wsp = bpy.context.scene.wspData
    wsp.current_project_name = project_name
    wsp.current_project_setup = setup_type
    wsp.current_project_root = folder


@persistent
def set_data_on_load(dummy):
    read_project_data()
    update_project_asset_library()


@persistent
def update_data_on_save(dummy):
    read_project_data()

def register_project_data():
    """Register calsses to Blender"""
    bpy.utils.register_class(WSPData)
    bpy.types.Scene.wspData = bpy.props.PointerProperty(type=WSPData)#type: ignore

    bpy.app.handlers.load_post.append(set_data_on_load)
    bpy.app.handlers.save_post.append(update_data_on_save)

    bpy.utils.register_class(WspCreateNewProject)
    bpy.utils.register_class(WSP_PT_SetterPanel)

def unregister_project_data():
    """Unregister calsses from Blender"""

    bpy.utils.unregister_class(WSP_PT_SetterPanel)
    bpy.utils.unregister_class(WspCreateNewProject)

    bpy.app.handlers.save_post.remove(update_data_on_save)
    bpy.app.handlers.load_post.remove(set_data_on_load)

    del bpy.types.Scene.wspData                                    #type: ignore
    bpy.utils.unregister_class(WSPData)
