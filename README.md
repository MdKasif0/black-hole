<div align="center">

# 🌌 Kerr Black Hole Simulation

**Ultra-Realistic Procedural Black Hole Simulation in Blender**

[![Blender](https://img.shields.io/badge/Blender-4.x%20%7C%205.x-orange.svg?style=for-the-badge&logo=blender)](https://www.blender.org/)
[![Cycles](https://img.shields.io/badge/Engine-Cycles-blue.svg?style=for-the-badge)](https://www.blender.org/)
[![Geometry Nodes](https://img.shields.io/badge/Procedural-Geometry%20Nodes-green.svg?style=for-the-badge)](https://docs.blender.org/)
[![License](https://img.shields.io/badge/License-MIT-purple.svg?style=for-the-badge)](LICENSE)

<br/>

![Kerr Black Hole Simulation Preview](kerr_black_hole_preview.png)

<p align="center">
  <i>Inspired by Interstellar (2014) and NASA astrophysics visualizations.</i>
</p>

</div>

---

## ⚡ Overview

A non-destructive, scientifically inspired 3D simulation of a rotating **Kerr Black Hole** built procedurally in Blender using Geometry Nodes, Cycles shaders, and Python automation.

### 🌟 Key Highlights

* 🕳️ **Pure Void Event Horizon** — Absolute zero-reflection photon absorber.
* 💫 **Razor-Sharp Photon Ring** — Ultra-thin emission sphere with cyan edge halo.
* 🔥 **Accretion Disk & Turbulence** — Differential Keplerian rotation ($\omega \propto r^{-1.5}$) with multi-stage thermal gradient (*White-Hot $\rightarrow$ Golden Amber $\rightarrow$ Crimson Red*).
* 🪐 **Gravitational Lensing** — Relativistic Einstein ring distortion warping light around the event horizon.
* ✨ **Plasma Particle System** — 250,000+ procedural point instances with orbital drift.

---

## 🛠️ Quick Start

### 1. Build Scene from Python Source
```bash
blender --background --python build_kerr_black_hole.py
```

### 2. Launch Interactive 3D View in Blender
```bash
blender kerr_black_hole_simulation.blend
```
> Press **`Spacebar`** to play procedural animation. Press **`Shift + Z`** for Cycles rendered view.

### 3. Render MP4 Video Animation
```bash
blender "kerr_black_hole_simulation.blend" --background --python render_simulation_video.py -a
```

---

## 📁 Key Deliverables

| File | Description |
| :--- | :--- |
| 🎬 **`kerr_black_hole_simulation.mp4`** | Rendered HD animation video (H.264 / 30 FPS). |
| 🎨 **`kerr_black_hole_simulation.blend`** | Main interactive 3D Blender project file. |
| 📜 **`build_kerr_black_hole.py`** | Procedural Python generator script. |
| 🖼️ **`kerr_black_hole_preview.png`** | High-resolution Cycles rendered preview image. |

---

<div align="center">
  <sub>Built with Blender Geometry Nodes & Cycles • Licensed under MIT</sub>
</div>
