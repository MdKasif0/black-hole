# Cinematic Kerr Black Hole Simulation

An ultra-realistic, scientifically inspired, procedural Kerr Black Hole simulation created in Blender 4.x/5.x using Geometry Nodes and Cycles procedural shader networks.

![Kerr Black Hole Preview](kerr_black_hole_preview.png)

## Overview

This project simulates the visual and physical behavior of a rotating Kerr black hole, featuring:

- **Spherical Event Horizon**: Pitch-black photon absorber material with zero reflectivity, zero diffuse, and zero transmission.
- **Razor-Sharp Photon Ring**: Intense white-hot core emission with cyan/blue halo falloff and procedural micro-fluctuations.
- **Accretion Disk & Geometry Nodes**: Procedural disk with differential Keplerian rotation ($\omega \propto r^{-1.5}$), volumetric Z-axis thickness turbulence, and radial thermal gradient (White-hot inner plasma $\rightarrow$ Golden orange mid-disk $\rightarrow$ Dark crimson red outer disk).
- **Plasma Particle System**: Procedural point instance emitter simulating plasma flow drifting toward the event horizon.
- **Relativistic Gravitational Lensing**: Refraction shell simulating Einstein ring distortion, warping top/bottom accretion disk light around the event horizon.

## Deliverables & Project Files

- **`kerr_black_hole_simulation.blend`**: Main interactive 3D Blender project file.
- **`kerr_black_hole_simulation.mp4`**: Rendered HD 1080p/720p 30 FPS MP4 video animation.
- **`build_kerr_black_hole.py`**: Python automation script to generate the entire procedural Blender scene from scratch.
- **`verify_simulation.py`**: Verification script to validate collection structure, materials, nodes, and test rendering.
- **`render_simulation_video.py`**: Automated animation render script for MP4 video export.

## Quick Start / Running the Code

To generate or rebuild the Blender scene automatically:

```bash
blender --background --python build_kerr_black_hole.py
```

To render the simulation animation into an MP4 video:

```bash
blender "kerr_black_hole_simulation.blend" --background --python render_simulation_video.py -a
```

## Requirements

- **Blender**: 4.0 or higher (Tested on Blender 5.2.0 LTS)
- **Render Engine**: Cycles
- **Dependencies**: Python 3.10+, FFmpeg (for video encoding)
