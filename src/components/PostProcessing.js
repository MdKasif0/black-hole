import * as THREE from 'three';
import { EffectComposer } from 'three/examples/jsm/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/examples/jsm/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/examples/jsm/postprocessing/UnrealBloomPass.js';
import { ShaderPass } from 'three/examples/jsm/postprocessing/ShaderPass.js';
import { FXAAPass } from 'three/examples/jsm/postprocessing/FXAAPass.js';

/**
 * Custom Film & Lens Effects Shader (Grain, Chromatic Aberration, Vignette)
 */
const FilmEffectsShader = {
  uniforms: {
    tDiffuse: { value: null },
    uTime: { value: 0 },
    uGrainStrength: { value: 0.025 },
    uChromaticAberration: { value: 0.0012 },
    uVignetteStrength: { value: 0.35 }
  },
  vertexShader: /* glsl */ `
    varying vec2 vUv;
    void main() {
      vUv = uv;
      gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
    }
  `,
  fragmentShader: /* glsl */ `
    uniform sampler2D tDiffuse;
    uniform float uTime;
    uniform float uGrainStrength;
    uniform float uChromaticAberration;
    uniform float uVignetteStrength;

    varying vec2 vUv;

    float rand(vec2 co) {
      return fract(sin(dot(co.xy, vec2(12.9898, 78.233))) * 43758.5453);
    }

    void main() {
      vec2 uv = vUv;
      vec2 distFromCenter = uv - vec2(0.5);

      // Chromatic Aberration with edge clamping to prevent border bleeding
      float offset = length(distFromCenter) * uChromaticAberration;
      vec2 uvR = clamp(uv + vec2(offset, 0.0), vec2(0.001), vec2(0.999));
      vec2 uvB = clamp(uv - vec2(offset, 0.0), vec2(0.001), vec2(0.999));

      float r = texture2D(tDiffuse, uvR).r;
      float g = texture2D(tDiffuse, uv).g;
      float b = texture2D(tDiffuse, uvB).b;
      vec3 color = vec3(r, g, b);

      // Fine Film Grain
      float grain = (rand(uv * uTime) - 0.5) * uGrainStrength;
      color += vec3(grain);

      // Soft Vignette
      float vignette = 1.0 - dot(distFromCenter, distFromCenter) * uVignetteStrength * 1.5;
      vignette = clamp(vignette, 0.0, 1.0);
      color *= vignette;

      gl_FragColor = vec4(color, 1.0);
    }
  `
};

export class PostProcessingManager {
  constructor(renderer, scene, camera) {
    this.renderer = renderer;
    this.scene = scene;
    this.camera = camera;

    const width = window.innerWidth;
    const height = window.innerHeight;

    this.composer = new EffectComposer(renderer);

    this.renderPass = new RenderPass(scene, camera);
    this.composer.addPass(this.renderPass);

    this.bloomPass = new UnrealBloomPass(
      new THREE.Vector2(width, height),
      0.55, // strength
      0.35, // radius
      0.82  // threshold
    );
    this.composer.addPass(this.bloomPass);

    this.filmPass = new ShaderPass(FilmEffectsShader);
    this.composer.addPass(this.filmPass);

    this.fxaaPass = new FXAAPass();
    const pixelRatio = renderer.getPixelRatio();
    this.fxaaPass.material.uniforms['resolution'].value.x = 1 / (width * pixelRatio);
    this.fxaaPass.material.uniforms['resolution'].value.y = 1 / (height * pixelRatio);
    this.composer.addPass(this.fxaaPass);
  }

  setBloomStrength(strength) {
    this.bloomPass.strength = strength;
  }

  setSize(width, height) {
    this.composer.setSize(width, height);
    const pixelRatio = this.renderer.getPixelRatio();
    this.fxaaPass.material.uniforms['resolution'].value.x = 1 / (width * pixelRatio);
    this.fxaaPass.material.uniforms['resolution'].value.y = 1 / (height * pixelRatio);
  }

  render(time) {
    this.filmPass.uniforms.uTime.value = time;
    this.composer.render();
  }
}
