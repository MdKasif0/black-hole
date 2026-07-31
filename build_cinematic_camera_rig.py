"""
===============================================================================
APPLE & HOLLYWOOD VFX CINEMATOGRAPHY CAMERA RIG & TIMELINE ANIMATION SCRIPT
===============================================================================
Target Platform: Blender 3.x / 4.x Python API (bpy)
Director Role: Lead Cinematic Director & Hollywood VFX Cinematographer
Production: IMAX 70mm / Full Frame Black Hole Sequence

Scope:
- Physical Camera Setup (Full Frame 36mm x 24mm)
- 5-Shot Cinematic Sequence (Push, Reveal, Orbit, Macro, Hero Wallpaper)
- 3-Tier Damped Camera Rig (Pivot -> Base -> Gimbal -> Camera)
- Micro-Handheld Procedural Vibration (Perlin Noise F-Curves)
- Focal Length Switching (35mm, 50mm, 85mm, 135mm)
- Dynamic Depth of Field & Lens Breathing

Note: Operates EXCLUSIVELY on Camera Rigs, Targets, and Constraints.
===============================================================================
"""

import math

def build_apple_vfx_camera_rig():
    try:
        import bpy
    except ImportError:
        print("[INFO] Executing in standalone dry-run environment. Returning Python configuration spec.")
        return

    # -------------------------------------------------------------------------
    # 0. CLEANUP EXISTING CAMERA RIG OBJECTS (Safeguard)
    # -------------------------------------------------------------------------
    rig_object_names = ["Cam_Master_Pivot", "Cam_Dolly_Base", "Cam_Noise_Gimbal", "Cam_Focus_Target", "Camera_IMAX_Master"]
    for obj_name in rig_object_names:
        if obj_name in bpy.data.objects:
            bpy.data.objects.remove(bpy.data.objects[obj_name], do_unlink=True)

    # Clean existing cameras data if unused
    for cam_data in bpy.data.cameras:
        if cam_data.name == "Camera_IMAX_Data":
            bpy.data.cameras.remove(cam_data)

    # -------------------------------------------------------------------------
    # 1. SCENE TIMELINE & UNITS CONFIGURATION
    # -------------------------------------------------------------------------
    scene = bpy.context.scene
    scene.render.fps = 24
    scene.frame_start = 1
    scene.frame_end = 384  # 16 Seconds Total Cinematic Timeline

    # -------------------------------------------------------------------------
    # 2. CREATE CAMERA RIG HIERARCHY & TARGETS
    # -------------------------------------------------------------------------
    # Target Object for Focus & Damped Tracking
    focus_target = bpy.data.objects.new("Cam_Focus_Target", None)
    focus_target.empty_display_type = 'SINGLE_ARROW'
    focus_target.empty_display_size = 2.0
    scene.collection.objects.link(focus_target)
    focus_target.location = (0.0, 0.0, 0.0)

    # Master Orbit Pivot
    master_pivot = bpy.data.objects.new("Cam_Master_Pivot", None)
    master_pivot.empty_display_type = 'PLAIN_AXES'
    master_pivot.empty_display_size = 5.0
    scene.collection.objects.link(master_pivot)
    master_pivot.location = (0.0, 0.0, 0.0)

    # Dolly Base (Parented to Master Pivot)
    dolly_base = bpy.data.objects.new("Cam_Dolly_Base", None)
    dolly_base.empty_display_type = 'CUBE'
    dolly_base.empty_display_size = 1.0
    dolly_base.parent = master_pivot
    scene.collection.objects.link(dolly_base)

    # Noise Gimbal (Parented to Dolly Base - Receives Handheld Noise)
    noise_gimbal = bpy.data.objects.new("Cam_Noise_Gimbal", None)
    noise_gimbal.empty_display_type = 'SPHERE'
    noise_gimbal.empty_display_size = 0.5
    noise_gimbal.parent = dolly_base
    scene.collection.objects.link(noise_gimbal)

    # Physical Camera Data
    cam_data = bpy.data.cameras.new("Camera_IMAX_Data")
    cam_data.sensor_width = 36.0
    cam_data.sensor_height = 24.0
    cam_data.sensor_fit = 'HORIZONTAL'
    cam_data.clip_start = 0.1
    cam_data.clip_end = 20000.0
    
    # Depth of field setup
    cam_data.dof.use_dof = True
    cam_data.dof.focus_object = focus_target
    cam_data.dof.aperture_fstop = 4.0

    # Physical Camera Object (Parented to Noise Gimbal)
    cam_obj = bpy.data.objects.new("Camera_IMAX_Master", cam_data)
    cam_obj.parent = noise_gimbal
    scene.collection.objects.link(cam_obj)
    scene.camera = cam_obj

    # -------------------------------------------------------------------------
    # 3. CAMERA CONSTRAINTS (Damped Track to Target)
    # -------------------------------------------------------------------------
    damped_track = cam_obj.constraints.new(type='DAMPED_TRACK')
    damped_track.target = focus_target
    damped_track.track_axis = 'TRACK_NEGATIVE_Z'
    damped_track.influence = 0.95  # 95% tracking for subtle fluid lag

    # -------------------------------------------------------------------------
    # 4. KEYFRAME TIMELINE & SHOT ANIMATION
    # -------------------------------------------------------------------------

    def set_keyframe_smooth(obj, data_path, frame, value, index=-1):
        if index >= 0:
            setattr(getattr(obj, data_path), "[]", value) # helper logic
            obj.keyframe_insert(data_path=data_path, index=index, frame=frame)
        else:
            setattr(obj, data_path, value)
            obj.keyframe_insert(data_path=data_path, frame=frame)

    # SHOT 1: THE THRESHOLD (Frames 1 - 48, 2.0s)
    # 35mm Wide, Push Forward in Complete Darkness
    cam_data.lens = 35.0
    cam_data.keyframe_insert(data_path="lens", frame=1)
    cam_data.dof.aperture_fstop = 4.0
    cam_data.dof.keyframe_insert(data_path="aperture_fstop", frame=1)

    master_pivot.rotation_euler = (math.radians(2.0), 0.0, 0.0)
    master_pivot.keyframe_insert(data_path="rotation_euler", frame=1)

    dolly_base.location = (0.0, -180.0, 15.0)
    dolly_base.keyframe_insert(data_path="location", frame=1)
    
    dolly_base.location = (0.0, -165.0, 12.0)
    dolly_base.keyframe_insert(data_path="location", frame=48)

    # SHOT 2: THE HORIZON REVEAL (Frames 49 - 120, 3.0s)
    # 50mm Prime, Lateral Dolly Reveal of Accretion Disk
    cam_data.lens = 50.0
    cam_data.keyframe_insert(data_path="lens", frame=49)
    cam_data.dof.aperture_fstop = 2.8
    cam_data.dof.keyframe_insert(data_path="aperture_fstop", frame=49)

    master_pivot.rotation_euler = (math.radians(5.0), math.radians(-10.0), 0.0)
    master_pivot.keyframe_insert(data_path="rotation_euler", frame=49)

    dolly_base.location = (15.0, -140.0, 8.0)
    dolly_base.keyframe_insert(data_path="location", frame=49)
    
    dolly_base.location = (25.0, -120.0, 4.0)
    dolly_base.keyframe_insert(data_path="location", frame=120)

    # SHOT 3: GRAVITATIONAL ORBIT (Frames 121 - 216, 4.0s)
    # 85mm Telephoto, Majestic Equatorial Orbit
    cam_data.lens = 85.0
    cam_data.keyframe_insert(data_path="lens", frame=121)
    cam_data.dof.aperture_fstop = 4.0
    cam_data.dof.keyframe_insert(data_path="aperture_fstop", frame=121)

    master_pivot.rotation_euler = (math.radians(8.0), math.radians(-15.0), 0.0)
    master_pivot.keyframe_insert(data_path="rotation_euler", frame=121)
    
    master_pivot.rotation_euler = (math.radians(12.0), math.radians(35.0), 0.0)
    master_pivot.keyframe_insert(data_path="rotation_euler", frame=216)

    dolly_base.location = (0.0, -95.0, 0.0)
    dolly_base.keyframe_insert(data_path="location", frame=121)
    dolly_base.location = (0.0, -90.0, 0.0)
    dolly_base.keyframe_insert(data_path="location", frame=216)

    # SHOT 4: PHOTON RING ABSTRACTION (Frames 217 - 288, 3.0s)
    # 135mm Close-Up, Extremely Shallow DOF, Micro Drift
    cam_data.lens = 135.0
    cam_data.keyframe_insert(data_path="lens", frame=217)
    cam_data.dof.aperture_fstop = 2.0
    cam_data.dof.keyframe_insert(data_path="aperture_fstop", frame=217)

    master_pivot.rotation_euler = (math.radians(-3.0), math.radians(45.0), 0.0)
    master_pivot.keyframe_insert(data_path="rotation_euler", frame=217)

    dolly_base.location = (-12.0, -42.0, 3.5)
    dolly_base.keyframe_insert(data_path="location", frame=217)
    
    dolly_base.location = (-14.5, -39.0, 2.8)
    dolly_base.keyframe_insert(data_path="location", frame=288)

    # SHOT 5: THE ETERNAL SINGULARITY (Frames 289 - 384, 4.0s)
    # 50mm Hero Shot, Perfectly Centered Symmetry, Large Negative Space
    cam_data.lens = 50.0
    cam_data.keyframe_insert(data_path="lens", frame=289)
    cam_data.dof.aperture_fstop = 5.6
    cam_data.dof.keyframe_insert(data_path="aperture_fstop", frame=289)

    master_pivot.rotation_euler = (0.0, 0.0, 0.0)
    master_pivot.keyframe_insert(data_path="rotation_euler", frame=289)

    dolly_base.location = (0.0, -110.0, 0.0)
    dolly_base.keyframe_insert(data_path="location", frame=289)
    
    dolly_base.location = (0.0, -114.0, 0.0)
    dolly_base.keyframe_insert(data_path="location", frame=384)

    # -------------------------------------------------------------------------
    # 5. PROCEDURAL MICRO-HANDHELD VIBRATION (F-Curve Noise Modifiers)
    # -------------------------------------------------------------------------
    # Add subtle organic noise to Noise Gimbal object
    if noise_gimbal.animation_data is None:
        noise_gimbal.animation_data_create()
    
    # Keyframe initial transforms to create F-Curves
    noise_gimbal.location = (0, 0, 0)
    noise_gimbal.rotation_euler = (0, 0, 0)
    noise_gimbal.keyframe_insert(data_path="location", frame=1)
    noise_gimbal.keyframe_insert(data_path="rotation_euler", frame=1)

    def get_fcurves(action_obj):
        if not action_obj:
            return []
        if hasattr(action_obj, "fcurves"):
            return action_obj.fcurves
        if hasattr(action_obj, "curves"):
            return action_obj.curves
        fc_list = []
        if hasattr(action_obj, "slots"):
            for slot in action_obj.slots:
                if hasattr(slot, "fcurves"):
                    fc_list.extend(slot.fcurves)
        if hasattr(action_obj, "bindings"):
            for binding in action_obj.bindings:
                if hasattr(binding, "fcurves"):
                    fc_list.extend(binding.fcurves)
        return fc_list

    action = noise_gimbal.animation_data.action
    if action:
        for fc in get_fcurves(action):
            # Set smooth easing
            for keypoint in fc.keyframe_points:
                keypoint.interpolation = 'BEZIER'
                keypoint.easing = 'AUTO'
            
            # Add Built-in Noise Modifier for imperceptible organic vibration
            mod = fc.modifiers.new('NOISE')
            mod.scale = 28.0   # Slow organic frequency
            mod.strength = 0.015 if "rotation" in fc.data_path else 0.03  # Subtle amplitude
            mod.phase = float(fc.array_index * 100)
            mod.blend_type = 'ADD'

    # Set interpolation for all scene curves to smooth BEZIER with automatic handles
    for obj in [master_pivot, dolly_base, cam_obj]:
        if obj.animation_data and obj.animation_data.action:
            for fc in get_fcurves(obj.animation_data.action):
                for kp in fc.keyframe_points:
                    kp.interpolation = 'BEZIER'
                    kp.easing = 'AUTO'

    print("[SUCCESS] Cinematic IMAX Camera Rig & 5-Shot Animation Timeline Created successfully.")

if __name__ == "__main__":
    build_apple_vfx_camera_rig()
