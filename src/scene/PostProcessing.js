import * as THREE from 'three';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { ShaderPass } from 'three/addons/postprocessing/ShaderPass.js';
import filmicVert from '../shaders/filmic.vert?raw';
import filmicFrag from '../shaders/filmic.frag?raw';

export class PostProcessing {
  constructor(renderer, scene, camera) {
    this.renderer = renderer;
    this.scene = scene;
    this.camera = camera;

    // --- High-Precision Floating-Point HDR Buffer ---
    const size = renderer.getSize(new THREE.Vector2());
    const renderTarget = new THREE.WebGLRenderTarget(size.x, size.y, {
      minFilter: THREE.LinearFilter,
      magFilter: THREE.LinearFilter,
      format: THREE.RGBAFormat,
      type: THREE.HalfFloatType,
      stencilBuffer: false,
      depthBuffer: true
    });

    this.composer = new EffectComposer(renderer, renderTarget);

    // Pass 1: Base Raymarched Black Hole Render
    this.renderPass = new RenderPass(scene, camera);
    this.composer.addPass(this.renderPass);

    // Pass 2: High Quality Gentle Bloom
    // Calibrated to produce that rich golden glow around the blinding white right side without muddying the deep void gap
    this.bloomPass = new UnrealBloomPass(
      new THREE.Vector2(size.x, size.y),
      0.42, // Strength: warm atmospheric light halo
      0.78, // Radius: wide organic light diffusion
      0.82  // Threshold: isolates blinding white plasma and Einstein photon ring
    );
    this.composer.addPass(this.bloomPass);

    // Pass 3: Filmic VFX Finishing (ACES Grading, Micro Grain, Chromatic Aberration, Vignette)
    const filmicShader = {
      uniforms: {
        tDiffuse: { value: null },
        uTime: { value: 0.0 },
        uResolution: { value: new THREE.Vector2(size.x, size.y) }
      },
      vertexShader: filmicVert,
      fragmentShader: filmicFrag
    };
    
    this.filmicPass = new ShaderPass(filmicShader);
    this.filmicPass.renderToScreen = true;
    this.composer.addPass(this.filmicPass);
  }

  update(time) {
    this.filmicPass.uniforms.uTime.value = time;
  }

  render() {
    this.composer.render();
  }

  setSize(width, height) {
    this.composer.setSize(width, height);
    this.bloomPass.resolution.set(width, height);
    this.filmicPass.uniforms.uResolution.value.set(width, height);
  }
}
