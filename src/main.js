import * as THREE from 'three';
import { BlackHole } from './scene/BlackHole.js';
import { CameraController } from './scene/CameraController.js';
import { PostProcessing } from './scene/PostProcessing.js';

class Application {
  constructor() {
    this.container = document.getElementById('canvas-container');
    this.width = window.innerWidth;
    this.height = window.innerHeight;

    this.clock = new THREE.Clock();
    
    // Initialize high-precision GPU WebGL Renderer
    this.renderer = new THREE.WebGLRenderer({ 
      antialias: true, 
      alpha: false,
      powerPreference: "high-performance",
      stencil: false
    });
    
    // Dynamic resolution scaling for crisp 4K capable rendering
    const dpr = Math.min(window.devicePixelRatio || 1, 2.0);
    this.renderer.setPixelRatio(dpr);
    this.renderer.setSize(this.width, this.height);
    this.renderer.outputColorSpace = THREE.SRGBColorSpace;
    this.container.appendChild(this.renderer.domElement);

    // Create minimalistic pure space Three.js Scene
    this.scene = new THREE.Scene();

    // Setup cinematic telephoto camera framing
    this.cameraController = new CameraController(this.width / this.height);
    const camera = this.cameraController.getCamera();

    // Initialize Gravitational Raymarching Black Hole quad
    const renderWidth = this.width * dpr;
    const renderHeight = this.height * dpr;
    this.blackHole = new BlackHole(renderWidth, renderHeight);
    this.scene.add(this.blackHole.getObject());

    // Configure HDR filmic post-processing stack
    this.postProcessing = new PostProcessing(this.renderer, this.scene, camera);

    // Event Listeners
    window.addEventListener('resize', this.onWindowResize.bind(this), false);
    
    // Auto-hide cursor enforcement for pristine screen recording on Twitter/X
    this.setupCursorAutohide();

    // Start 60 FPS animation loop
    this.animate();
  }

  setupCursorAutohide() {
    let cursorTimeout = null;
    window.addEventListener('mousemove', () => {
      document.body.style.cursor = 'default';
      if (cursorTimeout) clearTimeout(cursorTimeout);
      cursorTimeout = setTimeout(() => {
        document.body.style.cursor = 'none';
      }, 1500);
    });
  }

  onWindowResize() {
    this.width = window.innerWidth;
    this.height = window.innerHeight;
    const dpr = Math.min(window.devicePixelRatio || 1, 2.0);
    const renderWidth = this.width * dpr;
    const renderHeight = this.height * dpr;

    this.renderer.setSize(this.width, this.height);
    this.cameraController.setAspect(this.width / this.height);
    this.blackHole.setSize(renderWidth, renderHeight);
    this.postProcessing.setSize(this.width, this.height);
  }

  animate() {
    requestAnimationFrame(this.animate.bind(this));

    const time = this.clock.getElapsedTime();

    // Update cinematic camera drift & telephoto stabilization
    this.cameraController.update(time);

    // Update relativistic black hole raymarching shader uniforms
    this.blackHole.update(time, this.cameraController.getCamera());

    // Update filmic post-processing grain animation & render frame
    this.postProcessing.update(time);
    this.postProcessing.render();
  }
}

// Initialize Application instantly on DOM load
window.addEventListener('DOMContentLoaded', () => {
  new Application();
});
