varying vec2 vUv;
varying vec3 vRayDir;

uniform mat4 uCameraMatrixInverse;
uniform mat4 uProjectionMatrixInverse;

void main() {
    vUv = uv;
    
    // Transform viewport coordinates to NDC [-1, 1]
    vec2 ndc = (uv * 2.0) - 1.0;
    
    // Calculate unprojected direction in camera space
    vec4 cameraSpaceDir = uProjectionMatrixInverse * vec4(ndc, 1.0, 1.0);
    cameraSpaceDir.z = -1.0;
    cameraSpaceDir.w = 0.0;
    
    // Transform direction to world space
    vRayDir = normalize((uCameraMatrixInverse * cameraSpaceDir).xyz);
    
    gl_Position = vec4(ndc, 0.0, 1.0);
}
