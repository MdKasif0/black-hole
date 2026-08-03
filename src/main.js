import * as THREE from 'three';
import { OrbitControls } from 'three/examples/jsm/controls/OrbitControls.js';
import { vertexShader, fragmentShader } from './shaders/blackHoleShader.js';
import { StarfieldManager } from './components/Starfield.js';
import { CameraSequence } from './components/CameraSequence.js';
import { PostProcessingManager } from './components/PostProcessing.js';
import { AudioEngine } from './components/AudioEngine.js';
import { UIOverlay } from './components/UIOverlay.js';

class BlackHoleApp {
  constructor() {
    this.canvas = document.getElementById('webgl-canvas');
    this.isPaused = false;
    this.time = 0;
    this.clock = new THREE.Clock();

    this.initRenderer();
    this.initScene();
    this.initStarfield();
    this.initBlackHoleMesh();
    this.initCameraAndControls();
    this.initPostProcessing();
    this.initAudio();
    this.initUI();
    this.addEventListeners();

    this.animate();
  }

  initRenderer() {
    this.renderer = new THREE.WebGLRenderer({
      canvas: this.canvas,
      antialias: true,
      powerPreference: 'high-performance',
      precision: 'highp'
    });

    this.renderer.setSize(window.innerWidth, window.innerHeight);
    this.renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2.0)); // 4K crisp rendering
    this.renderer.toneMapping = THREE.ACESFilmicToneMapping;
    this.renderer.toneMappingExposure = 1.0;
    this.renderer.outputColorSpace = THREE.SRGBColorSpace;
  }

  initScene() {
    this.scene = new THREE.Scene();
    this.camera = new THREE.PerspectiveCamera(
      55,
      window.innerWidth / window.innerHeight,
      0.1,
      1000
    );
    this.camera.position.set(0, 12, 38);
  }

  initStarfield() {
    this.starfieldManager = new StarfieldManager(this.renderer);
    this.scene.add(this.starfieldManager.dustMesh);
  }

  initBlackHoleMesh() {
    // Fullscreen quad in front of camera to execute raymarching shader
    const geometry = new THREE.PlaneGeometry(2, 2);

    this.blackHoleUniforms = {
      uCameraPos: { value: new THREE.Vector3() },
      uTime: { value: 0 },
      uRadius: { value: 3.0 },
      uDiskSpeed: { value: 1.0 },
      uLensingStrength: { value: 1.0 },
      uExposure: { value: 1.0 },
      uStarfieldMap: { value: this.starfieldManager.getTexture() },
      uInverseProjectionMatrix: { value: new THREE.Matrix4() },
      uInverseViewMatrix: { value: new THREE.Matrix4() }
    };

    const material = new THREE.ShaderMaterial({
      vertexShader,
      fragmentShader,
      uniforms: this.blackHoleUniforms,
      depthWrite: false,
      depthTest: false
    });

    this.blackHoleQuad = new THREE.Mesh(geometry, material);
    this.scene.add(this.blackHoleQuad);
  }

  initCameraAndControls() {
    this.cameraSequence = new CameraSequence(this.camera);

    this.orbitControls = new OrbitControls(this.camera, this.canvas);
    this.orbitControls.enableDamping = true;
    this.orbitControls.dampingFactor = 0.04;
    this.orbitControls.maxDistance = 80;
    this.orbitControls.minDistance = 4;
    this.orbitControls.enabled = false; // Starts in Cinematic Auto mode
  }

  initPostProcessing() {
    this.postProcessing = new PostProcessingManager(
      this.renderer,
      this.scene,
      this.camera
    );
  }

  initAudio() {
    this.audioEngine = new AudioEngine();
  }

  initUI() {
    this.ui = new UIOverlay({
      onRadiusChange: (val) => {
        this.blackHoleUniforms.uRadius.value = val;
      },
      onSpeedChange: (val) => {
        this.blackHoleUniforms.uDiskSpeed.value = val;
      },
      onLensingChange: (val) => {
        this.blackHoleUniforms.uLensingStrength.value = val;
      },
      onExposureChange: (val) => {
        this.blackHoleUniforms.uExposure.value = val;
      },
      onBloomChange: (val) => {
        this.postProcessing.setBloomStrength(val);
      },
      onPauseToggle: (paused) => {
        this.isPaused = paused;
      },
      onCamToggle: (isAuto) => {
        this.cameraSequence.setMode(isAuto);
        this.orbitControls.enabled = !isAuto;
      },
      onAudioToggle: () => {
        return this.audioEngine.toggleSound();
      }
    });
  }

  addEventListeners() {
    window.addEventListener('resize', () => {
      const width = window.innerWidth;
      const height = window.innerHeight;

      this.camera.aspect = width / height;
      this.camera.updateProjectionMatrix();

      this.renderer.setSize(width, height);
      this.postProcessing.setSize(width, height);
    });
  }

  animate() {
    requestAnimationFrame(() => this.animate());

    const delta = this.clock.getDelta();

    if (!this.isPaused) {
      this.time += delta;
      this.blackHoleUniforms.uTime.value = this.time;
      this.starfieldManager.update(this.time);
    }

    // Update Camera position
    if (this.cameraSequence.isAutoMode) {
      if (!this.isPaused) {
        this.cameraSequence.update(delta);
      }
    } else {
      this.orbitControls.update();
    }

    // Pass inverse camera matrices and position to GLSL shader
    this.camera.updateMatrixWorld();
    this.camera.matrixWorldInverse.copy(this.camera.matrixWorld).invert();

    this.blackHoleUniforms.uCameraPos.value.copy(this.camera.position);
    this.blackHoleUniforms.uInverseProjectionMatrix.value.copy(this.camera.projectionMatrixInverse);
    this.blackHoleUniforms.uInverseViewMatrix.value.copy(this.camera.matrixWorld);

    // Audio modulation
    const distToOrigin = this.camera.position.length();
    this.audioEngine.update(distToOrigin);

    // Render using Postprocessing pipeline
    this.postProcessing.render(this.time);
  }
}

// Instantiate application when DOM is ready
window.addEventListener('DOMContentLoaded', () => {
  new BlackHoleApp();
});
