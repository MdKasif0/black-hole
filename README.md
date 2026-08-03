# 🕳️ Interstellar Kerr Black Hole Simulation (4K WebGL)

A high-fidelity, cinematic, scientifically inspired **Kerr Black Hole simulation** running entirely in the browser using HTML5, WebGL2, Three.js, and custom GLSL raymarching shaders.

Inspired by General Relativity and Kip Thorne's astrophysics visual calculations for *Interstellar*, this engine renders real-time gravitational light bending, accretion disk plasma with differential Keplerian rotation, razor-sharp photon rings, relativistic Doppler beaming, and cinematic film post-processing.

![Black Hole Simulation](https://raw.githubusercontent.com/MdKasif0/black-hole/main/preview.png)

---

## ✨ Features

- **GLSL Geodesic Raymarching Shader**: Real-time General Relativity approximation computing curved light trajectories around the event horizon.
- **Top & Bottom Halo Arch Lensing**: Light from the far side of the accretion disk is bent over the top and under the bottom of the black hole, reproducing the iconic Gargantua halo arches.
- **Accretion Disk Plasma & Striae**: Multi-octave 3D simplex noise with fine concentric ring threads and Keplerian differential rotation ($v \propto r^{-0.5}$).
- **Strong Relativistic Doppler Beaming**: Relativistic velocity boost ($\delta^{3.4}$) brightens the approaching side of the disk while dimming and red-shifting the receding side.
- **Razor-Thin Photon Ring**: High-intensity sharp white circle at $1.5 R_s$ with high-frequency micro-flicker.
- **40-Second IMAX Camera Choreography**: Eased Catmull-Rom spline path (Reveal $\rightarrow$ Approach $\rightarrow$ Below Disk Orbit $\rightarrow$ Behind Hole Galaxy Warp $\rightarrow$ Hero Frame) looping seamlessly.
- **Cinematic Film Pipeline**: ACES Filmic Tone Mapping, selective warm bloom, subtle film grain, optical chromatic aberration, soft vignette, and dynamic auto-exposure.
- **Translucent Glassmorphic UI**: Floating control panel with sliders (Radius, Speed, Lensing, Exposure, Bloom) and auto-hide timer (fades out after 3s of idle mouse).
- **Procedural Deep Space Web Audio**: Synthesized space drone, low-frequency sub-bass rumble, and plasma resonances generated via Web Audio API.

---

## 🛠️ Tech Stack

- **Core**: HTML5, CSS3, ES6 JavaScript
- **Graphics Engine**: [Three.js](https://threejs.org/) (WebGL2 Renderer)
- **Shaders**: GLSL (Raymarching, Geodesic Integration, FBM Noise)
- **Audio Engine**: Web Audio API
- **Build System**: [Vite](https://vitejs.dev/)

---

## 🚀 Quick Start

### Prerequisites

- Node.js (v18+)
- npm or yarn

### Installation & Running Locally

```bash
# Clone the repository
git clone https://github.com/MdKasif0/black-hole.git
cd black-hole

# Install dependencies
npm install

# Start local dev server
npm run dev
```

Open your browser at `http://localhost:5173`.

### Production Build

```bash
npm run build
```

---

## 🎮 Controls

- **Black Hole Radius**: Change Schwarzschild radius ($R_s = 2, 3, 5, 8$).
- **Disk Speed**: Adjust accretion disk rotation rate.
- **Lensing Strength**: Scale gravitational light bending curvature.
- **Exposure / Bloom**: Fine-tune film brightness and plasma glow.
- **Camera Mode**: Toggle between 40s Automatic IMAX Track and Manual `OrbitControls`.
- **UI Toggle**: Press `H` or click the eye icon to show/hide UI.

---

## 📜 License

MIT License. Created for high-fidelity 4K space visualizations.
