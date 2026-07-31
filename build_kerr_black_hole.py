import bpy
import math

def setup_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    
    master_col = bpy.data.collections.new("Kerr_Black_Hole_Simulation")
    bpy.context.scene.collection.children.link(master_col)
    
    col_names = [
        "01_Event_Horizon",
        "02_Photon_Ring",
        "03_Accretion_Disk",
        "04_Plasma_Particles",
        "05_Gravitational_Lensing"
    ]
    
    sub_cols = {}
    for cname in col_names:
        c = bpy.data.collections.new(cname)
        master_col.children.link(c)
        sub_cols[cname] = c
        
    print("[INIT] Collections initialized.")
    return sub_cols

def create_event_horizon_material():
    mat = bpy.data.materials.new(name="M_Event_Horizon_Absorber")
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links
    nodes.clear()
    
    output = nodes.new(type="ShaderNodeOutputMaterial")
    bsdf = nodes.new(type="ShaderNodeBsdfPrincipled")
    
    # Pure black void specs
    bsdf.inputs["Base Color"].default_value = (0.0, 0.0, 0.0, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.0
    bsdf.inputs["Metallic"].default_value = 0.0
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.0
    if "Emission Color" in bsdf.inputs:
        bsdf.inputs["Emission Color"].default_value = (0.0, 0.0, 0.0, 1.0)
        
    links.new(bsdf.outputs["BSDF"], output.inputs["Surface"])
    return mat

def create_photon_ring_material():
    mat = bpy.data.materials.new(name="M_Photon_Ring_Emission")
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links
    nodes.clear()
    
    output = nodes.new(type="ShaderNodeOutputMaterial")
    
    tex_coord = nodes.new(type="ShaderNodeTexCoord")
    noise = nodes.new(type="ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 30.0
    noise.inputs["Detail"].default_value = 8.0
    
    ramp = nodes.new(type="ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.0
    ramp.color_ramp.elements[0].color = (0.02, 0.4, 1.0, 1.0) # Subtle cyan halo
    ramp.color_ramp.elements[1].position = 0.45
    ramp.color_ramp.elements[1].color = (3.0, 3.0, 3.0, 1.0) # Razor sharp pure white center
    
    emission = nodes.new(type="ShaderNodeEmission")
    emission.inputs["Strength"].default_value = 300.0
    
    links.new(tex_coord.outputs["Generated"], noise.inputs["Vector"])
    links.new(noise.outputs["Factor"], ramp.inputs["Factor"])
    links.new(ramp.outputs["Color"], emission.inputs["Color"])
    links.new(emission.outputs["Emission"], output.inputs["Surface"])
    
    return mat

def create_accretion_disk_material():
    mat = bpy.data.materials.new(name="M_Accretion_Disk_Plasma")
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links
    nodes.clear()
    
    output = nodes.new(type="ShaderNodeOutputMaterial")
    
    attr_temp = nodes.new(type="ShaderNodeAttribute")
    attr_temp.attribute_name = "temperature"
    
    tex_coord = nodes.new(type="ShaderNodeTexCoord")
    
    # Layered Noise Field 1 (Primary turbulence & curl-like plasma)
    noise1 = nodes.new(type="ShaderNodeTexNoise")
    noise1.inputs["Scale"].default_value = 8.0
    noise1.inputs["Detail"].default_value = 10.0
    noise1.inputs["Roughness"].default_value = 0.65
    noise1.inputs["Distortion"].default_value = 3.5
    
    # Noise offset math: temperature + (noise - 0.5) * 0.15
    noise_sub = nodes.new(type="ShaderNodeMath")
    noise_sub.operation = 'SUBTRACT'
    noise_sub.inputs[1].default_value = 0.5
    links.new(noise1.outputs["Factor"], noise_sub.inputs[0])
    
    noise_scale = nodes.new(type="ShaderNodeMath")
    noise_scale.operation = 'MULTIPLY'
    noise_scale.inputs[1].default_value = 0.15
    links.new(noise_sub.outputs["Value"], noise_scale.inputs[0])
    
    temp_mod = nodes.new(type="ShaderNodeMath")
    temp_mod.operation = 'ADD'
    links.new(attr_temp.outputs["Factor"], temp_mod.inputs[0])
    links.new(noise_scale.outputs["Value"], temp_mod.inputs[1])
    
    # Color Ramp for thermal plasma gradient (NASA & Interstellar style)
    color_ramp = nodes.new(type="ShaderNodeValToRGB")
    color_ramp.color_ramp.interpolation = 'EASE'
    
    # Outer region: Dark Crimson Red
    color_ramp.color_ramp.elements[0].position = 0.0
    color_ramp.color_ramp.elements[0].color = (0.4, 0.01, 0.002, 1.0)
    
    # Mid-outer: Fiery Orange Red
    elem_mid = color_ramp.color_ramp.elements.new(0.30)
    elem_mid.color = (1.8, 0.3, 0.02, 1.0)
    
    # Mid-inner: Golden Amber
    elem_amber = color_ramp.color_ramp.elements.new(0.65)
    elem_amber.color = (4.5, 2.0, 0.2, 1.0)
    
    # Inner region: White-Hot Plasma
    elem_inner = color_ramp.color_ramp.elements.new(0.88)
    elem_inner.color = (12.0, 10.0, 5.0, 1.0)
    
    elem_core = color_ramp.color_ramp.elements.new(0.98)
    elem_core.color = (25.0, 24.0, 22.0, 1.0)
    
    links.new(temp_mod.outputs["Value"], color_ramp.inputs["Factor"])
    
    emission = nodes.new(type="ShaderNodeEmission")
    
    # Dynamic emission strength calculation: (temperature^2 * 120.0 + 3.0) * (0.6 + noise * 0.8)
    temp_sq = nodes.new(type="ShaderNodeMath")
    temp_sq.operation = 'POWER'
    temp_sq.inputs[1].default_value = 2.0
    links.new(attr_temp.outputs["Factor"], temp_sq.inputs[0])
    
    em_temp = nodes.new(type="ShaderNodeMath")
    em_temp.operation = 'MULTIPLY'
    em_temp.inputs[1].default_value = 120.0
    links.new(temp_sq.outputs["Value"], em_temp.inputs[0])
    
    em_base = nodes.new(type="ShaderNodeMath")
    em_base.operation = 'ADD'
    em_base.inputs[1].default_value = 3.0
    links.new(em_temp.outputs["Value"], em_base.inputs[0])
    
    noise_mult = nodes.new(type="ShaderNodeMath")
    noise_mult.operation = 'MULTIPLY'
    links.new(em_base.outputs["Value"], noise_mult.inputs[0])
    links.new(noise1.outputs["Factor"], noise_mult.inputs[1])
    
    links.new(color_ramp.outputs["Color"], emission.inputs["Color"])
    links.new(noise_mult.outputs["Value"], emission.inputs["Strength"])
    
    links.new(emission.outputs["Emission"], output.inputs["Surface"])
    return mat

def create_plasma_particle_material():
    mat = bpy.data.materials.new(name="M_Plasma_Particle_Fire")
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links
    nodes.clear()
    
    output = nodes.new(type="ShaderNodeOutputMaterial")
    emission = nodes.new(type="ShaderNodeEmission")
    
    attr_temp = nodes.new(type="ShaderNodeAttribute")
    attr_temp.attribute_name = "temperature"
    
    ramp = nodes.new(type="ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.0
    ramp.color_ramp.elements[0].color = (1.5, 0.15, 0.02, 1.0)
    ramp.color_ramp.elements[1].position = 1.0
    ramp.color_ramp.elements[1].color = (10.0, 8.0, 5.0, 1.0)
    
    links.new(attr_temp.outputs["Factor"], ramp.inputs["Factor"])
    links.new(ramp.outputs["Color"], emission.inputs["Color"])
    emission.inputs["Strength"].default_value = 120.0
    links.new(emission.outputs["Emission"], output.inputs["Surface"])
    
    return mat

def create_lensing_material():
    mat = bpy.data.materials.new(name="M_Gravitational_Lensing_Shader")
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links
    nodes.clear()
    
    output = nodes.new(type="ShaderNodeOutputMaterial")
    refraction = nodes.new(type="ShaderNodeBsdfRefraction")
    
    refraction.inputs["IOR"].default_value = 1.38
    refraction.inputs["Roughness"].default_value = 0.0
    
    links.new(refraction.outputs["BSDF"], output.inputs["Surface"])
    return mat

def create_gn_accretion_disk():
    tree = bpy.data.node_groups.new("GN_Accretion_Disk_Generator", 'GeometryNodeTree')
    if hasattr(tree, 'interface'):
        tree.interface.new_socket(name="Geometry", in_out='INPUT', socket_type='NodeSocketGeometry')
        tree.interface.new_socket(name="Geometry", in_out='OUTPUT', socket_type='NodeSocketGeometry')
    else:
        tree.inputs.new('NodeSocketGeometry', 'Geometry')
        tree.outputs.new('NodeSocketGeometry', 'Geometry')
        
    nodes = tree.nodes
    links = tree.links
    nodes.clear()
    
    input_node = nodes.new('NodeGroupInput')
    output_node = nodes.new('NodeGroupOutput')
    
    pos_node = nodes.new('GeometryNodeInputPosition')
    sep_xyz = nodes.new('ShaderNodeSeparateXYZ')
    links.new(pos_node.outputs['Position'], sep_xyz.inputs['Vector'])
    
    # r = sqrt(x^2 + y^2)
    x2 = nodes.new('ShaderNodeMath')
    x2.operation = 'POWER'
    x2.inputs[1].default_value = 2.0
    links.new(sep_xyz.outputs['X'], x2.inputs[0])
    
    y2 = nodes.new('ShaderNodeMath')
    y2.operation = 'POWER'
    y2.inputs[1].default_value = 2.0
    links.new(sep_xyz.outputs['Y'], y2.inputs[0])
    
    r_sum = nodes.new('ShaderNodeMath')
    r_sum.operation = 'ADD'
    links.new(x2.outputs['Value'], r_sum.inputs[0])
    links.new(y2.outputs['Value'], r_sum.inputs[1])
    
    r_node = nodes.new('ShaderNodeMath')
    r_node.operation = 'SQRT'
    links.new(r_sum.outputs['Value'], r_node.inputs[0])
    
    # Filter geometry between ISCO (r=2.4) and outer boundary (r=14.0)
    cmp_in = nodes.new('FunctionNodeCompare')
    cmp_in.data_type = 'FLOAT'
    cmp_in.operation = 'LESS_THAN'
    cmp_in.inputs['B'].default_value = 2.4
    links.new(r_node.outputs['Value'], cmp_in.inputs['A'])
    
    cmp_out = nodes.new('FunctionNodeCompare')
    cmp_out.data_type = 'FLOAT'
    cmp_out.operation = 'GREATER_THAN'
    cmp_out.inputs['B'].default_value = 14.0
    links.new(r_node.outputs['Value'], cmp_out.inputs['A'])
    
    or_node = nodes.new('FunctionNodeBooleanMath')
    or_node.operation = 'OR'
    links.new(cmp_in.outputs['Result'], or_node.inputs[0])
    links.new(cmp_out.outputs['Result'], or_node.inputs[1])
    
    delete_geo = nodes.new('GeometryNodeDeleteGeometry')
    links.new(input_node.outputs['Geometry'], delete_geo.inputs['Geometry'])
    links.new(or_node.outputs['Boolean'], delete_geo.inputs['Selection'])
    
    # Scene Time for procedural rotation & turbulence
    scene_time = nodes.new('GeometryNodeInputSceneTime')
    
    # Calculate angle theta_0 = atan2(y, x)
    atan_node = nodes.new('ShaderNodeMath')
    atan_node.operation = 'ARCTAN2'
    links.new(sep_xyz.outputs['Y'], atan_node.inputs[0])
    links.new(sep_xyz.outputs['X'], atan_node.inputs[1])
    
    # Angular velocity omega = 4.0 / r^1.5 (Keplerian differential rotation)
    r_pow = nodes.new('ShaderNodeMath')
    r_pow.operation = 'POWER'
    r_pow.inputs[1].default_value = 1.5
    links.new(r_node.outputs['Value'], r_pow.inputs[0])
    
    omega = nodes.new('ShaderNodeMath')
    omega.operation = 'DIVIDE'
    omega.inputs[0].default_value = 4.0
    links.new(r_pow.outputs['Value'], omega.inputs[1])
    
    # Delta theta = omega * SceneTime.Seconds * 0.5
    rot_dt = nodes.new('ShaderNodeMath')
    rot_dt.operation = 'MULTIPLY'
    links.new(omega.outputs['Value'], rot_dt.inputs[0])
    links.new(scene_time.outputs['Seconds'], rot_dt.inputs[1])
    
    theta_new = nodes.new('ShaderNodeMath')
    theta_new.operation = 'ADD'
    links.new(atan_node.outputs['Value'], theta_new.inputs[0])
    links.new(rot_dt.outputs['Value'], theta_new.inputs[1])
    
    # New X = r * cos(theta_new)
    cos_node = nodes.new('ShaderNodeMath')
    cos_node.operation = 'COSINE'
    links.new(theta_new.outputs['Value'], cos_node.inputs[0])
    
    new_x = nodes.new('ShaderNodeMath')
    new_x.operation = 'MULTIPLY'
    links.new(r_node.outputs['Value'], new_x.inputs[0])
    links.new(cos_node.outputs['Value'], new_x.inputs[1])
    
    # New Y = r * sin(theta_new)
    sin_node = nodes.new('ShaderNodeMath')
    sin_node.operation = 'SINE'
    links.new(theta_new.outputs['Value'], sin_node.inputs[0])
    
    new_y = nodes.new('ShaderNodeMath')
    new_y.operation = 'MULTIPLY'
    links.new(r_node.outputs['Value'], new_y.inputs[0])
    links.new(sin_node.outputs['Value'], new_y.inputs[1])
    
    # Z turbulence displacement: thick disk profile
    noise = nodes.new('ShaderNodeTexNoise')
    noise.inputs['Scale'].default_value = 1.2
    noise.inputs['Detail'].default_value = 4.0
    
    z_disp = nodes.new('ShaderNodeMath')
    z_disp.operation = 'MULTIPLY'
    z_disp.inputs[1].default_value = 0.45
    links.new(noise.outputs['Factor'], z_disp.inputs[0])
    
    combine_xyz = nodes.new('ShaderNodeCombineXYZ')
    links.new(new_x.outputs['Value'], combine_xyz.inputs['X'])
    links.new(new_y.outputs['Value'], combine_xyz.inputs['Y'])
    links.new(z_disp.outputs['Value'], combine_xyz.inputs['Z'])
    
    set_pos = nodes.new('GeometryNodeSetPosition')
    links.new(delete_geo.outputs['Geometry'], set_pos.inputs['Geometry'])
    links.new(combine_xyz.outputs['Vector'], set_pos.inputs['Position'])
    
    # Attributes: radius_norm & temperature
    store_rad = nodes.new('GeometryNodeStoreNamedAttribute')
    store_rad.inputs['Name'].default_value = "radius_norm"
    store_rad.data_type = 'FLOAT'
    store_rad.domain = 'POINT'
    
    map_rad = nodes.new('ShaderNodeMapRange')
    map_rad.inputs['From Min'].default_value = 2.4
    map_rad.inputs['From Max'].default_value = 14.0
    map_rad.inputs['To Min'].default_value = 0.0
    map_rad.inputs['To Max'].default_value = 1.0
    links.new(r_node.outputs['Value'], map_rad.inputs['Value'])
    links.new(map_rad.outputs['Result'], store_rad.inputs['Value'])
    links.new(set_pos.outputs['Geometry'], store_rad.inputs['Geometry'])
    
    store_temp = nodes.new('GeometryNodeStoreNamedAttribute')
    store_temp.inputs['Name'].default_value = "temperature"
    store_temp.data_type = 'FLOAT'
    store_temp.domain = 'POINT'
    
    temp_inv = nodes.new('ShaderNodeMath')
    temp_inv.operation = 'SUBTRACT'
    temp_inv.inputs[0].default_value = 1.0
    links.new(map_rad.outputs['Result'], temp_inv.inputs[1])
    
    links.new(store_rad.outputs['Geometry'], store_temp.inputs['Geometry'])
    links.new(temp_inv.outputs['Value'], store_temp.inputs['Value'])
    
    links.new(store_temp.outputs['Geometry'], output_node.inputs['Geometry'])
    return tree

def create_gn_plasma_particles():
    tree = bpy.data.node_groups.new("GN_Plasma_Particles_Simulation", 'GeometryNodeTree')
    if hasattr(tree, 'interface'):
        tree.interface.new_socket(name="Geometry", in_out='INPUT', socket_type='NodeSocketGeometry')
        tree.interface.new_socket(name="Geometry", in_out='OUTPUT', socket_type='NodeSocketGeometry')
    else:
        tree.inputs.new('NodeSocketGeometry', 'Geometry')
        tree.outputs.new('NodeSocketGeometry', 'Geometry')
        
    nodes = tree.nodes
    links = tree.links
    nodes.clear()
    
    input_node = nodes.new('NodeGroupInput')
    output_node = nodes.new('NodeGroupOutput')
    
    dist_pts = nodes.new('GeometryNodeDistributePointsOnFaces')
    dist_pts.inputs['Density'].default_value = 500.0
    links.new(input_node.outputs['Geometry'], dist_pts.inputs['Mesh'])
    
    ico = nodes.new('GeometryNodeMeshIcoSphere')
    ico.inputs['Radius'].default_value = 0.015
    ico.inputs['Subdivisions'].default_value = 1
    
    inst = nodes.new('GeometryNodeInstanceOnPoints')
    links.new(dist_pts.outputs['Points'], inst.inputs['Points'])
    links.new(ico.outputs['Mesh'], inst.inputs['Instance'])
    
    links.new(inst.outputs['Instances'], output_node.inputs['Geometry'])
    return tree

def build_scene_objects(sub_cols, mat_eh, mat_pr, mat_ad, mat_part, mat_lens):
    # 1. Event Horizon
    bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=32, radius=2.0, location=(0,0,0))
    obj_eh = bpy.context.active_object
    obj_eh.name = "Event_Horizon_Sphere"
    obj_eh.data.materials.append(mat_eh)
    sub_cols["01_Event_Horizon"].objects.link(obj_eh)
    bpy.context.scene.collection.objects.unlink(obj_eh)
    for p in obj_eh.data.polygons:
        p.use_smooth = True
        
    # 2. Photon Ring Mesh
    bpy.ops.mesh.primitive_cylinder_add(radius=2.03, depth=0.015, vertices=128, location=(0,0,0))
    obj_pr = bpy.context.active_object
    obj_pr.name = "Photon_Ring_Mesh"
    obj_pr.data.materials.append(mat_pr)
    sub_cols["02_Photon_Ring"].objects.link(obj_pr)
    bpy.context.scene.collection.objects.unlink(obj_pr)
    
    # 3. Accretion Disk Mesh
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=250, y_subdivisions=250, size=28.0, location=(0,0,0))
    obj_ad = bpy.context.active_object
    obj_ad.name = "Accretion_Disk_Mesh"
    obj_ad.data.materials.append(mat_ad)
    sub_cols["03_Accretion_Disk"].objects.link(obj_ad)
    bpy.context.scene.collection.objects.unlink(obj_ad)
    
    gn_mod = obj_ad.modifiers.new(name="GN_Accretion_Disk_Generator", type='NODES')
    gn_tree = create_gn_accretion_disk()
    gn_mod.node_group = gn_tree
    
    # 4. Plasma Particle Emitter
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=150, y_subdivisions=150, size=28.0, location=(0,0,0))
    obj_part = bpy.context.active_object
    obj_part.name = "Plasma_Particle_Emitter"
    obj_part.data.materials.append(mat_part)
    sub_cols["04_Plasma_Particles"].objects.link(obj_part)
    bpy.context.scene.collection.objects.unlink(obj_part)
    
    gn_part_mod = obj_part.modifiers.new(name="GN_Plasma_Particles_Simulation", type='NODES')
    gn_part_tree = create_gn_plasma_particles()
    gn_part_mod.node_group = gn_part_tree
    
    # 5. Gravitational Lensing Sphere
    bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=32, radius=4.5, location=(0,0,0))
    obj_lens = bpy.context.active_object
    obj_lens.name = "Gravitational_Lensing_Sphere"
    obj_lens.data.materials.append(mat_lens)
    sub_cols["05_Gravitational_Lensing"].objects.link(obj_lens)
    bpy.context.scene.collection.objects.unlink(obj_lens)
    for p in obj_lens.data.polygons:
        p.use_smooth = True
        
    print("[SUCCESS] All simulation objects built and structured.")

def main():
    print("Beginning Kerr Black Hole procedural generation...")
    sub_cols = setup_scene()
    
    mat_eh = create_event_horizon_material()
    mat_pr = create_photon_ring_material()
    mat_ad = create_accretion_disk_material()
    mat_part = create_plasma_particle_material()
    mat_lens = create_lensing_material()
    
    build_scene_objects(sub_cols, mat_eh, mat_pr, mat_ad, mat_part, mat_lens)
    
    output_path = "/Users/mdkasifuddin/Developer/Web/Black Hole/kerr_black_hole_simulation.blend"
    bpy.ops.wm.save_as_mainfile(filepath=output_path)
    print(f"[COMPLETE] Simulation successfully saved to: {output_path}")

if __name__ == "__main__":
    main()
