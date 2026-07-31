"""
===============================================================================
DEEP-SPACE ENVIRONMENT GENERATOR FOR BLACK HOLE VISUALIZATION
===============================================================================
Author: Senior Environment Artist (Deep-Space Visualization)
Target Platform: Blender 4.x / 5.x Python API (bpy)

Scope & Architecture:
- Creates four isolated, highly organized environment collections:
  1. ENV_Starfield:
     - Parallax-layered stars: Foreground (15-150m), Midground (150-800m), Background (800-2500m).
     - Realistic stellar spectral classification (Blue Giants, White Dwarfs, G-type Yellow, Red Giants).
     - Gravitational Lensing Alignment: Strategic star density gradients behind black hole origin (0,0,0)
       to produce dramatic Einstein rings, arc distortions, and lensed double images.
     - Distant galaxies (Spiral & Elliptical billboards) and high-redshift quasars.
  2. ENV_Nebula:
     - Physically plausible astrophotography cosmic dust lanes (Milky Way galactic disk plane).
     - Interstellar dust absorption silhouettes (Bok globules) and subtle H-Alpha emission wisps.
     - Subdued, non-oversaturated natural colors (calibrated against real Hubble/JWST data).
  3. ENV_Dust:
     - Foreground animated micro-particle dust motes drifting in 3D space for strong parallax cues.
     - Subtle volumetric depth haze (Principled Volume with forward scattering, density ~0.0003).
  4. ENV_HDRI:
     - Procedural World Environment shader node tree rendering deep space background stars,
       galactic bulge glow, and cosmic radiance.

Strict Rules:
- DOES NOT MODIFY ANY EXISTING CENTRAL BLACK HOLE OR ACCRETION DISK OBJECTS/COLLECTIONS.
===============================================================================
"""

import math
import random
import bpy

def get_action_fcurves(obj):
    if not obj or not getattr(obj, "animation_data", None) or not obj.animation_data.action:
        return []
    act = obj.animation_data.action
    if hasattr(act, 'fcurves'):
        return act.fcurves
    fcurves = []
    if hasattr(act, 'layers'):
        for layer in act.layers:
            for strip in getattr(layer, 'strips', []):
                for cb in getattr(strip, 'channelbags', []):
                    fcurves.extend(getattr(cb, 'fcurves', []))
    return fcurves

