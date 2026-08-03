import * as THREE from 'three';

/**
 * Layered Universe Cubemap (Milky Way, Distant Galaxies, Dark Dust Lanes, Nebulae) & Volumetric Dust
 */
export class StarfieldManager {
  constructor(renderer) {
    this.renderer = renderer;
    this.cubeRenderTarget = new THREE.WebGLCubeRenderTarget(1024, {
      format: THREE.RGBAFormat,
      type: THREE.HalfFloatType,
      generateMipmaps: true,
      minFilter: THREE.LinearMipmapLinearFilter,
      magFilter: THREE.LinearFilter,
    });

    this.initCubemap();
    this.initDustParticles();
  }

  initCubemap() {
    const canvas = document.createElement('canvas');
    canvas.width = 2048;
    canvas.height = 1024;
    const ctx = canvas.getContext('2d');

    // Deep cosmic space background
    ctx.fillStyle = '#010104';
    ctx.fillRect(0, 0, canvas.width, canvas.height);

    // 1. Milky Way Dense Galactic Plane Band
    const renderGalacticPlane = () => {
      const grad = ctx.createLinearGradient(0, 300, 0, 720);
      grad.addColorStop(0, 'rgba(0, 0, 0, 0)');
      grad.addColorStop(0.3, 'rgba(25, 40, 85, 0.12)');  // Deep slate blue
      grad.addColorStop(0.5, 'rgba(75, 45, 95, 0.18)');  // Soft purple
      grad.addColorStop(0.7, 'rgba(20, 45, 70, 0.14)');  // Cyan haze
      grad.addColorStop(1, 'rgba(0, 0, 0, 0)');

      ctx.fillStyle = grad;
      ctx.fillRect(0, 250, canvas.width, 520);
    };
    renderGalacticPlane();

    // 2. Multi-spectral Nebulae & Dark Dust Lanes
    const renderNebulaFilaments = (colorStops, count) => {
      for (let i = 0; i < count; i++) {
        const x = Math.random() * canvas.width;
        const y = 200 + Math.random() * 600;
        const radius = 180 + Math.random() * 400;

        const grad = ctx.createRadialGradient(x, y, 0, x, y, radius);
        grad.addColorStop(0, colorStops[0]);
        grad.addColorStop(0.5, colorStops[1]);
        grad.addColorStop(1, 'rgba(0, 0, 0, 0)');

        ctx.fillStyle = grad;
        ctx.beginPath();
        ctx.arc(x, y, radius, 0, Math.PI * 2);
        ctx.fill();
      }
    };

    renderNebulaFilaments(['rgba(20, 50, 110, 0.15)', 'rgba(8, 20, 55, 0.04)'], 16); // Blue Nebula
    renderNebulaFilaments(['rgba(70, 25, 90, 0.12)', 'rgba(30, 8, 45, 0.03)'], 12);  // Purple Dust
    renderNebulaFilaments(['rgba(90, 35, 65, 0.09)', 'rgba(40, 10, 30, 0.02)'], 10);  // Dark Magenta
    renderNebulaFilaments(['rgba(15, 75, 95, 0.10)', 'rgba(5, 35, 45, 0.03)'], 12);  // Deep Cyan

    // 3. Thousands of Multi-spectral Stars & Distant Quasars
    const starColors = [
      { color: '#a0c4ff', weight: 0.18 }, // O/B Blue Giant
      { color: '#ffffff', weight: 0.38 }, // A/F White Star
      { color: '#ffeaae', weight: 0.22 }, // G Yellow Sun
      { color: '#ffd09c', weight: 0.14 }, // K Orange Star
      { color: '#ff9e7d', weight: 0.08 }  // M Red Dwarf
    ];

    const pickColor = () => {
      const r = Math.random();
      let acc = 0;
      for (const sc of starColors) {
        acc += sc.weight;
        if (r <= acc) return sc.color;
      }
      return '#ffffff';
    };

    const numStars = 7500;
    for (let i = 0; i < numStars; i++) {
      const x = Math.random() * canvas.width;
      const y = Math.random() * canvas.height;
      const size = Math.random() < 0.95 ? 0.55 + Math.random() * 0.95 : 1.7 + Math.random() * 1.9;
      const alpha = 0.35 + Math.random() * 0.65;

      ctx.fillStyle = pickColor();
      ctx.globalAlpha = alpha;
      ctx.beginPath();
      ctx.arc(x, y, size, 0, Math.PI * 2);
      ctx.fill();

      // Bright stellar halos
      if (size > 2.0) {
        ctx.globalAlpha = alpha * 0.22;
        ctx.beginPath();
        ctx.arc(x, y, size * 3.0, 0, Math.PI * 2);
        ctx.fill();
      }
    }

    ctx.globalAlpha = 1.0;

    // Convert Canvas to Equirectangular Texture & Render to Cubemap
    const texture = new THREE.CanvasTexture(canvas);
    texture.mapping = THREE.EquirectangularReflectionMapping;
    texture.colorSpace = THREE.SRGBColorSpace;

    const scene = new THREE.Scene();
    const camera = new THREE.CubeCamera(0.1, 1000, this.cubeRenderTarget);

    const sphereGeo = new THREE.SphereGeometry(100, 64, 64);
    const sphereMat = new THREE.MeshBasicMaterial({
      map: texture,
      side: THREE.BackSide
    });
    const sphereMesh = new THREE.Mesh(sphereGeo, sphereMat);
    scene.add(sphereMesh);

    camera.update(this.renderer, scene);

    sphereGeo.dispose();
    sphereMat.dispose();
    texture.dispose();
  }

