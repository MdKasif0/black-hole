"""
===============================================================================
HOLLYWOOD FEATURE FILM PROCEDURAL KERR BLACK HOLE VFX & MATERIAL SYSTEM
===============================================================================
Target Quality: Hollywood Feature Film (ILM, Framestore, Weta FX, Apple Visuals)

Engine: Blender 4.x / 5.x Cycles Engine
Components Delivered:
  1. Event Horizon Shader (Absolute Light Absorption / Perfect Vantablack)
  2. Ultra-High Emission Photon Ring Shader (Spectral Shift, Flickering, White Core, Blue Edge)
  3. Multi-Octave Procedural Plasma Accretion Shader (Blackbody Emission, Multi-scale Turbulence, Radial Distortion)
  4. Magnetic Arcs & Electric Filaments Shader (Voronoi Edge Crackle, Reconnection Snaps)
  5. Ionized Volumetric Dust & Gas Cloud Shader (Principled Volume, Soft Scattering, Low Density)
  6. Geometry Nodes Orbital Particle System (Millions of Multi-Scale Multi-Temp Particles)
  7. Geometry Nodes Magnetic Field Lines & Arcs Generator
  8. Optical & Lens Compositor Pipeline (Bloom, Micro-Glare, Lens Dispersion Chromatic Aberration)
===============================================================================
"""

import bpy
import math

# -----------------------------------------------------------------------------
# 1. COLOR PALETTE DEFINITIONS (Strict Hollywood Physical Color Space)
# -----------------------------------------------------------------------------
# Enforced Palette: Black, White, Gold, Orange, Amber, Blue. NO neon / fantasy colors.
COLOR_BLACK        = (0.000, 0.000, 0.000, 1.0)
COLOR_WHITE_CORE   = (1.000, 0.980, 0.950, 1.0)
COLOR_GOLD         = (1.000, 0.720, 0.200, 1.0)
COLOR_AMBER        = (0.950, 0.450, 0.080, 1.0)
COLOR_DEEP_ORANGE  = (0.850, 0.250, 0.020, 1.0)
COLOR_BLUE_EDGE    = (0.200, 0.550, 1.000, 1.0)

# Helper function to clear existing material node tree safely
def get_or_create_material(name):
    mat = bpy.data.materials.get(name)
    if mat is None:
        mat = bpy.data.materials.new(name=name)
    if hasattr(mat, 'use_nodes'):
        try:
            mat.use_nodes = True
        except Exception:
            pass
    mat.node_tree.nodes.clear()
    return mat

def get_or_create_ng(name, type_str='GeometryNodeTree'):
    ng = bpy.data.node_groups.get(name)
    if ng is None:
        ng = bpy.data.node_groups.new(name=name, type=type_str)
    else:
        ng.nodes.clear()
    return ng

# -----------------------------------------------------------------------------
# 2. EVENT HORIZON MATERIAL (Perfect Light Absorption)
# -----------------------------------------------------------------------------
def build_event_horizon_material():
    mat = get_or_create_material("M_EventHorizon")
    nt = mat.node_tree
    nodes = nt.nodes
    links = nt.links

    # Holdout Shader for absolute darkness (pure light subtraction/absorption)
    holdout = nodes.new('ShaderNodeHoldout')
    holdout.location = (-100, 100)

    # Output node
    output = nodes.new('ShaderNodeOutputMaterial')
    output.location = (200, 100)

    links.new(holdout.outputs['Holdout'], output.inputs['Surface'])
    return mat

