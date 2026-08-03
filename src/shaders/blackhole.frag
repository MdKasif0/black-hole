precision highp float;

varying vec2 vUv;
varying vec3 vRayDir;

uniform vec3 uCameraPos;
uniform float uTime;
uniform vec2 uResolution;

#define MAX_STEPS 220
#define EVENT_HORIZON 1.0
#define DISK_IN 2.15
#define DISK_OUT 7.6

// --- High Precision Procedural Noise & Domain Warping ---
float hash(vec2 p) {
    p = fract(p * vec2(123.34, 456.21));
    p += dot(p, p + 45.32);
    return fract(p.x * p.y);
}

float noise(vec2 p) {
    vec2 i = floor(p);
    vec2 f = fract(p);
    f = f * f * (3.0 - 2.0 * f);
    float a = hash(i);
    float b = hash(i + vec2(1.0, 0.0));
    float c = hash(i + vec2(0.0, 1.0));
    float d = hash(i + vec2(1.0, 1.0));
    return mix(mix(a, b, f.x), mix(c, d, f.x), f.y);
}

float fBm(vec2 p) {
    float v = 0.0;
    float amp = 0.54;
    mat2 rot = mat2(cos(0.55), sin(0.55), -sin(0.55), cos(0.55));
    for (int i = 0; i < 5; i++) {
        v += amp * noise(p);
        p = rot * p * 2.15 + vec2(1.7, 3.2);
        amp *= 0.46;
    }
    return v;
}

// --- Exact Reference Accretion Disk & Smooth Concentric Ring Tracks ---
vec4 getAccretionDisk(vec3 pos, vec3 rayDir, float totalDist) {
    float r = length(pos.xz);
    if (r < DISK_IN || r > DISK_OUT) return vec4(0.0);
    
    // Smooth boundaries with organic wispy dissipation at outer extremities
    float fade = smoothstep(DISK_IN, DISK_IN + 0.4, r) * smoothstep(DISK_OUT, DISK_OUT - 2.2, r);
    if (fade <= 0.001) return vec4(0.0);
    
    // Polar coordinates
    float angle = atan(pos.z, pos.x);
    
    // Keplerian relativistic orbital motion: inner bands spin significantly faster
    float omega = 3.2 / pow(r, 1.55);
    float animAngle = angle + omega * uTime * 0.4;
    
    // --- Concentric Fibrous Ring Tracks (Smooth reference fidelity) ---
    // 8 to 12 elegant concentric plasma grooves that shine inside the lensed top & bottom arches
    float radialNoise = fBm(vec2(r * 4.0, animAngle * 1.5));
    float ringTracks = 0.55 + 0.26 * sin(r * 14.0 + radialNoise * 2.5) 
                            + 0.19 * cos(r * 28.0 - animAngle * 0.5);
    ringTracks = pow(max(0.0, ringTracks), 1.1);

    // --- Feathery Plasma Wisps & Turbulent Tails ---
    vec2 polarCoord = vec2(r * 3.2, animAngle * 5.0);
    vec2 warp = vec2(
        fBm(polarCoord + vec2(uTime * 0.05, 0.0)),
        fBm(polarCoord - vec2(0.0, uTime * 0.08))
    );
    
    float turb = fBm(polarCoord + warp * 1.2);
    float featheryWisps = fBm(vec2(r * 10.0 - turb * 3.5, animAngle * 18.0 + warp.y * 2.5));
    float fieryPockets = smoothstep(0.52, 1.0, fBm(vec2(r * 4.5, animAngle * 6.5 - uTime * 0.2)));
    
    // Combine concentric ring grooves with feathery turbulence
    float density = (ringTracks * 0.55 + turb * 0.3 + featheryWisps * 0.15 + fieryPockets * 0.25) * fade;
    density = pow(max(0.0, density), 1.2) * 3.2;
    
    // --- Authentic Reference Color Palette ---
    float temp = clamp((DISK_OUT - r) / (DISK_OUT - DISK_IN), 0.0, 1.0);
    temp = pow(temp, 0.72); // Prioritize radiant warm ivory interior
    
    vec3 colorDeepAmber   = vec3(0.35, 0.10, 0.02);
    vec3 colorBurntOrange = vec3(0.75, 0.30, 0.08);
    vec3 colorCopper      = vec3(0.96, 0.52, 0.18);
    vec3 colorPaleGold    = vec3(1.20, 0.85, 0.48);
    vec3 colorWarmIvory   = vec3(1.50, 1.28, 0.95);
    vec3 colorBlindingWhite = vec3(1.90, 1.85, 1.78);
    
    vec3 baseColor;
    if (temp < 0.20) {
        baseColor = mix(colorDeepAmber, colorBurntOrange, temp / 0.20);
    } else if (temp < 0.48) {
        baseColor = mix(colorBurntOrange, colorCopper, (temp - 0.20) / 0.28);
    } else if (temp < 0.76) {
        baseColor = mix(colorCopper, colorPaleGold, (temp - 0.48) / 0.28);
    } else if (temp < 0.92) {
        baseColor = mix(colorPaleGold, colorWarmIvory, (temp - 0.76) / 0.16);
    } else {
        baseColor = mix(colorWarmIvory, colorBlindingWhite, (temp - 0.92) / 0.08);
    }
    
    baseColor *= (0.88 + 0.55 * ringTracks + fieryPockets * 0.45);
    
    // --- Relativistic Doppler Beaming (Asymmetrical brightness) ---
    vec3 orbitalVel = normalize(vec3(-pos.z, 0.0, pos.x));
    float speed = 0.76 / sqrt(r);
    float dotV = dot(orbitalVel, -rayDir) * speed;
    
    // Intense Doppler beaming (delta^3.8) - blinding white right side vs feathery copper left side
    float dopplerBoost = pow(max(0.12, 1.0 + dotV * 1.75), 3.8);
    baseColor *= dopplerBoost;
    
    baseColor += vec3(0.24, 0.14, 0.03) * dotV * 1.2;
    
    // --- Atmospheric Lensing Attenuation ---
    float depthAttenuation = 1.0 / (1.0 + max(0.0, totalDist - length(uCameraPos)) * 0.028);
    baseColor *= depthAttenuation;
    
    float alpha = clamp(density * 1.7, 0.0, 1.0);
    return vec4(baseColor, alpha);
}