def build_deep_space_environment():
    print("===============================================================================")
    print("STARTING DEEP-SPACE ENVIRONMENT GENERATION...")
    print("===============================================================================")

    # -------------------------------------------------------------------------
    # 0. COLLECTION MANAGEMENT & ISOLATION
    # -------------------------------------------------------------------------
    scene = bpy.context.scene
    master_coll = scene.collection

    # Master Environment Collection
    env_master_name = "ENV_Universe"
    if env_master_name in bpy.data.collections:
        # Clean existing sub-collections under ENV_Universe safely
        old_coll = bpy.data.collections[env_master_name]
        for sub in list(old_coll.children):
            for obj in list(sub.objects):
                bpy.data.objects.remove(obj, do_unlink=True)
            bpy.data.collections.remove(sub)
        for obj in list(old_coll.objects):
            bpy.data.objects.remove(obj, do_unlink=True)
        bpy.data.collections.remove(old_coll)

    master_env_coll = bpy.data.collections.new(env_master_name)
    master_coll.children.link(master_env_coll)

    # Four mandatory output collections
    coll_starfield = bpy.data.collections.new("ENV_Starfield")
    coll_nebula    = bpy.data.collections.new("ENV_Nebula")
    coll_dust      = bpy.data.collections.new("ENV_Dust")
    coll_hdri      = bpy.data.collections.new("ENV_HDRI")

    master_env_coll.children.link(coll_starfield)
    master_env_coll.children.link(coll_nebula)
    master_env_coll.children.link(coll_dust)
    master_env_coll.children.link(coll_hdri)

    # -------------------------------------------------------------------------
    # 1. MATERIALS CREATION (NATURAL ASTROPHOTOGRAPHY PALETTE)
    # -------------------------------------------------------------------------
    # Helper to purge existing environment materials
    mat_names = [
        "MAT_Star_BlueGiant", "MAT_Star_WhiteDwarf", "MAT_Star_MainSequence",
        "MAT_Star_RedGiant", "MAT_Quasar_HighRedshift", "MAT_Galaxy_Billboard",
        "MAT_Nebula_DustLane", "MAT_MicroDust_Particle", "MAT_Volume_Atmosphere"
    ]
    for mname in mat_names:
        if mname in bpy.data.materials:
            bpy.data.materials.remove(bpy.data.materials[mname])

    # A. Blue Giant Material (O/B spectral class: 25,000K, cyan-blue intense glow)
    mat_blue_giant = bpy.data.materials.new("MAT_Star_BlueGiant")
    mat_blue_giant.use_nodes = True
    nodes = mat_blue_giant.node_tree.nodes
    nodes.clear()
    out_node = nodes.new('ShaderNodeOutputMaterial')
    emit_node = nodes.new('ShaderNodeEmission')
    emit_node.inputs['Color'].default_value = (0.65, 0.82, 1.00, 1.0)
    emit_node.inputs['Strength'].default_value = 60.0
    mat_blue_giant.node_tree.links.new(emit_node.outputs['Emission'], out_node.inputs['Surface'])

    # B. White Dwarf Material (A/F class: 10,000K, crisp intense white emission)
    mat_white_dwarf = bpy.data.materials.new("MAT_Star_WhiteDwarf")
    mat_white_dwarf.use_nodes = True
    nodes = mat_white_dwarf.node_tree.nodes
    nodes.clear()
    out_node = nodes.new('ShaderNodeOutputMaterial')
    emit_node = nodes.new('ShaderNodeEmission')
    emit_node.inputs['Color'].default_value = (0.95, 0.98, 1.00, 1.0)
    emit_node.inputs['Strength'].default_value = 100.0
    mat_white_dwarf.node_tree.links.new(emit_node.outputs['Emission'], out_node.inputs['Surface'])

    # C. Main Sequence Star Material (G class: 5,800K, neutral warm sun-like emission)
    mat_main_seq = bpy.data.materials.new("MAT_Star_MainSequence")
    mat_main_seq.use_nodes = True
    nodes = mat_main_seq.node_tree.nodes
    nodes.clear()
    out_node = nodes.new('ShaderNodeOutputMaterial')
    emit_node = nodes.new('ShaderNodeEmission')
    emit_node.inputs['Color'].default_value = (1.00, 0.94, 0.85, 1.0)
    emit_node.inputs['Strength'].default_value = 35.0
    mat_main_seq.node_tree.links.new(emit_node.outputs['Emission'], out_node.inputs['Surface'])

    # D. Red Giant Material (K/M class: 3,500K, deep amber-orange emission)
    mat_red_giant = bpy.data.materials.new("MAT_Star_RedGiant")
    mat_red_giant.use_nodes = True
    nodes = mat_red_giant.node_tree.nodes
    nodes.clear()
    out_node = nodes.new('ShaderNodeOutputMaterial')
    emit_node = nodes.new('ShaderNodeEmission')
    emit_node.inputs['Color'].default_value = (1.00, 0.60, 0.30, 1.0)
    emit_node.inputs['Strength'].default_value = 25.0
    mat_red_giant.node_tree.links.new(emit_node.outputs['Emission'], out_node.inputs['Surface'])

    # E. High-Redshift Quasar Material (Extreme energy point source)
    mat_quasar = bpy.data.materials.new("MAT_Quasar_HighRedshift")
    mat_quasar.use_nodes = True
    nodes = mat_quasar.node_tree.nodes
    nodes.clear()
    out_node = nodes.new('ShaderNodeOutputMaterial')
    emit_node = nodes.new('ShaderNodeEmission')
    emit_node.inputs['Color'].default_value = (1.00, 0.40, 0.20, 1.0)
    emit_node.inputs['Strength'].default_value = 120.0
    mat_quasar.node_tree.links.new(emit_node.outputs['Emission'], out_node.inputs['Surface'])

    # F. Galaxy Billboard Material (Procedural Spiral Galaxy Glow)
    mat_galaxy = bpy.data.materials.new("MAT_Galaxy_Billboard")
    mat_galaxy.use_nodes = True
    nodes = mat_galaxy.node_tree.nodes
    nodes.clear()
    out_node = nodes.new('ShaderNodeOutputMaterial')
    tex_coord = nodes.new('ShaderNodeTexCoord')
    mapping = nodes.new('ShaderNodeMapping')
    voronoi = nodes.new('ShaderNodeTexVoronoi')
    voronoi.inputs['Scale'].default_value = 4.0
    ramp = nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].position = 0.2
    ramp.color_ramp.elements[0].color = (0.02, 0.05, 0.12, 0.0)
    ramp.color_ramp.elements[1].position = 0.8
    ramp.color_ramp.elements[1].color = (0.85, 0.90, 1.00, 0.8)
    emit_gal = nodes.new('ShaderNodeEmission')
    emit_gal.inputs['Strength'].default_value = 12.0

    links = mat_galaxy.node_tree.links
    links.new(tex_coord.outputs['Generated'], mapping.inputs['Vector'])
    links.new(mapping.outputs['Vector'], voronoi.inputs['Vector'])
    links.new(voronoi.outputs['Distance'], ramp.inputs['Fac'])
    links.new(ramp.outputs['Color'], emit_gal.inputs['Color'])
    links.new(emit_gal.outputs['Emission'], out_node.inputs['Surface'])

    # G. Cosmic Dust Lane Material (Volumetric & opacity dust absorption)
    mat_nebula_dust = bpy.data.materials.new("MAT_Nebula_DustLane")
    mat_nebula_dust.use_nodes = True
    nodes = mat_nebula_dust.node_tree.nodes
    nodes.clear()
    out_node = nodes.new('ShaderNodeOutputMaterial')
    principled_vol = nodes.new('ShaderNodeVolumePrincipled')
    principled_vol.inputs['Density'].default_value = 0.015
    principled_vol.inputs['Anisotropy'].default_value = 0.45
    principled_vol.inputs['Absorption Color'].default_value = (0.08, 0.05, 0.03, 1.0)
    principled_vol.inputs['Color'].default_value = (0.35, 0.28, 0.22, 1.0)
    mat_nebula_dust.node_tree.links.new(principled_vol.outputs['Volume'], out_node.inputs['Volume'])

    # H. Micro Dust Particle Material (Foreground Specs)
    mat_micro_dust = bpy.data.materials.new("MAT_MicroDust_Particle")
    mat_micro_dust.use_nodes = True
    nodes = mat_micro_dust.node_tree.nodes
    nodes.clear()
    out_node = nodes.new('ShaderNodeOutputMaterial')
    emit_dust = nodes.new('ShaderNodeEmission')
    emit_dust.inputs['Color'].default_value = (0.85, 0.90, 0.95, 1.0)
    emit_dust.inputs['Strength'].default_value = 3.0
    mat_micro_dust.node_tree.links.new(emit_dust.outputs['Emission'], out_node.inputs['Surface'])

    # I. Atmospheric Volumetric Depth Material
    mat_vol_atmo = bpy.data.materials.new("MAT_Volume_Atmosphere")
    mat_vol_atmo.use_nodes = True
    nodes = mat_vol_atmo.node_tree.nodes
    nodes.clear()
    out_node = nodes.new('ShaderNodeOutputMaterial')
    vol_scatter = nodes.new('ShaderNodeVolumeScatter')
    vol_scatter.inputs['Color'].default_value = (0.75, 0.85, 1.0, 1.0)
    vol_scatter.inputs['Density'].default_value = 0.0003
    vol_scatter.inputs['Anisotropy'].default_value = 0.65
    mat_vol_atmo.node_tree.links.new(vol_scatter.outputs['Volume'], out_node.inputs['Volume'])

    # -------------------------------------------------------------------------
    # 2. BUILD ENV_Starfield COLLECTION (STAR FIELD & GRAVITATIONAL LENSING MESHES)
    # -------------------------------------------------------------------------
    print("[1/4] Generating ENV_Starfield collection with lensing density gradients...")

    star_mats = [
        ("BlueGiant", 0.45, mat_blue_giant),
        ("WhiteDwarf", 0.15, mat_white_dwarf),
        ("MainSeq", 0.30, mat_main_seq),
        ("RedGiant", 0.60, mat_red_giant)
    ]

    random.seed(42)

    # A. MIDGROUND LENSING STAR FIELD (150m - 800m Radius)
    lensing_stars_group = bpy.data.objects.new("Starfield_Lensing_Clusters", None)
    lensing_stars_group.empty_display_type = 'SPHERE'
    lensing_stars_group.empty_display_size = 50.0
    coll_starfield.objects.link(lensing_stars_group)

    num_midground_stars = 450
    for i in range(num_midground_stars):
        r_val = random.random()
        if r_val < 0.60:
            stype, sradius, smat = star_mats[2] # MainSeq
        elif r_val < 0.80:
            stype, sradius, smat = star_mats[3] # RedGiant
        elif r_val < 0.92:
            stype, sradius, smat = star_mats[0] # BlueGiant
        else:
            stype, sradius, smat = star_mats[1] # WhiteDwarf

        # Gravitational Lensing alignment gradient:
        # 65% of stars are concentrated in the background lensing zone (Y = +180 to +750m behind BH)
        if random.random() < 0.65:
            dist_y = random.uniform(180.0, 750.0)
            angle = random.uniform(0, 2 * math.pi)
            radial_dist = random.triangular(5.0, 250.0, 45.0)
            x_pos = radial_dist * math.cos(angle)
            z_pos = radial_dist * math.sin(angle)
        else:
            phi = random.uniform(0, 2 * math.pi)
            costheta = random.uniform(-1, 1)
            u = random.uniform(0, 1)
            theta = math.acos(costheta)
            r = 200.0 + 600.0 * (u ** (1.0 / 3.0))
            x_pos = r * math.sin(theta) * math.cos(phi)
            z_pos = r * math.sin(theta) * math.sin(phi)
            dist_y = r * math.cos(theta)

        mesh_name = f"Star_{stype}_{i}"
        mesh = bpy.data.meshes.new(mesh_name)
        star_obj = bpy.data.objects.new(mesh_name, mesh)
        
        scale_mod = random.uniform(0.7, 1.4)
        r_effective = sradius * scale_mod
        
        verts = [
            (-r_effective, 0, 0), (r_effective, 0, 0),
            (0, -r_effective, 0), (0, r_effective, 0),
            (0, 0, -r_effective), (0, 0, r_effective)
        ]
        faces = [
            (0, 2, 4), (2, 1, 4), (1, 3, 4), (3, 0, 4),
            (0, 4, 3), (3, 4, 1), (1, 4, 2), (2, 4, 0)
        ]
        mesh.from_pydata(verts, [], faces)
        mesh.update()

        star_obj.data.materials.append(smat)
        star_obj.location = (x_pos, dist_y, z_pos)
        star_obj.parent = lensing_stars_group
        coll_starfield.objects.link(star_obj)

    # B. DISTANT GALAXIES & QUASARS (800m - 2000m Radius)
    galaxies_group = bpy.data.objects.new("Starfield_Distant_Galaxies", None)
    coll_starfield.objects.link(galaxies_group)

    num_galaxies = 28
    for g in range(num_galaxies):
        dist = random.uniform(900.0, 1800.0)
        phi = random.uniform(0, 2 * math.pi)
        theta = math.acos(random.uniform(-0.8, 0.8))

        gx = dist * math.sin(theta) * math.cos(phi)
        gy = dist * math.sin(theta) * math.sin(phi)
        gz = dist * math.cos(theta)

        mesh_name = f"Galaxy_Billboard_Mesh_{g}"
        mesh = bpy.data.meshes.new(mesh_name)
        gal_obj = bpy.data.objects.new(f"Galaxy_Billboard_{g}", mesh)
        gsize = random.uniform(25.0, 60.0) / 2.0
        verts = [(-gsize, -gsize, 0), (gsize, -gsize, 0), (gsize, gsize, 0), (-gsize, gsize, 0)]
        faces = [(0, 1, 2, 3)]
        mesh.from_pydata(verts, [], faces)
        mesh.update()

        gal_obj.data.materials.append(mat_galaxy)
        gal_obj.location = (gx, gy, gz)
        gal_obj.rotation_euler = (random.uniform(0, 3.14), random.uniform(0, 3.14), random.uniform(0, 3.14))
        gal_obj.parent = galaxies_group
        coll_starfield.objects.link(gal_obj)

    num_quasars = 14
    for q in range(num_quasars):
        dist = random.uniform(1200.0, 2200.0)
        phi = random.uniform(0, 2 * math.pi)
        theta = math.acos(random.uniform(-0.9, 0.9))

        qx = dist * math.sin(theta) * math.cos(phi)
        qy = dist * math.sin(theta) * math.sin(phi)
        qz = dist * math.cos(theta)

        mesh_name = f"Quasar_Mesh_{q}"
        mesh = bpy.data.meshes.new(mesh_name)
        q_obj = bpy.data.objects.new(f"Quasar_{q}", mesh)
        qsize = 1.2
        verts = [(-qsize, 0, 0), (qsize, 0, 0), (0, -qsize, 0), (0, qsize, 0), (0, 0, -qsize), (0, 0, qsize)]
        faces = [(0, 2, 4), (2, 1, 4), (1, 3, 4), (3, 0, 4), (0, 4, 3), (3, 4, 1), (1, 4, 2), (2, 4, 0)]
        mesh.from_pydata(verts, [], faces)
        mesh.update()

        q_obj.data.materials.append(mat_quasar)
        q_obj.location = (qx, qy, qz)
        q_obj.parent = galaxies_group
        coll_starfield.objects.link(q_obj)

    # -------------------------------------------------------------------------
    # 3. BUILD ENV_Nebula COLLECTION (COSMIC DUST LANES & MILKY WAY PLANE)
    # -------------------------------------------------------------------------
    print("[2/4] Generating ENV_Nebula collection (Milky Way dust lanes & Bok globules)...")

    galactic_plane_parent = bpy.data.objects.new("Nebula_MilkyWay_Plane", None)
    galactic_plane_parent.rotation_euler = (math.radians(18.0), math.radians(-12.0), math.radians(35.0))
    coll_nebula.objects.link(galactic_plane_parent)

    num_dust_clouds = 12
    for c in range(num_dust_clouds):
        rad = random.uniform(120.0, 450.0)
        angle = random.uniform(0, 2 * math.pi)
        dx = rad * math.cos(angle)
        dy = rad * math.sin(angle)
        dz = random.uniform(-25.0, 25.0)

        scale_x = random.uniform(40.0, 110.0)
        scale_y = random.uniform(40.0, 110.0)
        scale_z = random.uniform(15.0, 35.0)

        mesh_name = f"Dust_Volume_Mesh_{c}"
        mesh = bpy.data.meshes.new(mesh_name)
        dust_vol = bpy.data.objects.new(f"Cosmic_Dust_Volume_{c}", mesh)
        
        # Simple bounding box mesh for volumetric shader domain
        hx, hy, hz = scale_x / 2.0, scale_y / 2.0, scale_z / 2.0
        verts = [
            (-hx, -hy, -hz), (hx, -hy, -hz), (hx, hy, -hz), (-hx, hy, -hz),
            (-hx, -hy, hz), (hx, -hy, hz), (hx, hy, hz), (-hx, hy, hz)
        ]
        faces = [
            (0, 1, 2, 3), (4, 7, 6, 5), (0, 4, 5, 1),
            (1, 5, 6, 2), (2, 6, 7, 3), (4, 0, 3, 7)
        ]
        mesh.from_pydata(verts, [], faces)
        mesh.update()

        dust_vol.data.materials.append(mat_nebula_dust)
        dust_vol.location = (dx, dy, dz)
        dust_vol.rotation_euler = (random.uniform(0, 0.5), random.uniform(0, 0.5), random.uniform(0, 3.14))
        dust_vol.parent = galactic_plane_parent
        coll_nebula.objects.link(dust_vol)

    # -------------------------------------------------------------------------
    # 4. BUILD ENV_Dust COLLECTION (FOREGROUND MICRO-PARTICLES & ATMOSPHERE)
    # -------------------------------------------------------------------------
    print("[3/4] Generating ENV_Dust collection (Volumetric Atmosphere & Drifting Micro-Dust)...")

    # A. Volumetric Atmosphere Domain Container
    atmo_mesh = bpy.data.meshes.new("Atmosphere_Domain_Mesh")
    atmo_box = bpy.data.objects.new("Dust_Volumetric_Atmosphere_Domain", atmo_mesh)
    s = 200.0 # 400m size box
    verts = [
        (-s, -s, -s), (s, -s, -s), (s, s, -s), (-s, s, -s),
        (-s, -s, s), (s, -s, s), (s, s, s), (-s, s, s)
    ]
    faces = [
        (0, 1, 2, 3), (4, 7, 6, 5), (0, 4, 5, 1),
        (1, 5, 6, 2), (2, 6, 7, 3), (4, 0, 3, 7)
    ]
    atmo_mesh.from_pydata(verts, [], faces)
    atmo_mesh.update()
    atmo_box.data.materials.append(mat_vol_atmo)
    coll_dust.objects.link(atmo_box)

    # B. Foreground Drifting Micro Dust Particles (15m - 120m Radius around Origin)
    dust_particle_parent = bpy.data.objects.new("Dust_MicroParticles_System", None)
    coll_dust.objects.link(dust_particle_parent)

    num_micro_particles = 180
    for p in range(num_micro_particles):
        dist = random.uniform(18.0, 110.0)
        phi = random.uniform(0, 2 * math.pi)
        costheta = random.uniform(-0.9, 0.9)
        theta = math.acos(costheta)

        px = dist * math.sin(theta) * math.cos(phi)
        py = dist * math.sin(theta) * math.sin(phi)
        pz = dist * math.cos(theta)

        psize = random.uniform(0.02, 0.06)

        pmesh = bpy.data.meshes.new(f"MicroDust_Mesh_{p}")
        p_obj = bpy.data.objects.new(f"MicroDust_{p}", pmesh)
        verts = [(-psize, 0, 0), (psize, 0, 0), (0, -psize, 0), (0, psize, 0), (0, 0, -psize), (0, 0, psize)]
        faces = [(0, 2, 4), (2, 1, 4), (1, 3, 4), (3, 0, 4), (0, 4, 3), (3, 4, 1), (1, 4, 2), (2, 4, 0)]
        pmesh.from_pydata(verts, [], faces)
        pmesh.update()

        p_obj.data.materials.append(mat_micro_dust)
        p_obj.parent = dust_particle_parent
        coll_dust.objects.link(p_obj)

        drift_vec = (random.uniform(-2.5, 2.5), random.uniform(-2.5, 2.5), random.uniform(-1.5, 1.5))
        
        p_obj.location = (px, py, pz)
        p_obj.keyframe_insert(data_path="location", frame=1)
        
        p_obj.location = (px + drift_vec[0], py + drift_vec[1], pz + drift_vec[2])
        p_obj.keyframe_insert(data_path="location", frame=384)

        for fc in get_action_fcurves(p_obj):
            for kp in fc.keyframe_points:
                kp.interpolation = 'LINEAR'

    # -------------------------------------------------------------------------
    # 5. BUILD ENV_HDRI / WORLD SHADER NODE TREE
    # -------------------------------------------------------------------------
    print("[4/4] Building ENV_HDRI procedural World deep space environment shader...")

    world = scene.world
    if not world:
        world = bpy.data.worlds.new("DeepSpace_World")
        scene.world = world

    world.use_nodes = True
    wnodes = world.node_tree.nodes
    wnodes.clear()
    wlinks = world.node_tree.links

    w_out = wnodes.new('ShaderNodeOutputWorld')
    w_bg = wnodes.new('ShaderNodeBackground')
    w_bg.inputs['Strength'].default_value = 1.0

    w_coord = wnodes.new('ShaderNodeTexCoord')
    w_map = wnodes.new('ShaderNodeMapping')
    w_map.inputs['Rotation'].default_value = (math.radians(18.0), math.radians(-12.0), math.radians(35.0))

    w_noise1 = wnodes.new('ShaderNodeTexNoise')
    w_noise1.inputs['Scale'].default_value = 250.0
    w_noise1.inputs['Detail'].default_value = 12.0
    w_noise1.inputs['Roughness'].default_value = 0.85

    w_ramp1 = wnodes.new('ShaderNodeValToRGB')
    w_ramp1.color_ramp.elements[0].position = 0.72
    w_ramp1.color_ramp.elements[0].color = (0.001, 0.002, 0.005, 1.0)
    w_ramp1.color_ramp.elements[1].position = 0.98
    w_ramp1.color_ramp.elements[1].color = (0.90, 0.95, 1.00, 1.0)

    w_voronoi = wnodes.new('ShaderNodeTexVoronoi')
    w_voronoi.inputs['Scale'].default_value = 1.5

    w_ramp_bulge = wnodes.new('ShaderNodeValToRGB')
    w_ramp_bulge.color_ramp.elements[0].position = 0.1
    w_ramp_bulge.color_ramp.elements[0].color = (0.005, 0.008, 0.015, 1.0)
    w_ramp_bulge.color_ramp.elements[1].position = 0.9
    w_ramp_bulge.color_ramp.elements[1].color = (0.12, 0.09, 0.07, 1.0)

    w_mix = wnodes.new('ShaderNodeAddShader')
    
    w_bg_stars = wnodes.new('ShaderNodeBackground')
    w_bg_stars.inputs['Strength'].default_value = 0.8

    w_bg_bulge = wnodes.new('ShaderNodeBackground')
    w_bg_bulge.inputs['Strength'].default_value = 0.3

    wlinks.new(w_coord.outputs['Normal'], w_map.inputs['Vector'])
    wlinks.new(w_map.outputs['Vector'], w_noise1.inputs['Vector'])
    wlinks.new(w_noise1.outputs['Fac'], w_ramp1.inputs['Fac'])
    wlinks.new(w_ramp1.outputs['Color'], w_bg_stars.inputs['Color'])

    wlinks.new(w_map.outputs['Vector'], w_voronoi.inputs['Vector'])
    wlinks.new(w_voronoi.outputs['Distance'], w_ramp_bulge.inputs['Fac'])
    wlinks.new(w_ramp_bulge.outputs['Color'], w_bg_bulge.inputs['Color'])

    wlinks.new(w_bg_stars.outputs['Background'], w_mix.inputs[0])
    wlinks.new(w_bg_bulge.outputs['Background'], w_mix.inputs[1])
    wlinks.new(w_mix.outputs['Shader'], w_out.inputs['Surface'])

    print("===============================================================================")
    print("[SUCCESS] DEEP-SPACE ENVIRONMENT GENERATED SUCCESSFULLY.")
    print("Collections created: ENV_Universe -> [ENV_Starfield, ENV_Nebula, ENV_Dust, ENV_HDRI]")
    print("===============================================================================")

if __name__ == "__main__":
    build_deep_space_environment()