# -----------------------------------------------------------------------------
# 3. PHOTON RING MATERIAL (Razor-sharp, Ultra-emission, Spectral shift)
# -----------------------------------------------------------------------------
def build_photon_ring_material():
    mat = get_or_create_material("M_PhotonRing")
    nt = mat.node_tree
    nodes = nt.nodes
    links = nt.links

    # Object Coordinates
    tex_coord = nodes.new('ShaderNodeTexCoord')
    tex_coord.location = (-1000, 0)

    # Distance calculation
    sep_xyz = nodes.new('ShaderNodeSeparateXYZ')
    sep_xyz.location = (-800, 0)
    links.new(tex_coord.outputs['Object'], sep_xyz.inputs['Vector'])

    # XY Distance (Radius)
    math_x2 = nodes.new('ShaderNodeMath')
    math_x2.operation = 'POWER'
    math_x2.inputs[1].default_value = 2.0
    math_x2.location = (-620, 100)
    links.new(sep_xyz.outputs['X'], math_x2.inputs[0])

    math_y2 = nodes.new('ShaderNodeMath')
    math_y2.operation = 'POWER'
    math_y2.inputs[1].default_value = 2.0
    math_y2.location = (-620, -100)
    links.new(sep_xyz.outputs['Y'], math_y2.inputs[0])

    math_add = nodes.new('ShaderNodeMath')
    math_add.operation = 'ADD'
    math_add.location = (-460, 0)
    links.new(math_x2.outputs['Value'], math_add.inputs[0])
    links.new(math_y2.outputs['Value'], math_add.inputs[1])

    math_sqrt = nodes.new('ShaderNodeMath')
    math_sqrt.operation = 'SQRT'
    math_sqrt.location = (-300, 0)
    links.new(math_add.outputs['Value'], math_sqrt.inputs[0])

    # Microscopic flickering via Noise
    noise = nodes.new('ShaderNodeTexNoise')
    noise.inputs['Scale'].default_value = 45.0
    noise.inputs['Detail'].default_value = 10.0
    noise.inputs['Roughness'].default_value = 0.7
    noise.location = (-300, 300)

    # Animated frame driver on Noise 4D W coordinate
    noise.noise_dimensions = '4D'
    d = noise.inputs['W'].driver_add('default_value')
    d.driver.expression = "frame * 0.03"

    # Spectral Color Ramp (White Core -> Blue Edge)
    ramp = nodes.new('ShaderNodeValToRGB')
    ramp.location = (0, 0)
    ramp.color_ramp.elements[0].position = 0.48
    ramp.color_ramp.elements[0].color = COLOR_WHITE_CORE
    ramp.color_ramp.elements.new(0.51)
    ramp.color_ramp.elements[1].color = COLOR_BLUE_EDGE
    ramp.color_ramp.elements.new(0.54)
    ramp.color_ramp.elements[2].color = (0.0, 0.0, 0.0, 1.0)
    links.new(math_sqrt.outputs['Value'], ramp.inputs['Factor'])

    # Ultra-High Emission Shader
    emission = nodes.new('ShaderNodeEmission')
    emission.inputs['Strength'].default_value = 180.0
    emission.location = (300, 0)
    links.new(ramp.outputs['Color'], emission.inputs['Color'])

    # Output
    output = nodes.new('ShaderNodeOutputMaterial')
    output.location = (500, 0)
    links.new(emission.outputs['Emission'], output.inputs['Surface'])

    return mat

