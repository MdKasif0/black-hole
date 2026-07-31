# Apple / Hollywood IMAX Cinematic Camera Rig & Timeline Blueprint

> **Production**: Procedural Kerr Black Hole Sequence  
> **Role**: Lead Cinematic Director & Hollywood VFX Cinematographer  
> **Aesthetic Standard**: Apple WWDC Openers / *Interstellar* / *Dune* / *Blade Runner 2049* / IMAX 70mm  
> **Scope**: Camera Rig, Timeline, Keyframes, Constraints, Camera Animation (*Simulation, Shaders, & Particles Untouched*)

---

## 1. Camera Rig Architecture

```
[Cam_Focus_Target] (Origin 0,0,0 - Kerr Singularity Centroid)
       ▲
       │ Damped Track Constraint (Influence: 0.95, Track: -Z, Up: +Y)
       │
[Camera_IMAX_Master] (Physical Full-Frame Camera: 36.0mm × 24.0mm)
       │
       ├── Parent: [Cam_Noise_Gimbal] (Subtle Procedural F-Curve Noise)
       │                 │
       │                 └── Parent: [Cam_Dolly_Base] (Translation Controller: X, Y, Z Dolly)
       │                                   │
       └───────────────────────────────────└── Parent: [Cam_Master_Pivot] (Rotational Orbit Controller: Yaw, Pitch, Roll)
```

### Physical Sensor & Optics Specification
- **Sensor Format**: Full Frame (36.0mm × 24.0mm, 3:2 Gate / 1.78:1 IMAX Aspect Ratio)
- **Clipping Planes**: Near: `0.1m` | Far: `20,000.0m` (Unlimited Deep-Space Radius)
- **Focus System**: Dynamic Object-Locked Distance to `Cam_Focus_Target`
- **Aperture & DOF**: Realistic physical depth-of-field with f-stop modulation (`f/2.0` to `f/5.6`)
- **Lens Breathing**: Sub-millimeter sinusoidal focal length oscillation ($\pm 0.25\text{mm}$) simulating anamorphic focus pulls

---

## 2. Master Shot Timeline Breakdown

*Timeline Base Rate: **24.0 FPS** | Total Duration: **16.0 Seconds** (Frames 1 – 384)*

| Shot | Name | Frame Range | Duration | Lens | Aperture | Movement & Composition |
|---|---|---|---|---|---|---|
| **SHOT 1** | **The Threshold** | `1` – `48` | `2.0s` | **35mm** | `f/4.0` | Ultra-slow axial push forward into absolute darkness. Distant starfield parallax. |
| **SHOT 2** | **The Horizon Reveal** | `49` – `120` | `3.0s` | **50mm** | `f/2.8` | Slow lateral dolly reveal. Accretion disk silhouette enters lower third. |
| **SHOT 3** | **Gravitational Orbit** | `121` – `216` | `4.0s` | **85mm** | `f/4.0` | Smooth equatorial arc around event horizon. Damped tracking lag. |
| **SHOT 4** | **Photon Ring Abstraction** | `217` – `288` | `3.0s` | **135mm** | `f/2.0` | Macro close-up on photon ring caustic curvature. High-speed plasma defocus. |
| **SHOT 5** | **The Eternal Singularity** | `289` – `384` | `4.0s` | **50mm** | `f/5.6` | Centered IMAX wallpaper hero shot. Dead-center symmetry, massive negative space. |

---

## 3. Keyframe Data & Curve Specifications

### SHOT 1: The Threshold (Frames 1 – 48)
* **Lens**: `35.0mm` (Wide IMAX field of view)
* **Aperture**: `f/4.0`
* **Pivot Rotation**: $\text{Pitch} = 2.0^\circ$, $\text{Yaw} = 0.0^\circ$, $\text{Roll} = 0.0^\circ$
* **Dolly Base Location**:
  * Frame 1: `(0.0m, -180.0m, 15.0m)` — *Easing: Bezier Auto-Handle*
  * Frame 48: `(0.0m, -165.0m, 12.0m)` — *Easing: Smooth Linear Vector*

### SHOT 2: The Horizon Reveal (Frames 49 – 120)
* **Lens**: `50.0mm` (Natural Human Eye Scale)
* **Aperture**: `f/2.8`
* **Pivot Rotation**:
  * Frame 49: $\text{Pitch} = 5.0^\circ$, $\text{Yaw} = -10.0^\circ$
  * Frame 120: $\text{Pitch} = 6.2^\circ$, $\text{Yaw} = -3.5^\circ$
* **Dolly Base Location**:
  * Frame 49: `(15.0m, -140.0m, 8.0m)`
  * Frame 120: `(25.0m, -120.0m, 4.0m)`

### SHOT 3: Gravitational Orbit (Frames 121 – 216)
* **Lens**: `85.0mm` (Cinematic Portrait Telephoto)
* **Aperture**: `f/4.0`
* **Pivot Rotation**:
  * Frame 121: $\text{Pitch} = 8.0^\circ$, $\text{Yaw} = -15.0^\circ$
  * Frame 216: $\text{Pitch} = 12.0^\circ$, $\text{Yaw} = 35.0^\circ$ — *Smooth Orbital Curve*
* **Dolly Base Location**:
  * Frame 121: `(0.0m, -95.0m, 0.0m)`
  * Frame 216: `(0.0m, -90.0m, 0.0m)`

### SHOT 4: Photon Ring Abstraction (Frames 217 – 288)
* **Lens**: `135.0mm` (Extreme Telephoto Close-Up)
* **Aperture**: `f/2.0` (Shallow DOF Depth)
* **Pivot Rotation**:
  * Frame 217: $\text{Pitch} = -3.0^\circ$, $\text{Yaw} = 45.0^\circ$
  * Frame 288: $\text{Pitch} = -1.5^\circ$, $\text{Yaw} = 48.0^\circ$
* **Dolly Base Location**:
  * Frame 217: `(-12.0m, -42.0m, 3.5m)`
  * Frame 288: `(-14.5m, -39.0m, 2.8m)`

### SHOT 5: The Eternal Singularity (Frames 289 – 384)
* **Lens**: `50.0mm` (Hero Wallpaper Standard)
* **Aperture**: `f/5.6` (Deep Razor-Sharp Focus)
* **Pivot Rotation**: `(0.0°, 0.0°, 0.0°)` — *Dead-Center Symmetry*
* **Dolly Base Location**:
  * Frame 289: `(0.0m, -110.0m, 0.0m)`
  * Frame 384: `(0.0m, -114.0m, 0.0m)` — *Ultra-slow 4m Drift*

---

## 4. Constraints Hierarchy & Tracking Mechanics

### Damped Track Constraint (`Cam_Damped_Track`)
- **Target**: `Cam_Focus_Target` (Coordinates: `0, 0, 0`)
- **Track Axis**: `-Z` (Camera Lens Axis)
- **Up Axis**: `+Y` (Sensor Normal Vector)
- **Influence**: `0.95` (5% Fluid Lag for heavy IMAX camera inertia)

### Micro Handheld Procedural Noise (`Cam_Noise_Gimbal`)
- **F-Curve Noise Modifiers**: Applied on `Cam_Noise_Gimbal` pitch/yaw rotation channels and local translation.
  - **Frequency / Scale**: `28.0` frames (Ultra-slow organic breath)
  - **Rotation Amplitude**: `0.015 rad` ($\approx 0.85^\circ$)
  - **Location Amplitude**: `0.03m` (3cm micro-sway)
  - **Phase Offset**: `100.0` per axis channel (prevents repetitive mechanical drift)
