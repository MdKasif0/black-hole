# 🌌 Cinematic Kerr Black Hole Simulation

[![Blender Version](https://img.shields.io/badge/Blender-4.x%20%7C%205.x-orange.svg?style=flat-square&logo=blender)](https://www.blender.org/)
[![Render Engine](https://img.shields.io/badge/Render%20Engine-Cycles-blue.svg?style=flat-square)](https://www.blender.org/features/rendering/)
[![Geometry Nodes](https://img.shields.io/badge/Procedural-Geometry%20Nodes-green.svg?style=flat-square)](https://docs.blender.org/manual/en/latest/modeling/geometry_nodes/index.html)
[![Python API](https://img.shields.io/badge/Automation-Blender%20Python%20API-yellow.svg?style=flat-square&logo=python)](https://docs.blender.org/api/current/)
[![License](https://img.shields.io/badge/License-MIT-purple.svg?style=flat-square)](LICENSE)

An ultra-realistic, scientifically inspired, photorealistic 3D Kerr Black Hole simulation created in **Blender 4.x / 5.x** using **Geometry Nodes**, non-destructive procedural shader networks, and custom Python automation scripts.

Inspired by **Interstellar (2014)**, **NASA Black Hole Visualizations**, and **Event Horizon Telescope (EHT)** observational astrophysics.

---

![Cinematic Kerr Black Hole Simulation Preview](kerr_black_hole_preview.png)

---

## 🚀 Key Simulation Features

- 🕳️ **Pure Void Event Horizon**: A mathematically spherical photon absorber with zero diffuse, specular, reflection, or transmission—appearing as an absolute absence of light.
- ⚡ **Razor-Sharp Photon Ring**: An ultra-thin photon sphere ($\sim 1\%$ of Event Horizon radius) with white-hot emission core, subtle cyan/blue halo edge, and procedural micro-fluctuations.
- 🔥 **Rotating Thermal Accretion Disk**: Procedural plasma disk featuring differential Keplerian velocity ($\omega \propto r^{-1.5}$), volumetric Z-axis disk thickness, curl turbulence, and multi-stage thermal radial gradient (White-Hot Plasma $\rightarrow$ Golden Amber $\rightarrow$ Fiery Orange $\rightarrow$ Deep Crimson Red).
- 🪐 **Relativistic Gravitational Lensing**: Refraction shell simulating Einstein ring distortion—warping rays passing behind the Event Horizon and bending the accretion disk image over the top and bottom of the event horizon.
- ✨ **Plasma Particle Systems**: Procedural point instance emitter distributing 250,000+ glowing plasma particles orbiting and spiraling inward toward the Innermost Stable Circular Orbit (ISCO).
- 🛠️ **100% Non-Destructive Workflow**: Completely procedural scene generated programmatically via Python and editable through Blender Geometry Nodes and Shader Nodes.

---

## 🏛️ Scene Hierarchy & Organization

All assets are organized into dedicated, named collections without non-simulation clutter:

```
Kerr_Black_Hole_Simulation (Master Collection)
├── 01_Event_Horizon
│   └── Event_Horizon_Sphere        (Mesh + M_Event_Horizon_Absorber)
├── 02_Photon_Ring
│   └── Photon_Ring_Mesh           (Mesh + M_Photon_Ring_Emission)
├── 03_Accretion_Disk
│   └── Accretion_Disk_Mesh        (Grid + GN_Accretion_Disk_Generator + M_Accretion_Disk_Plasma)
├── 04_Plasma_Particles
│   └── Plasma_Particle_Emitter    (Grid + GN_Plasma_Particles_Simulation + M_Plasma_Particle_Fire)
└── 05_Gravitational_Lensing
    └── Gravitational_Lensing_Sphere (Sphere + M_Gravitational_Lensing_Shader)
```

---

## 🔬 Technical & Physics Implementation

| Component | Technical Details & Physics Parameters | Shader / Geometry Node Setup |
| :--- | :--- | :--- |
| **Event Horizon** | Radius $R_{eh} = 2.0\text{ m}$. Absolute absorber of direct and indirect light. | `M_Event_Horizon_Absorber`: Principled BSDF with Base Color `(0,0,0,1)`, Roughness `0.0`, Specular `0.0`, Metallic `0.0`, Emission `0.0`. |
| **Photon Ring** | Thin cylindrical shell at $R_{pr} \approx 2.03\text{ m}$ (thickness $\approx 1\%$ of $R_{eh}$). | `M_Photon_Ring_Emission`: 300.0 strength emission core, pure white center, cyan/blue edge halo, 4D procedural time-varying noise. |
| **Accretion Disk** | Subdivided radial grid ($250 \times 250$), inner ISCO cutoff $r_{in} = 2.4\text{ m}$, outer boundary $r_{out} = 14.0\text{ m}$. | `GN_Accretion_Disk_Generator`: SceneTime-driven differential velocity $\omega(r) = \frac{4.0}{r^{1.5}}$, volumetric Z-axis thickness displacement ($\sim 0.45\text{ m}$). |
| **Thermal Plasma** | Radial temperature attribute mapping ($1.0$ at ISCO to $0.0$ at outer edge) with multi-scale 3D curl noise. | `M_Accretion_Disk_Plasma`: Multi-ramp thermal blackbody emission mapping temperature and noise factor (Emission up to $120.0$). |
| **Gravitational Lensing** | Relativistic light bending shell surrounding the Event Horizon ($R = 4.5\text{ m}$). | `M_Gravitational_Lensing_Shader`: Cycles Refraction BSDF ($IOR = 1.38$) warping background and accretion disk light into Einstein rings. |
| **Plasma Particles** | 250,000+ procedural point instances distributed across the accretion disk volume. | `GN_Plasma_Particles_Simulation`: Instances icospheres with material `M_Plasma_Particle_Fire` driven by velocity and temperature. |

---

## 📁 Repository Sitemap & File Structure

- **`build_kerr_black_hole.py`**: Standalone Python automation script using the Blender `bpy` API to build all nodes, materials, geometry trees, objects, and collections procedurally.
- **`kerr_black_hole_simulation.blend`**: Primary Blender scene file containing the complete interactive 3D simulation.
- **`kerr_black_hole_simulation.mp4`**: Rendered HD 720p/1080p 30 FPS MP4 animation video.
- **`verify_simulation.py`**: Automated testing script to validate collection structure, material configurations, node trees, and perform verification rendering.
- **`render_simulation_video.py`**: Animation render configuration script for video export using FFmpeg and Cycles OpenImageDenoise.
- **`kerr_black_hole_preview.png`**: High-resolution Cycles rendered preview image.

---

## 🛠️ Installation & Usage Guide

### Prerequisites
- **Blender**: Version 4.0 or higher (Tested on Blender 5.2.0 LTS)
- **FFmpeg**: Required for MP4 video assembly (optional, installed via Homebrew or system package manager)
- **Python**: 3.10+ (Bundled inside Blender)

### 1. Rebuild Simulation Scene Programmatically
To generate the `.blend` file cleanly from source scripts using Blender CLI:

```bash
blender --background --python build_kerr_black_hole.py
```

### 2. Verify Scene & Run Test Render
To inspect and test-render the scene:

```bash
blender "kerr_black_hole_simulation.blend" --background --python verify_simulation.py
```

### 3. Open Interactive 3D Simulation in Blender GUI
To launch Blender and play the simulation interactively:

```bash
blender "kerr_black_hole_simulation.blend"
```

- Press **`Spacebar`** to play/pause the 300+ frame procedural differential rotation & particle animation.
- Press **`Shift + Z`** to toggle Viewport Shading to **Rendered (Cycles)** mode.

### 4. Render Animation Video to MP4
To render the animation into an MP4 video file:

```bash
blender "kerr_black_hole_simulation.blend" --background --python render_simulation_video.py -a
```

---

## 📐 Astrophysics & References

- **Kerr Metric Physics**: Simulates the frame-dragging effect and differential rotational speed of plasma around a spinning Kerr black hole.
- **ISCO Radius**: Innermost Stable Circular Orbit set at $r_{ISCO} = 2.4\text{ m}$ relative to event horizon radius $R_{eh} = 2.0\text{ m}$.
- **Photon Sphere & Ring**: Extremely narrow photon orbit located at $R \approx 1.015 \times R_{eh}$.
- **Gravitational Lensing**: Inspired by James Johnston & Kip Thorne's equations for the movie *Interstellar* (2014) and NASA's Goddard Space Flight Center visualizations.

---

## 📜 License

This project is open-source and available under the [MIT License](LICENSE).
