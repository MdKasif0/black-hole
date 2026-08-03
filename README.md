# Gargantua — Real-Time Interstellar Relativistic Black Hole Simulation

A production-quality, real-time browser WebGL simulation of a rotating Kerr black hole with a glowing relativistic accretion disk, heavily inspired by the iconic visuals of *Interstellar* ("Gargantua"). Engineered from the ground up as an interactive cinematic IMAX VFX visualization suitable for 60 FPS screen recording with zero UI clutter, floating-point HDR coloring, volumetric plasma turbulence, and Einstein gravitational raymarching lensing.

## Features

- **Relativistic Spacetime Raymarching**: Custom high-precision GLSL raymarching engine implementing numerical photon trajectory curving through Kerr spacetime, replicating Interstellar's signature upper and lower mirrored light loops with zero discontinuities or banding.
- **Volumetric Turbulent Accretion Disk**: Prototyped with multi-frequency radial bands and 5-octave domain-warped fractional Brownian motion (fBm) noise to generate thousands of non-repeating moving plasma streaks, hot pockets, and feathery fiery wisps.
- **Relativistic Doppler Beaming**: Incorporates asymmetrical light amplification ($I \propto \delta^{3.8}$) and frequency color shifting, causing plasma advancing toward the camera to explode in blinding incandescent white and warm ivory gold while receding arms soften into fiery burnt-orange tails.
- **Infinite Singularity & Razor-Sharp Photon Ring**: A mathematically perfect, textureless black absorbing event horizon surrounded by an intensely luminous Einstein photon ring resting within an inner vacuum shadow gap.
- **IMAX Scale & Telephoto Framing**: Configured with a 22-degree cinematic lens and imperceptible, micro-stabilized optical rig drift to evoke an unimaginable scale against deep black space.
- **Filmic Post-Processing Suite**: Leverages Three.js floating-point HDR framebuffers (`HalfFloatType`) with tuned Unreal Bloom, enhanced ACES Filmic tone mapping, optical diffusion, micro 35mm film grain, and subtle chromatic aberration.
- **Screen Recording Ready**: Zero UI controls, zero logos or text overlays, and automatic mouse cursor hiding after 1.5 seconds of inactivity.

## Tech Stack
- **Core**: Vanilla HTML5, CSS3, ES6+ JavaScript
- **3D Engine**: [Three.js](https://threejs.org/) + EffectComposer
- **Shaders**: High-precision Custom GLSL Fragment/Vertex Shaders
- **Bundler**: [Vite](https://vitejs.dev/)

## Getting Started

### Installation
```bash
# Clone the repository
git clone https://github.com/MdKasif0/black-hole.git
cd black-hole

# Install dependencies
npm install
```

### Development Server
```bash
npm run dev
```
Open `http://localhost:5173/` in your web browser. Switch to Full Screen (`F11` or `Cmd+Ctrl+F`) for optimal cinematic playback and screen capture.

### Production Build
```bash
npm run build
```
Creates an optimized zero-error static distribution bundle in `dist/`.

## License
MIT
