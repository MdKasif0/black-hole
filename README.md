<div align="center">
  <h1>Gargantua — Interstellar Relativistic Black Hole Simulation</h1>
  <p><strong>An ultra-realistic, real-time WebGL cinematic visualization of a rotating Kerr black hole with a volumetric accretion disk.</strong></p>
  <h3>🌐 <a href="https://black-hole-web.netlify.app/" target="_blank">Experience Live Interactive 60 FPS Demo</a> 🌐</h3>
  <p>
    <a href="https://black-hole-web.netlify.app/" target="_blank"><img src="https://img.shields.io/badge/Live%20Demo-Netlify-00AD9F?style=for-the-badge&logo=netlify&logoColor=white" alt="Live Demo on Netlify" /></a>
    <img src="https://img.shields.io/badge/Three.js-WebGL2-black?style=for-the-badge&logo=three.js&logoColor=white" alt="Three.js" />
    <img src="https://img.shields.io/badge/GLSL-Raymarching-blue?style=for-the-badge&logo=opengl&logoColor=white" alt="GLSL Raymarching" />
    <img src="https://img.shields.io/badge/Vite-5.x-646CFF?style=for-the-badge&logo=vite&logoColor=white" alt="Vite" />
    <img src="https://img.shields.io/badge/FPS-Locked%2060-success?style=for-the-badge" alt="60 FPS" />
    <img src="https://img.shields.io/badge/License-MIT-green?style=for-the-badge" alt="MIT License" />
  </p>
  <br />
  <a href="https://black-hole-web.netlify.app/" target="_blank">
    <img src="screenshot.png" alt="Gargantua — Interstellar Real-Time WebGL Black Hole Simulation" width="100%" style="border-radius: 8px;" />
  </a>
</div>

---

## Overview

**Gargantua** is a production-grade, browser-based physical simulation designed to recreate the awe-inspiring visual fidelity of the iconic black hole sequence in Hollywood's *Interstellar*. Built from the ground up without game-style shortcuts or pre-rendered textures, the application executes real-time numerical geodesic raymarching through curved spacetime at a locked **60 FPS**.

Engineered as a clean IMAX visual effects showpiece, the experience runs autonomously with zero UI clutter, zero debug overlay text, and automatic mouse cursor autohiding—making it immediately ready for high-definition 4K cinematic screen capture.

---

## Anatomy of the Simulation

The visual composition relies on mathematically rigorous astrophysics, differential orbital mechanics, and volumetric light transport:

### 1. Event Horizon ($r_s$) & Infinite Singularity
- **Absorbing Void:** The interior radius ($r < 1.0$) acts as an infinitely dense singularity. It is mathematically exact, absorbing 100% of incident photons ($0,0,0$) with absolutely no internal texture, noise, or gradients.
- **Razor-Sharp Rim:** The boundary separating spacetime from the void maintains crystalline, razor-sharp edge definition across all zoom levels.

### 2. The ISCO Vacuum Gap & Einstein Photon Ring ($r \approx 1.5 r_s$)
- **Innermost Stable Circular Orbit (ISCO):** Because orbital mechanical orbits become unstable near the event horizon, the glowing accretion disk terminates at inner radius $r_{in} = 2.15 r_s$, opening up a dramatic vacuum shadow gap around the singularity.
- **Einstein Photon Capture Sphere:** Nested delicately inside this dark shadow gap sits an intense, razor-thin luminous circle. At this critical impact parameter, light rays enter orbital loops around the black hole before escaping to the observer, accumulating dazzling white incandescent brilliance.

### 3. Relativistic Gravitational Lensing (Light Wrapping)
- **Spacetime Ray Curving:** Photons emitted by the back hemisphere of the accretion disk travel through severely curved spacetime along inverse-cube gravitational acceleration vectors.
- **Mirrored Arches:** Light from behind the singularity is gravitationally swept over the upper pole and reflected under the southern pole, producing Interstellar’s signature upper and lower mirrored circular plasma halos with seamless continuity and zero stair-step banding.

### 4. Relativistic Doppler Beaming ($I \propto \delta^{3.8}$)
- **Asymmetric Luminance:** Because plasma orbits at a significant fraction of the speed of light ($c$), relativistic frequency beaming dramatically alters perceived luminosity and thermal tint:
  - **Advancing Hemisphere (Right Side):** Compressed Doppler frequencies amplify intensity exponentially and blue-shift thermal coloration into blinding incandescent white and warm ivory gold.
  - **Receding Hemisphere (Left Side):** Attenuated redshift frequencies dim plasma intensity, revealing intricate feathery burnt-orange and deep copper wisps dissolving into deep space.