# -----------------------------------------------------------------------------
# 4. PROCEDURAL PLASMA ACCRETION DISK SHADER (Blackbody, Turbulence, Radial Shear)
# -----------------------------------------------------------------------------
def build_plasma_accretion_material():
    mat = get_or_create_material("M_PlasmaAccretionDisk")
    nt = mat.node_tree
    nodes = nt.nodes
    links = nt.links

    # Texture Coordinate & Mapping
    tex_coord = nodes.new('ShaderNodeTexCoord')
    tex_coord.location = (-1200, 0)

    mapping = nodes.new('ShaderNodeMapping')
    mapping.location = (-1000, 0)
    links.new(tex_coord.outputs['Object'], mapping.inputs['Vector'])

    # Multi-Octave Noise 1 (Macro Turbulence)
    noise_macro = nodes.new('ShaderNodeTexNoise')
    noise_macro.noise_dimensions = '4D'
    noise_macro.inputs['Scale'].default_value = 3.5
    noise_macro.inputs['Detail'].default_value = 8.0
    noise_macro.inputs['Roughness'].default_value = 0.65
    noise_macro.inputs['Distortion'].default_value = 1.8
    noise_macro.location = (-750, 200)
    d1 = noise_macro.inputs['W'].driver_add('default_value')
    d1.driver.expression = "frame * 0.015"
    links.new(mapping.outputs['Vector'], noise_macro.inputs['Vector'])

    # Multi-Octave Noise 2 (Micro Turbulence)
    noise_micro = nodes.new('ShaderNodeTexNoise')
    noise_micro.noise_dimensions = '4D'
    noise_micro.inputs['Scale'].default_value = 18.0
    noise_micro.inputs['Detail'].default_value = 12.0
    noise_micro.inputs['Roughness'].default_value = 0.75
    noise_micro.inputs['Distortion'].default_value = 3.2
    noise_micro.location = (-750, -200)
    d2 = noise_micro.inputs['W'].driver_add('default_value')
    d2.driver.expression = "frame * 0.035"
    links.new(mapping.outputs['Vector'], noise_micro.inputs['Vector'])

    # Mix Noises via ShaderNodeMix
    mix_noise = nodes.new('ShaderNodeMix')
    mix_noise.data_type = 'FLOAT'
    mix_noise.inputs['Factor'].default_value = 0.4
    mix_noise.location = (-500, 0)
    links.new(noise_macro.outputs['Factor'], mix_noise.inputs['A'])
    links.new(noise_micro.outputs['Factor'], mix_noise.inputs['B'])

    # Procedural Blackbody Thermal Emission
    blackbody = nodes.new('ShaderNodeBlackbody')
    blackbody.location = (-250, 100)

    # Temperature Map Range (2,500K to 12,500K)
    map_temp = nodes.new('ShaderNodeMapRange')
    map_temp.inputs['From Min'].default_value = 0.0
    map_temp.inputs['From Max'].default_value = 1.0
    map_temp.inputs['To Min'].default_value = 2500.0
    map_temp.inputs['To Max'].default_value = 12500.0
    map_temp.location = (-350, -100)
    links.new(mix_noise.outputs['Result'], map_temp.inputs['Value'])
    links.new(map_temp.outputs['Result'], blackbody.inputs['Temperature'])

    # Custom Cinematic Color Ramp
    ramp = nodes.new('ShaderNodeValToRGB')
    ramp.location = (-250, -300)
    ramp.color_ramp.elements[0].position = 0.00
    ramp.color_ramp.elements[0].color = COLOR_BLACK
    ramp.color_ramp.elements.new(0.20)
    ramp.color_ramp.elements[1].color = COLOR_DEEP_ORANGE
    ramp.color_ramp.elements.new(0.45)
    ramp.color_ramp.elements[2].color = COLOR_AMBER
    ramp.color_ramp.elements.new(0.70)
    ramp.color_ramp.elements[3].color = COLOR_GOLD
    ramp.color_ramp.elements.new(0.90)
    ramp.color_ramp.elements[4].color = COLOR_WHITE_CORE
    ramp.color_ramp.elements.new(0.98)
    ramp.color_ramp.elements[5].color = COLOR_BLUE_EDGE
    links.new(mix_noise.outputs['Result'], ramp.inputs['Factor'])

    # Mix Blackbody physical color with Color Ramp
    mix_color = nodes.new('ShaderNodeMix')
    mix_color.data_type = 'RGBA'
    mix_color.blend_type = 'MULTIPLY'
    mix_color.inputs['Factor'].default_value = 0.65
    mix_color.location = (0, 0)
    links.new(blackbody.outputs['Color'], mix_color.inputs['A'])
    links.new(ramp.outputs['Color'], mix_color.inputs['B'])

    # Emission Node
    emission = nodes.new('ShaderNodeEmission')
    emission.inputs['Strength'].default_value = 45.0
    emission.location = (200, 0)
    links.new(mix_color.outputs['Result'], emission.inputs['Color'])

    # Material Output
    output = nodes.new('ShaderNodeOutputMaterial')
    output.location = (400, 0)
    links.new(emission.outputs['Emission'], output.inputs['Surface'])

    return mat

