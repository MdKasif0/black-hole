import bpy
import os

def verify_scene():
    print("==================================================")
    print("VERIFYING KERR BLACK HOLE SIMULATION BLEND FILE")
    print("==================================================")
    
    # 1. Collection Structure Verification
    master_col = bpy.data.collections.get("Kerr_Black_Hole_Simulation")
    assert master_col is not None, "Master collection 'Kerr_Black_Hole_Simulation' missing!"
    print("[CHECK] Master collection found:", master_col.name)
    
    expected_cols = [
        "01_Event_Horizon",
        "02_Photon_Ring",
        "03_Accretion_Disk",
        "04_Plasma_Particles",
        "05_Gravitational_Lensing"
    ]
    for cname in expected_cols:
        col = bpy.data.collections.get(cname)
        assert col is not None, f"Sub-collection '{cname}' missing!"
        print(f"  [PASS] Collection: {cname} (Objects: {[o.name for o in col.objects]})")
        
    # 2. Materials Verification
    expected_mats = [
        "M_Event_Horizon_Absorber",
        "M_Photon_Ring_Emission",
        "M_Accretion_Disk_Plasma",
        "M_Plasma_Particle_Fire",
        "M_Gravitational_Lensing_Shader"
    ]
    for mname in expected_mats:
        mat = bpy.data.materials.get(mname)
        assert mat is not None, f"Material '{mname}' missing!"
        print(f"  [PASS] Material: {mname}")
        
    # 3. Geometry Nodes Groups Verification
    expected_gn = [
        "GN_Accretion_Disk_Generator",
        "GN_Plasma_Particles_Simulation"
    ]
    for gname in expected_gn:
        group = bpy.data.node_groups.get(gname)
        assert group is not None, f"Geometry Nodes group '{gname}' missing!"
        print(f"  [PASS] Geometry Nodes Group: {gname}")
        
    # 4. Render Preview Frame for Visual Verification
    scene = bpy.context.scene
    scene.render.engine = 'CYCLES'
    scene.cycles.samples = 128
    scene.render.resolution_x = 1920
    scene.render.resolution_y = 1080
    
    # Temporarily create camera for rendering test frame
    cam_data = bpy.data.cameras.new(name="Temp_Test_Camera")
    cam_obj = bpy.data.objects.new("Temp_Test_Camera", cam_data)
    scene.collection.objects.link(cam_obj)
    
    # Position camera for cinematic framing looking down at 25 degrees
    cam_obj.location = (0, -26, 8)
    cam_obj.rotation_euler = (1.28, 0, 0)
    scene.camera = cam_obj
    
    preview_img_path = "/Users/mdkasifuddin/Developer/Web/Black Hole/kerr_black_hole_preview.png"
    scene.render.filepath = preview_img_path
    
    print("[RENDER] Rendering Cycles test preview frame...")
    bpy.ops.render.render(write_still=True)
    print(f"[RENDER COMPLETE] Preview saved to: {preview_img_path}")
    
    # Clean up temporary test camera so scene remains purely simulation deliverable
    bpy.data.objects.remove(cam_obj, do_unlink=True)
    bpy.data.cameras.remove(cam_data, do_unlink=True)
    
    # Save blend file
    bpy.ops.wm.save_as_mainfile(filepath="/Users/mdkasifuddin/Developer/Web/Black Hole/kerr_black_hole_simulation.blend")
    print("[VERIFICATION COMPLETE] All requirements verified successfully.")

if __name__ == "__main__":
    verify_scene()