### 5. Volumetric Turbulent Accretion Disk
- **Concentric Fibrous Ring Tracks:** Multi-frequency radial harmonic waves produce distinct, concentric glowing grooves across the lensed arches.
- **Domain-Warped Turbulence:** Powered by 5-octave procedural fractional Brownian motion (fBm) combined with differential Keplerian angular rotation ($\omega \propto r^{-1.55}$). Inner rings spin rapidly while outer edges drag slowly, shearing glowing gas into thousands of non-repeating magnetic plasma filaments and chaotic hot vortices.

---

## Cinematic VFX & Post-Processing Stack

To achieve an uncompromised Hollywood IMAX aesthetic, the rendering pipeline combines high-precision GPU shader passes with floating-point High Dynamic Range (HDR) colorimetry:

* **IMAX Telephoto Compression:** A tight 22° perspective camera placed at monumental focal distance ($r = 42.0$) frames the 15-unit wide accretion disk with majestic negative black space.
* **Micro-Stabilized Optical Drift:** Replaces digital game camera movement with an almost imperceptible, multi-frequency telephoto tripod breathing drift ($< 2^\circ$).
* **Floating-Point HDR Buffer:** Renders directly to `HALF_FLOAT` textures to prevent highlight clipping before tone mapping.
* **Tuned Unreal Bloom:** Calibrated to diffuse soft atmospheric golden halos exclusively around white-hot inner plasma and the photon ring without muddying deepest shadows.
* **Filmic Finishing Suite ([filmic.frag](file:///Users/mdkasifuddin/Developer/Web/Black Hole/src/shaders/filmic.frag)):** Incorporates custom ACES Filmic HDR Tone Mapping, peripheral optical lens chromatic aberration, atmospheric light diffusion, deep organic vignetting, and animated 35mm micro film grain ($1.2\%$).

---

## Architecture & File Structure

```
.
├── index.html                  # Zero-UI viewport & SEO metadata
├── package.json                # Three.js & Vite configurations
├── vite.config.js              # Build & server routing
└── src/
    ├── main.js                 # 60 FPS animation loop, resolution scaling & cursor autohider
    ├── scene/
    │   ├── BlackHole.js        # Fullscreen raymarching quad material setup
    │   ├── CameraController.js # 22° telephoto compression & micro-stabilized drift
    │   └── PostProcessing.js   # HDR framebuffer, Unreal Bloom & filmic pass pipeline
    ├── shaders/
    │   ├── blackhole.vert      # NDC camera space unprojection vertex shader
    │   ├── blackhole.frag      # Relativistic Kerr raymarching & volumetric plasma disk
    │   ├── filmic.vert         # Post-processing vertex pass
    │   └── filmic.frag         # ACES grading, chromatic aberration & 35mm grain
    └── styles/
        └── style.css           # Pure black reset & cinematic canvas encapsulation
```

---

## Quick Start

### 1. Prerequisites
Ensure you have **Node.js** (v18+) and **npm** installed on your machine.

### 2. Installation & Run Locally
```bash
# Clone the repository
git clone https://github.com/MdKasif0/black-hole.git
cd black-hole

# Install dependencies
npm install

# Start real-time development server
npm run dev
```

Open **`http://localhost:5173/`** in your modern WebGL-enabled browser.

### Interactive 360° Camera Navigation
* **360° Orbital Rotation:** **Left-Click & Drag** (or **Touch & Swipe** on mobile) anywhere on the viewport to orbit smoothly around Gargantua in 360 degrees horizontally and vertically over the poles.
* **Cinematic Zoom:** Use your **Mouse Scroll Wheel** (or two-finger trackpad pinch) to smoothly zoom closer to the photon ring or pan out into panoramic deep space.
* **Inertia Dampening:** Release the mouse during a drag to let the IMAX camera glide cleanly to a stop with natural kinetic momentum.

> **Tip for Screen Capture:** Press `F11` (or `Cmd + Ctrl + F` on macOS) to enter Full Screen mode. Leave your mouse motionless for 1.5 seconds to autohide the cursor for pristine 60 FPS recording.

### 3. Production Build
To create a tree-shaked, production-ready bundle with dynamic asset hashing:
```bash
npm run build
```

---

## License

Distributed under the **MIT License**. See `LICENSE` for more information.
