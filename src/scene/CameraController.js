import * as THREE from 'three';

export class CameraController {
  constructor(aspect) {
    // 22-degree cinematic telephoto lens
    this.fov = 22;
    this.camera = new THREE.PerspectiveCamera(this.fov, aspect, 0.1, 1000);
    
    // Exact IMAX reference composition:
    // Increased radial distance to 42.0 (1.5x zoom out) with elevation 5.4.
    // This perfectly encapsulates the entire Gargantua structure within the screen boundaries,
    // surrounded by vast negative deep space exactly like the reference shot!
    this.baseRadius = 42.0;
    this.baseElevation = 5.4; 
    this.baseAngle = 0.0;
    
    // Target focus point with micro-stabilized inertia
    this.target = new THREE.Vector3(0, -0.2, 0);
    
    this.resetPosition();
  }

  resetPosition() {
    this.camera.position.set(
      Math.sin(this.baseAngle) * this.baseRadius,
      this.baseElevation,
      Math.cos(this.baseAngle) * this.baseRadius
    );
    this.camera.lookAt(this.target);
  }

  update(time) {
    // --- Ultra-Slow IMAX Cinematic Drift & Micro-Stabilization ---
    const orbitAngle = this.baseAngle + Math.sin(time * 0.04) * 0.008;
    const verticalDrift = this.baseElevation + Math.sin(time * 0.05 + 1.0) * 0.08 + Math.cos(time * 0.025) * 0.04;
    const distancePulse = this.baseRadius + Math.sin(time * 0.03) * 0.15;
    
    this.camera.position.x = Math.sin(orbitAngle) * distancePulse;
    this.camera.position.y = verticalDrift;
    this.camera.position.z = Math.cos(orbitAngle) * distancePulse;
    
    // Micro-stabilized focal target drift
    this.target.x = Math.sin(time * 0.06) * 0.015;
    this.target.y = -0.2 + Math.cos(time * 0.045) * 0.012;
    
    this.camera.lookAt(this.target);
  }

  setAspect(aspect) {
    this.camera.aspect = aspect;
    this.camera.updateProjectionMatrix();
  }

  getCamera() {
    return this.camera;
  }
}