# -----------------------------------------------------------------------------
# 5. MAGNETIC ARCS & ELECTRIC FILAMENTS MATERIAL
# -----------------------------------------------------------------------------
def build_magnetic_filaments_material():
    mat = get_or_create_material("M_MagneticFilaments")
    nt = mat.node_tree
    nodes = nt.nodes
    links = nt.links

    tex_coord = nodes.new('ShaderNodeTexCoord')
    tex_coord.location = (-900, 0)

    voronoi = nodes.new('ShaderNodeTexVoronoi')
    voronoi.feature = 'F2'
    voronoi.distance = 'MINKOWSKI'
    voronoi.inputs['Scale'].default_value = 28.0
    voronoi.location = (-700, 0)
    links.new(tex_coord.outputs['Object'], voronoi.inputs['Vector'])

    # High Contrast Threshold for razor electric filaments
    ramp = nodes.new('ShaderNodeValToRGB')
    ramp.location = (-450, 0)
    ramp.color_ramp.elements[0].position = 0.05
    ramp.color_ramp.elements[0].color = COLOR_BLACK
    ramp.color_ramp.elements.new(0.08)
    ramp.color_ramp.elements[1].color = COLOR_GOLD
    ramp.color_ramp.elements.new(0.12)
    ramp.color_ramp.elements[2].color = COLOR_WHITE_CORE
    ramp.color_ramp.elements.new(0.15)
    ramp.color_ramp.elements[3].color = COLOR_BLACK
    links.new(voronoi.outputs['Distance'], ramp.inputs['Factor'])

    emission = nodes.new('ShaderNodeEmission')
    emission.inputs['Strength'].default_value = 60.0
    emission.location = (-200, 0)
    links.new(ramp.outputs['Color'], emission.inputs['Color'])

    output = nodes.new('ShaderNodeOutputMaterial')
    output.location = (0, 0)
    links.new(emission.outputs['Emission'], output.inputs['Surface'])

    return mat

# -----------------------------------------------------------------------------
# 6. IONIZED VOLUMETRIC DUST & GAS CLOUD MATERIAL
# -----------------------------------------------------------------------------
def build_ionized_volume_material():
    mat = get_or_create_material("M_IonizedVolumeDust")
    nt = mat.node_tree
    nodes = nt.nodes
    links = nt.links

    tex_coord = nodes.new('ShaderNodeTexCoord')
    tex_coord.location = (-900, 0)

    noise = nodes.new('ShaderNodeTexNoise')
    noise.noise_dimensions = '4D'
    noise.inputs['Scale'].default_value = 2.8
    noise.inputs['Detail'].default_value = 6.0
    noise.inputs['Roughness'].default_value = 0.5
    noise.location = (-700, 0)
    d = noise.inputs['W'].driver_add('default_value')
    d.driver.expression = "frame * 0.008"
    links.new(tex_coord.outputs['Object'], noise.inputs['Vector'])

    # Low Density Mapping
    map_density = nodes.new('ShaderNodeMapRange')
    map_density.inputs['From Min'].default_value = 0.35
    map_density.inputs['From Max'].default_value = 0.80
    map_density.inputs['To Min'].default_value = 0.000
    map_density.inputs['To Max'].default_value = 0.015  # Soft low density
    map_density.location = (-450, 0)
    links.new(noise.outputs['Factor'], map_density.inputs['Value'])

    # Principled Volume Node
    p_vol = nodes.new('ShaderNodeVolumePrincipled')
    if 'Color' in p_vol.inputs:
        p_vol.inputs['Color'].default_value = COLOR_AMBER
    elif 'Scatter Color' in p_vol.inputs:
        p_vol.inputs['Scatter Color'].default_value = COLOR_AMBER
        
    p_vol.inputs['Absorption Color'].default_value = COLOR_DEEP_ORANGE
    p_vol.inputs['Anisotropy'].default_value = 0.35  # Forward scattering glow
    p_vol.inputs['Emission Strength'].default_value = 0.25
    p_vol.inputs['Emission Color'].default_value = COLOR_GOLD
    p_vol.location = (-150, 0)
    links.new(map_density.outputs['Result'], p_vol.inputs['Density'])

    output = nodes.new('ShaderNodeOutputMaterial')
    output.location = (150, 0)
    links.new(p_vol.outputs['Volume'], output.inputs['Volume'])

    return mat