// --- Minimalist Pure Deep Space Background ---
vec3 getBackground(vec3 dir) {
    float n = hash(dir.xy * 950.0 + dir.z * 950.0);
    float star = smoothstep(0.9997, 1.0, n);
    float starColorShift = fract(n * 123.45);
    vec3 starTint = mix(vec3(0.85, 0.9, 1.0), vec3(1.0, 0.85, 0.7), starColorShift);
    
    float haze = fBm(dir.xy * 2.0 + vec2(1.2, 3.4)) * 0.008;
    vec3 hazeColor = vec3(0.02, 0.01, 0.04) * haze;
    
    return hazeColor + starTint * (star * 0.45);
}

void main() {
    vec3 rayPos = uCameraPos;
    vec3 rayDir = normalize(vRayDir);
    
    vec3 accumColor = vec3(0.0);
    float accumAlpha = 0.0;
    
    float minDist = 1000.0;
    float totalDist = 0.0;
    bool fellIntoHorizon = false;
    
    // --- Ultra High Precision Spacetime Raymarching ---
    for (int i = 0; i < MAX_STEPS; i++) {
        float r = length(rayPos);
        
        // Event Horizon: mathematically exact pure black absorbing void
        if (r < EVENT_HORIZON) {
            fellIntoHorizon = true;
            break;
        }
        
        // Deep space escape threshold
        if (r > 45.0) {
            break;
        }
        
        // Ultra small step sizes near critical lensing capture ring to guarantee 100% continuous curves without dots!
        float stepSize = max(0.008, min(0.35, (r - 0.95) * 0.22));
        if (abs(rayPos.y) < 0.6 && r < DISK_OUT + 1.5) {
            stepSize = min(stepSize, 0.038);
        }
        
        // Gravitational deflection field (inverse cube proportional acceleration)
        float gravityStrength = 1.62 / (r * r * r);
        
        // Kerr relativistic rotational frame dragging near horizon
        vec3 swirl = vec3(-rayPos.z, 0.0, rayPos.x) * 0.18 / (r * r * r * r);
        
        vec3 accel = -rayPos * gravityStrength + swirl;
        vec3 nextDir = normalize(rayDir + accel * stepSize);
        vec3 nextPos = rayPos + nextDir * stepSize;
        
        // --- Analytic Continuous Segment Minimum Distance ---
        vec3 stepSeg = nextPos - rayPos;
        float segLenSq = dot(stepSeg, stepSeg) + 1e-6;
        float segT = clamp(-dot(rayPos, stepSeg) / segLenSq, 0.0, 1.0);
        vec3 closestPoint = rayPos + stepSeg * segT;
        minDist = min(minDist, length(closestPoint));
        
        // --- Exact Planar Zero Crossing Detection for Accretion Disk ---
        if (rayPos.y * nextPos.y <= 0.0) {
            float t = -rayPos.y / (nextPos.y - rayPos.y + 1e-7);
            t = clamp(t, 0.0, 1.0);
            vec3 diskPos = mix(rayPos, nextPos, t);
            
            vec4 diskSample = getAccretionDisk(diskPos, nextDir, totalDist + stepSize * t);
            
            if (diskSample.a > 0.0) {
                accumColor += (1.0 - accumAlpha) * diskSample.rgb * diskSample.a;
                accumAlpha += (1.0 - accumAlpha) * diskSample.a;
                if (accumAlpha > 0.995) break;
            }
        }
        
        // --- Continuous Volumetric Atmospheric Halo ---
        if (abs(rayPos.y) < 0.35 && r >= DISK_IN && r <= DISK_OUT && accumAlpha < 0.99) {
            float haloAlpha = exp(-abs(rayPos.y) * 10.0) * stepSize * 0.22;
            vec4 haloSample = getAccretionDisk(rayPos, nextDir, totalDist);
            if (haloSample.a > 0.0) {
                accumColor += (1.0 - accumAlpha) * haloSample.rgb * haloAlpha;
                accumAlpha += (1.0 - accumAlpha) * haloAlpha;
            }
        }
        
        rayPos = nextPos;
        rayDir = nextDir;
        totalDist += stepSize;
    }
    
    // --- Razor-Sharp Continuous Einstein Photon Ring ---
    // Resides cleanly inside the dark void gap between event horizon (r=1.0) and ISCO inner disk (r=2.15).
    // Removed angular dashed sine wave modulations so the ring is 100% solid, seamless, and mathematically pristine!
    if (!fellIntoHorizon && minDist < 1.56 && minDist > EVENT_HORIZON) {
        // Solid continuous razor profile
        float ringDist = abs(minDist - 1.48);
        float razorRing = smoothstep(1.53, 1.48, minDist) * smoothstep(1.43, 1.48, minDist) * 12.0;
        
        // Plasma scattering edge glow around horizon
        float edgeGlow = pow(clamp((1.56 - minDist) / 0.56, 0.0, 1.0), 5.0) * 1.6;
        
        // Subtle relativistic luminous pulse without causing discrete dashed dots
        float ringAngle = atan(rayPos.z, rayPos.x);
        float smoothPulse = 1.0 + 0.12 * sin(uTime * 4.0 + ringAngle * 2.0);
        
        float combinedRingIntensity = (razorRing + edgeGlow) * smoothPulse;
        vec3 ringColor = vec3(1.92, 1.84, 1.74) * combinedRingIntensity; // Intense incandescent warm ivory
        
        accumColor += (1.0 - accumAlpha * 0.35) * ringColor;
        accumAlpha = clamp(accumAlpha + combinedRingIntensity * 0.5, 0.0, 1.0);
    }
    
    // --- Deep Space Composite ---
    if (!fellIntoHorizon && accumAlpha < 1.0) {
        vec3 bg = getBackground(rayDir);
        accumColor += (1.0 - accumAlpha) * bg;
    }
    
    // Absolute pure black inside Event Horizon void
    if (fellIntoHorizon && accumAlpha <= 0.001) {
        accumColor = vec3(0.0);
    }
    
    gl_FragColor = vec4(accumColor, 1.0);
}