  initDustParticles() {
    const particleCount = 1500;
    const geometry = new THREE.BufferGeometry();
    const positions = new Float32Array(particleCount * 3);
    const scales = new Float32Array(particleCount);
    const alphas = new Float32Array(particleCount);

    for (let i = 0; i < particleCount; i++) {
      const radius = 3.5 + Math.random() * 36.0;
      const theta = Math.random() * Math.PI * 2;
      const phi = Math.acos((Math.random() * 2) - 1);

      positions[i * 3 + 0] = radius * Math.sin(phi) * Math.cos(theta);
      positions[i * 3 + 1] = radius * Math.sin(phi) * Math.sin(theta);
      positions[i * 3 + 2] = radius * Math.cos(phi);

      scales[i] = 0.9 + Math.random() * 2.4;
      alphas[i] = 0.12 + Math.random() * 0.50;
    }

    geometry.setAttribute('position', new THREE.BufferAttribute(positions, 3));
    geometry.setAttribute('scale', new THREE.BufferAttribute(scales, 1));
    geometry.setAttribute('alpha', new THREE.BufferAttribute(alphas, 1));

    // Particle texture
    const canvas = document.createElement('canvas');
    canvas.width = 64;
    canvas.height = 64;
    const ctx = canvas.getContext('2d');
    const grad = ctx.createRadialGradient(32, 32, 0, 32, 32, 32);
    grad.addColorStop(0, 'rgba(255, 235, 205, 1.0)');
    grad.addColorStop(0.35, 'rgba(220, 175, 130, 0.35)');
    grad.addColorStop(1, 'rgba(0, 0, 0, 0)');
    ctx.fillStyle = grad;
    ctx.fillRect(0, 0, 64, 64);

    const pointTexture = new THREE.CanvasTexture(canvas);

    const material = new THREE.PointsMaterial({
      size: 0.14,
      map: pointTexture,
      transparent: true,
      blending: THREE.AdditiveBlending,
      depthWrite: false,
      opacity: 0.65
    });

    this.dustMesh = new THREE.Points(geometry, material);
  }

  update(time) {
    if (this.dustMesh) {
      this.dustMesh.rotation.y = time * 0.012;
      this.dustMesh.rotation.x = Math.sin(time * 0.006) * 0.04;
    }
  }

  getTexture() {
    return this.cubeRenderTarget.texture;
  }
}