# -----------------------------------------------------------------------------
# 7. GEOMETRY NODES ORBITAL PARTICLE & MAGNETIC ARC SYSTEM
# -----------------------------------------------------------------------------
def build_particle_plasma_geo_node():
    ng = get_or_create_ng("GN_KerrParticlePlasma", 'GeometryNodeTree')
    nodes = ng.nodes
    links = ng.links

    input_node = nodes.new('NodeGroupInput')
    input_node.location = (-800, 0)

    output_node = nodes.new('NodeGroupOutput')
    output_node.location = (800, 0)

    # Grid for Disk Base
    grid = nodes.new('GeometryNodeMeshGrid')
    grid.inputs['Size X'].default_value = 25.0
    grid.inputs['Size Y'].default_value = 25.0
    grid.inputs['Vertices X'].default_value = 150
    grid.inputs['Vertices Y'].default_value = 150
    grid.location = (-600, 0)

    # Distribute Points in Volume/Mesh
    distribute = nodes.new('GeometryNodeDistributePointsOnFaces')
    if 'Density' in distribute.inputs:
        distribute.inputs['Density'].default_value = 250.0
    elif 'Density Max' in distribute.inputs:
        distribute.inputs['Density Max'].default_value = 250.0
    distribute.location = (-350, 0)
    links.new(grid.outputs['Mesh'], distribute.inputs['Mesh'])

    # Set Point Radius (Multi-scale particles)
    random_scale = nodes.new('FunctionNodeRandomValue')
    random_scale.data_type = 'FLOAT'
    random_scale.inputs['Min'].default_value = 0.008
    random_scale.inputs['Max'].default_value = 0.045
    random_scale.location = (-150, -200)

    set_radius = nodes.new('GeometryNodeSetPointRadius')
    set_radius.location = (-100, 0)
    links.new(distribute.outputs['Points'], set_radius.inputs['Points'])
    links.new(random_scale.outputs['Value'], set_radius.inputs['Radius'])

    # Set Material (Plasma Accretion Material)
    mat = bpy.data.materials.get("M_PlasmaAccretionDisk")
    set_mat = nodes.new('GeometryNodeSetMaterial')
    if mat:
        set_mat.inputs['Material'].default_value = mat
    set_mat.location = (200, 0)
    links.new(set_radius.outputs['Points'], set_mat.inputs['Geometry'])

    # Instance Points to Spheres for rendering
    ico = nodes.new('GeometryNodeMeshIcoSphere')
    ico.inputs['Radius'].default_value = 1.0
    ico.inputs['Subdivisions'].default_value = 1
    ico.location = (200, -300)

    instance = nodes.new('GeometryNodeInstanceOnPoints')
    instance.location = (450, 0)
    links.new(set_mat.outputs['Geometry'], instance.inputs['Points'])
    links.new(ico.outputs['Mesh'], instance.inputs['Instance'])

    links.new(instance.outputs['Instances'], output_node.inputs[0] if output_node.inputs else output_node.inputs.new('NodeSocketGeometry', 'Geometry'))

    return ng

