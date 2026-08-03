import * as THREE from 'three';

/**
 * 40-Second IMAX Floating Camera Choreography - Framing Gargantua Edge-On
 */
export class CameraSequence {
  constructor(camera) {
    this.camera = camera;
    this.duration = 40.0;
    this.currentTime = 0;
    this.isAutoMode = true;

    // 40s Timeline Keyframes: [TimeRatio in 0..1, CameraPos, TargetPos]
    this.keyframes = [
      // 0s (0.00): Iconic Edge-On Framing (Exact Interstellar Gargantua View)
      { time: 0.00, pos: new THREE.Vector3(0.0, 2.2, 14.5), target: new THREE.Vector3(0.0, 0.0, 0.0) },
      // 8s (0.20): Slow Push Approach toward the accretion disk
      { time: 0.20, pos: new THREE.Vector3(2.5, 3.5, 11.5), target: new THREE.Vector3(0.0, 0.0, 0.0) },
      // 18s (0.45): Orbiting below the disk, tilting upward to reveal full photon ring
      { time: 0.45, pos: new THREE.Vector3(12.0, -3.2, 8.5), target: new THREE.Vector3(0.0, 0.4, 0.0) },
      // 30s (0.75): Sweeping behind the hole, revealing distorted background galaxy
      { time: 0.75, pos: new THREE.Vector3(-11.0, 2.0, -9.5), target: new THREE.Vector3(0.0, -0.2, 0.0) },
      // 36s (0.90): Close flyby skimming past accretion disk plasma edge
      { time: 0.90, pos: new THREE.Vector3(-5.0, 1.2, 6.5), target: new THREE.Vector3(0.5, 0.1, -0.5) },
      // 40s (1.00): Transitioning seamlessly back to Iconic Gargantua Hero Frame
      { time: 1.00, pos: new THREE.Vector3(0.0, 2.2, 14.5), target: new THREE.Vector3(0.0, 0.0, 0.0) }
    ];

    const posPoints = this.keyframes.map(k => k.pos);
    this.posSpline = new THREE.CatmullRomCurve3(posPoints, true, 'catmullrom', 0.5);

    const targetPoints = this.keyframes.map(k => k.target);
    this.targetSpline = new THREE.CatmullRomCurve3(targetPoints, true, 'catmullrom', 0.5);
  }

  update(deltaTime) {
    if (!this.isAutoMode) return;

    this.currentTime = (this.currentTime + deltaTime) % this.duration;
    const progress = this.currentTime / this.duration;

    const currentPos = this.posSpline.getPointAt(progress);
    const currentTarget = this.targetSpline.getPointAt(progress);

    // Micro camera breathing / floating
    const microFloating = new THREE.Vector3(
      Math.sin(this.currentTime * 0.5) * 0.04,
      Math.cos(this.currentTime * 0.35) * 0.03,
      Math.sin(this.currentTime * 0.7) * 0.02
    );

    this.camera.position.copy(currentPos).add(microFloating);
    this.camera.lookAt(currentTarget);
  }

  setMode(auto) {
    this.isAutoMode = auto;
  }

  resetTimeline() {
    this.currentTime = 0;
  }
}
