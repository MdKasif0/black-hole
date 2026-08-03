import * as THREE from 'three';
import blackholeVert from '../shaders/blackhole.vert?raw';
import blackholeFrag from '../shaders/blackhole.frag?raw';

export class BlackHole {
  constructor(width, height) {
    this.uniforms = {
      uCameraPos: { value: new THREE.Vector3() },
      uCameraMatrixInverse: { value: new THREE.Matrix4() },
      uProjectionMatrixInverse: { value: new THREE.Matrix4() },
      uTime: { value: 0.0 },
      uResolution: { value: new THREE.Vector2(width, height) }
    };

    this.material = new THREE.ShaderMaterial({
      vertexShader: blackholeVert,
      fragmentShader: blackholeFrag,
      uniforms: this.uniforms,
      depthWrite: false,
      depthTest: false
    });

    // Full-screen NDC quad geometry
    this.geometry = new THREE.PlaneGeometry(2, 2);
    this.mesh = new THREE.Mesh(this.geometry, this.material);
    this.mesh.frustumCulled = false;
  }

  update(time, camera) {
    this.uniforms.uTime.value = time;
    this.uniforms.uCameraPos.value.copy(camera.position);
    this.uniforms.uCameraMatrixInverse.value.copy(camera.matrixWorld);
    
    // Invert projection matrix to transform NDC into world-space ray direction
    this.uniforms.uProjectionMatrixInverse.value.copy(camera.projectionMatrix).invert();
  }

  setSize(width, height) {
    this.uniforms.uResolution.value.set(width, height);
  }

  getObject() {
    return this.mesh;
  }
}
