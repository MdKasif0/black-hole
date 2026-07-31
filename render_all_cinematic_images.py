"""
===============================================================================
MASTER SCENE ASSEMBLY AND CINEMATIC IMAGE RENDER PIPELINE
===============================================================================
Executes complete scene setup (Black Hole Simulation + Deep Space Environment +
Cinematic Camera Rig + Render & Compositor Engine) and renders 4K cinematic images.
===============================================================================
"""

import sys
import os

# Add script directory to sys.path for Blender background script imports
script_dir = os.path.dirname(os.path.abspath(__file__))
if script_dir not in sys.path:
    sys.path.insert(0, script_dir)

def render_master_sequence():
    import bpy
    import math

    print("=================================================================")
    print("[1/5] ASSEMBLING KERR BLACK HOLE PROCEDURAL SIMULATION...")
    print("=================================================================")
    import build_kerr_black_hole
    build_kerr_black_hole.main()

    print("=================================================================")
    print("[2/5] ASSEMBLING DEEP SPACE ENVIRONMENT & STARFIELD...")
    print("=================================================================")
    try:
        import build_deep_space_environment
        build_deep_space_environment.build_deep_space_environment()
    except Exception as e:
        print(f"[NOTE] Deep Space script note: {e}")

    print("=================================================================")
    print("[3/5] ASSEMBLING IMAX CINEMATIC CAMERA RIG & SHOT TIMELINE...")
    print("=================================================================")
    import build_cinematic_camera_rig
    build_cinematic_camera_rig.build_apple_vfx_camera_rig()

    print("=================================================================")
    print("[4/5] APPLYING CYCLES RENDER ENGINE, COMPOSITOR & COLOR GRADING...")
    print("=================================================================")
    import configure_render_compositor
    configure_render_compositor.configure_hollywood_master_render()

    # -------------------------------------------------------------------------
    # RENDER DIRECTORY SETUP
    # -------------------------------------------------------------------------
    scene = bpy.context.scene
    output_dir = os.path.join(script_dir, "renders")
    os.makedirs(output_dir, exist_ok=True)

    # Key shots to render
    key_frames = [
        (1, "shot_1_threshold_hook_frame_0001"),
        (60, "shot_2_horizon_reveal_frame_0060"),
        (150, "shot_3_gravitational_orbit_frame_0150"),
        (240, "shot_4_photon_ring_abstraction_frame_0240"),
        (300, "shot_5_eternal_singularity_hero_frame_0300")
    ]

    print("=================================================================")
    print(f"[5/5] RENDERING 4K CINEMATIC MASTER IMAGES TO: {output_dir}")
    print("=================================================================")

    # Ensure camera exists
    if not scene.camera:
        for obj in bpy.data.objects:
            if obj.type == 'CAMERA':
                scene.camera = obj
                break

    # Save assembled master blend file
    master_blend_path = os.path.join(script_dir, "kerr_black_hole_master.blend")
    bpy.ops.wm.save_as_mainfile(filepath=master_blend_path)
    print(f"[SAVED] Master Blend file saved to: {master_blend_path}")

    # Render PNG sequence previews & OpenEXR master frames
    for frame_num, frame_name in key_frames:
        scene.frame_set(frame_num)
        
        # Render PNG 4K preview image
        scene.render.image_settings.file_format = 'PNG'
        scene.render.image_settings.color_depth = '16'
        png_path = os.path.join(output_dir, f"{frame_name}.png")
        scene.render.filepath = png_path
        print(f"[RENDERING] Frame {frame_num} ({frame_name}) -> {png_path}...")
        bpy.ops.render.render(write_still=True)
        print(f"[SUCCESS] Rendered: {png_path}")

        # Render EXR 16-bit master image
        scene.render.image_settings.file_format = 'OPEN_EXR'
        scene.render.image_settings.color_depth = '16'
        scene.render.image_settings.exr_codec = 'PIZ'
        exr_path = os.path.join(output_dir, f"{frame_name}.exr")
        scene.render.filepath = exr_path
        print(f"[RENDERING] Frame {frame_num} EXR Master -> {exr_path}...")
        bpy.ops.render.render(write_still=True)
        print(f"[SUCCESS] Rendered EXR: {exr_path}")

    print("=================================================================")
    print("[COMPLETE] ALL CINEMATIC 4K IMAGES SUCCESSFULLY RENDERED!")
    print("=================================================================")

if __name__ == "__main__":
    render_master_sequence()
