precision highp float;

varying vec2 vUv;

uniform sampler2D tDiffuse;
uniform float uTime;
uniform vec2 uResolution;

// Advanced ACES Filmic Tone Mapping with HDR Exposure Curve
vec3 ACESFilmic(vec3 x) {
    float a = 2.51f;
    float b = 0.03f;
    float c = 2.43f;
    float d = 0.59f;
    float e = 0.14f;
    return clamp((x * (a * x + b)) / (x * (c * x + d) + e), 0.0, 1.0);
}

// Pseudo-random noise for micro 35mm IMAX film grain
float rand(vec2 n) { 
    return fract(sin(dot(n, vec2(12.9898, 4.1414))) * 43758.5453);
}

void main() {
    vec2 uv = vUv;
    
    // --- Very Subtle Chromatic Aberration ---
    // Minimal RGB edge dispersion to retain crystalline image clarity without harsh fringing
    vec2 centerDist = uv - 0.5;
    float distSq = dot(centerDist, centerDist);
    vec2 offset = centerDist * distSq * 0.0035;
    
    float r = texture2D(tDiffuse, uv - offset).r;
    float g = texture2D(tDiffuse, uv).g;
    float b = texture2D(tDiffuse, uv + offset).b;
    vec3 color = vec3(r, g, b);
    
    // --- Atmospheric Optical Diffusion ---
    vec3 diffusion = (
        texture2D(tDiffuse, uv + vec2(1.0, 0.0) / uResolution).rgb +
        texture2D(tDiffuse, uv - vec2(1.0, 0.0) / uResolution).rgb +
        texture2D(tDiffuse, uv + vec2(0.0, 1.0) / uResolution).rgb +
        texture2D(tDiffuse, uv - vec2(0.0, 1.0) / uResolution).rgb
    ) * 0.25;
    color = mix(color, diffusion, 0.05);
    
    // --- HDR Exposure Adaptation & ACES Filmic Tone Mapping ---
    // Smooth color response curve preserving blinding white plasma core detail while keeping shadows impossibly deep
    color *= 1.35;
    color = ACESFilmic(color);
    
    // IMAX cinema film grading: rich local contrast and velvety shadow saturation
    color = pow(color, vec3(0.96, 0.98, 1.03)); 
    
    // --- Light Organic Vignette ---
    float vignette = smoothstep(1.4, 0.42, length(uv - 0.5) * 1.12);
    color *= clamp(vignette, 0.86, 1.0);
    
    // --- Micro Film Grain ---
    // Eliminates any trace of color banding while providing high-end Hollywood film texture
    float grain = (rand(uv * (uTime + 15.0)) - 0.5) * 0.012;
    color += grain;
    
    // Ensure perfect black void in deepest shadows
    color = max(vec3(0.0), color);
    
    gl_FragColor = vec4(color, 1.0);
}