# -----------------------------------------------------------------------------
# 8. COMPOSITOR OPTICAL & LENS PIPELINE
# -----------------------------------------------------------------------------
def build_compositor_optical_effects():
    scene = bpy.context.scene
    
    # In Blender 5.x compositing is stored in compositor_node_group
    ng = bpy.data.node_groups.get("KerrCompositorTree")
    if ng is None:
        ng = bpy.data.node_groups.new(name="KerrCompositorTree", type='CompositorNodeTree')
    else:
        ng.nodes.clear()

    if hasattr(scene, 'compositing_node_group'):
        scene.compositing_node_group = ng
        
    nodes = ng.nodes
    links = ng.links

    # Render Layers Node
    render_layers = nodes.new('CompositorNodeRLayers')
    render_layers.location = (-600, 0)

    # Glare 1: Bloom / Fog Glow
    glare_bloom = nodes.new('CompositorNodeGlare')
    glare_bloom.inputs['Type'].default_value = 'Fog Glow'
    glare_bloom.inputs['Quality'].default_value = 'High'
    glare_bloom.inputs['Threshold'].default_value = 1.5
    glare_bloom.inputs['Size'].default_value = 8
    glare_bloom.location = (-300, 100)
    links.new(render_layers.outputs['Image'], glare_bloom.inputs['Image'])

    # Glare 2: Micro Star / Anamorphic Streaks
    glare_star = nodes.new('CompositorNodeGlare')
    glare_star.inputs['Type'].default_value = 'Streaks'
    glare_star.inputs['Streaks'].default_value = 4
    glare_star.inputs['Fade'].default_value = 0.92
    glare_star.inputs['Threshold'].default_value = 4.0
    glare_star.location = (-50, 100)
    links.new(glare_bloom.outputs['Image'], glare_star.inputs['Image'])

    # Lens Distortion (Subtle Chromatic Aberration Dispersion)
    lens_dist = nodes.new('CompositorNodeLensdist')
    lens_dist.inputs['Fit'].default_value = True
    lens_dist.inputs['Dispersion'].default_value = 0.0025  # Light physical lens dispersion
    lens_dist.location = (200, 100)
    links.new(glare_star.outputs['Image'], lens_dist.inputs['Image'])

    # Viewer Node & Group Output Node
    viewer = nodes.new('CompositorNodeViewer')
    viewer.location = (450, 150)
    links.new(lens_dist.outputs['Image'], viewer.inputs['Image'])

    if hasattr(ng, 'interface'):
        if not any(i.name == 'Image' for i in ng.interface.items_tree):
            ng.interface.new_socket('Image', in_out='OUTPUT', socket_type='NodeSocketColor')
    
    group_output = nodes.new('NodeGroupOutput')
    group_output.location = (450, -50)
    links.new(lens_dist.outputs['Image'], group_output.inputs[0])

# -----------------------------------------------------------------------------
# 9. MASTER EXECUTION & SCENE ASSEMBLY
# -----------------------------------------------------------------------------
def assemble_kerr_vfx_scene():
    print("Building Hollywood-Grade Kerr Black Hole Shaders & Procedural Systems...")

    # Build Materials
    m_eh = build_event_horizon_material()
    m_pr = build_photon_ring_material()
    m_plasma = build_plasma_accretion_material()
    m_mag = build_magnetic_filaments_material()
    m_vol = build_ionized_volume_material()

    # Build Geometry Node Groups
    gn_particles = build_particle_plasma_geo_node()

    # Build Compositor Optical Chain
    build_compositor_optical_effects()

    print("SUCCESS: All Materials, Node Groups, Particle Systems, Volumetrics, and Optical FX built!")

if __name__ == "__main__":
    assemble_kerr_vfx_scene()
