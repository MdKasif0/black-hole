import * as THREE from 'three';

export class CameraController {
  constructor(aspect) {
    // 22-degree cinematic telephoto lens
    this.fov = 22;
    this.camera = new THREE.PerspectiveCamera(this.fov, aspect, 0.1, 1000);
    
    // --- Spherical Orbital Configuration ---
    // Initial distance 42.0 with ~7.4° vertical viewing incline (polar 0.129 radians)
    this.targetRadius = 42.0;
    this.radius = this.targetRadius;
    
    this.targetAzimuth = 0.0; // Horizontal 360° orbital angle (unbound for infinite loops)
    this.azimuth = this.targetAzimuth;
    
    this.targetPolar = 0.129; // Vertical incline over disk equator (positive = above, negative = below)
    this.polar = this.targetPolar;
    
    // Focal center target with micro-stabilized inertia
    this.target = new THREE.Vector3(0, -0.2, 0);
    this.actualTarget = new THREE.Vector3(0, -0.2, 0);
    
    // Interaction tracking state
    this.isDragging = false;
    this.previousPointer = { x: 0, y: 0 };
    this.dragSensitivity = 0.0045;
    this.zoomSensitivity = 0.035;
    
    // Damping factor for luxury IMAX cinematic inertia (lower = smoother glide)
    this.damping = 0.08;

    this.initEventListeners();
    this.updateCameraPosition(0);
  }

  initEventListeners() {
    // Set initial pointer feedback style
    document.body.style.cursor = 'grab';

    // Pointer Down (Mouse click or finger touch start)
    window.addEventListener('pointerdown', (e) => {
      // Ignore if clicking on external controls if any are added later
      if (e.target !== document.body && e.target.nodeName !== 'CANVAS') return;
      
      this.isDragging = true;
      this.previousPointer.x = e.clientX;
      this.previousPointer.y = e.clientY;
      document.body.style.cursor = 'grabbing';
    }, { passive: true });

    // Pointer Move (Mouse drag or touch swipe)
    window.addEventListener('pointermove', (e) => {
      if (!this.isDragging) return;
      
      const deltaX = e.clientX - this.previousPointer.x;
      const deltaY = e.clientY - this.previousPointer.y;
      
      this.previousPointer.x = e.clientX;
      this.previousPointer.y = e.clientY;
      
      // Update horizontal 360° orbital target angle
      this.targetAzimuth -= deltaX * this.dragSensitivity;
      
      // Update vertical tilt (clamped between North Pole and South Pole avoids flipping)
      this.targetPolar += deltaY * this.dragSensitivity;
      const maxPolar = Math.PI * 0.48; // ~86 degrees North/South extreme
      this.targetPolar = Math.max(-maxPolar, Math.min(maxPolar, this.targetPolar));
    }, { passive: true });

    // Pointer Up & Cancel (Release drag)
    const onPointerRelease = () => {
      if (this.isDragging) {
        this.isDragging = false;
        document.body.style.cursor = 'grab';
      }
    };
    window.addEventListener('pointerup', onPointerRelease, { passive: true });
    window.addEventListener('pointercancel', onPointerRelease, { passive: true });
    window.addEventListener('blur', onPointerRelease, { passive: true });

    // Smooth Scroll Wheel / Touchpad Two-Finger Pinch Zooming
    window.addEventListener('wheel', (e) => {
      // Normalize wheel direction across browsers & OS touchpads
      const delta = e.deltaY > 0 ? 1 : -1;
      const zoomAmount = Math.abs(e.deltaY) * 0.02 * delta;
      
      this.targetRadius += zoomAmount;
      // Clamp distance between close-up graze of photon sphere (16.0) and deep space vista (90.0)
      this.targetRadius = Math.max(16.0, Math.min(90.0, this.targetRadius));
    }, { passive: true });
  }

  update(time) {
    // --- Smooth Cinematic Inertia Dampening (Lerp) ---
    // Smoothly decelerates camera rotations and zooms into a velvety glide
    this.azimuth += (this.targetAzimuth - this.azimuth) * this.damping;
    this.polar += (this.targetPolar - this.polar) * this.damping;
    this.radius += (this.targetRadius - this.radius) * this.damping;

    this.updateCameraPosition(time);
  }

  updateCameraPosition(time) {
    // --- Micro-Stabilized Idle Breathing Layer ---
    // Even while navigating 360° around the black hole, apply a microscopic tripod drift
    const driftAzimuth = Math.sin(time * 0.04) * 0.006;
    const driftPolar = Math.sin(time * 0.05 + 1.0) * 0.005;
    const driftRadius = Math.sin(time * 0.03) * 0.08;
    
    const currentAz = this.azimuth + driftAzimuth;
    const currentPol = this.polar + driftPolar;
    const currentRad = this.radius + driftRadius;

    // Convert spherical coordinate system to Cartesian 3D space
    // Equator lies on y=0; polar represents latitude elevation above/below disk plane
    this.camera.position.x = Math.sin(currentAz) * Math.cos(currentPol) * currentRad;
    this.camera.position.y = Math.sin(currentPol) * currentRad;
    this.camera.position.z = Math.cos(currentAz) * Math.cos(currentPol) * currentRad;
    
    // Micro-stabilized focal target drift
    this.actualTarget.x = this.target.x + Math.sin(time * 0.06) * 0.012;
    this.actualTarget.y = this.target.y + Math.cos(time * 0.045) * 0.01;
    this.actualTarget.z = this.target.z + Math.sin(time * 0.05) * 0.012;

    this.camera.lookAt(this.actualTarget);
  }

  setAspect(aspect) {
    this.camera.aspect = aspect;
    this.camera.updateProjectionMatrix();
  }

  getCamera() {
    return this.camera;
  }
}
