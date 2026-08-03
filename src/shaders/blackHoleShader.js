// Exact Interstellar Gargantua GLSL Raymarching Shader

export const vertexShader = /* glsl */ `
varying vec2 vUv;
varying vec3 vRayDir;

uniform mat4 uInverseProjectionMatrix;
uniform mat4 uInverseViewMatrix;

void main() {
  vUv = uv;
  vec4 target = uInverseProjectionMatrix * vec4(position.xy, 1.0, 1.0);
  vec3 rayDirView = target.xyz / target.w;
  vRayDir = (uInverseViewMatrix * vec4(rayDirView, 0.0)).xyz;
  gl_Position = vec4(position.xy, 0.0, 1.0);
}
`;

export const fragmentShader = /* glsl */ `
uniform vec3 uCameraPos;
uniform float uTime;
uniform float uRadius;          // Schwarzschild radius Rs
uniform float uDiskSpeed;       // Keplerian rotation speed
uniform float uLensingStrength; // Gravitational light bending factor
uniform float uExposure;        // Dynamic exposure multiplier
uniform samplerCube uStarfieldMap;

varying vec2 vUv;
varying vec3 vRayDir;

#define MAX_STEPS 250
#define PI 3.14159265359

// --- Simplex Noise & FBM ---
vec3 mod289(vec3 x) { return x - floor(x * (1.0 / 289.0)) * 289.0; }
vec4 mod289(vec4 x) { return x - floor(x * (1.0 / 289.0)) * 289.0; }
vec4 permute(vec4 x) { return mod289(((x*34.0)+1.0)*x); }
vec4 taylorInvSqrt(vec4 r) { return 1.79284291400159 - 0.85373472095314 * r; }

float snoise(vec3 v) {
  const vec2 C = vec2(1.0/6.0, 1.0/3.0);
  const vec4 D = vec4(0.0, 0.5, 1.0, 2.0);

  vec3 i  = floor(v + dot(v, C.yyy));
  vec3 x0 = v - i + dot(i, C.xxx);

  vec3 g = step(x0.yzx, x0.xyz);
  vec3 l = 1.0 - g;
  vec3 i1 = min(g.xyz, l.zxy);
  vec3 i2 = max(g.xyz, l.zxy);

  vec3 x1 = x0 - i1 + C.xxx;
  vec3 x2 = x0 - i2 + C.yyy;
  vec3 x3 = x0 - D.yyy;

  i = mod289(i);
  vec4 p = permute(permute(permute(
             i.z + vec4(0.0, i1.z, i2.z, 1.0))
           + i.y + vec4(0.0, i1.y, i2.y, 1.0))
           + i.x + vec4(0.0, i1.x, i2.x, 1.0));

  float n_ = 0.142857142857;
  vec3 ns = n_ * D.wyz - D.xzx;

  vec4 j = p - 49.0 * floor(p * ns.z);

  vec4 x_ = floor(j * ns.z);
  vec4 y_ = floor(j - 7.0 * x_);

  vec4 x = x_ *ns.x + ns.yyyy;
  vec4 y = y_ *ns.x + ns.yyyy;
  vec4 h = 1.0 - abs(x) - abs(y);

  vec4 b0 = vec4(x.xy, y.xy);
  vec4 b1 = vec4(x.zw, y.zw);

  vec4 s0 = floor(b0)*2.0 + 1.0;
  vec4 s1 = floor(b1)*2.0 + 1.0;
  vec4 sh = -step(h, vec4(0.0));

  vec4 a0 = b0.xzyw + s0.xzyw*sh.xxyy;
  vec4 a1 = b1.xzyw + s1.xzyw*sh.zzww;

  vec3 p0 = vec3(a0.xy, h.x);
  vec3 p1 = vec3(a0.zw, h.y);
  vec3 p2 = vec3(a1.xy, h.z);
  vec3 p3 = vec3(a1.zw, h.w);

  vec4 norm = taylorInvSqrt(vec4(dot(p0,p0), dot(p1,p1), dot(p2, p2), dot(p3,p3)));
  p0 *= norm.x;
  p1 *= norm.y;
  p2 *= norm.z;
  p3 *= norm.w;

  vec4 m = max(0.6 - vec4(dot(x0,x0), dot(x1,x1), dot(x2,x2), dot(x3,x3)), 0.0);
  m = m * m;
  return 42.0 * dot(m*m, vec4(dot(p0,x0), dot(p1,x1), dot(p2,x2), dot(p3,x3)));
}

float fbm(vec3 p) {
  float val = 0.0;
  float amp = 0.5;
  float freq = 1.0;
  for (int i = 0; i < 4; i++) {
    val += amp * snoise(p * freq);
    freq *= 2.05;
    amp *= 0.48;
  }
  return val;
}

// --- Gargantua Color Palette (Exact Match to Interstellar Reference) ---
vec3 getGargantuaColor(float t) {
  // t in [0, 1]: 0 = Outer Edge, 1 = Inner ISCO Edge
  vec3 cCopperOuter  = vec3(0.55, 0.22, 0.16); // Deep copper-pink
  vec3 cPeachMid     = vec3(1.20, 0.75, 0.58); // Soft peach / rose-gold
  vec3 cCreamInner   = vec3(1.65, 1.35, 1.15); // Hot cream gold
  vec3 cPureWhite    = vec3(2.10, 2.00, 1.90); // Inner core white

  if (t < 0.28) {
    return mix(cCopperOuter, cPeachMid, t / 0.28);
  } else if (t < 0.70) {
    return mix(cPeachMid, cCreamInner, (t - 0.28) / 0.42);
  } else {
    return mix(cCreamInner, cPureWhite, clamp((t - 0.70) / 0.30, 0.0, 1.0));
  }
}

// Evaluate 3D Accretion Disk Plasma Density & Radiance
vec4 sampleAccretionDisk(vec3 pos, vec3 rayDir, float Rs) {
  float r = length(pos.xz);
  float Rin = 1.35 * Rs;  // ISCO inner boundary
  float Rout = 5.2 * Rs;  // Outer disk boundary

  if (r < Rin || r > Rout) return vec4(0.0);

  // Thin Disk Vertical Gaussian Profile
  float diskHeight = 0.055 * Rs * (1.0 + (r / Rout) * 0.3);
  float hFactor = exp(- (pos.y * pos.y) / (2.0 * diskHeight * diskHeight));
  if (hFactor < 0.004) return vec4(0.0);

  // Normalized radial position (1 at inner edge, 0 at outer edge)
  float normR = clamp((Rout - r) / (Rout - Rin), 0.0, 1.0);
  float radialEnvelope = smoothstep(0.0, 0.12, normR) * pow(normR, 0.45);

  // Keplerian Differential Rotation
  float angle = atan(pos.z, pos.x);
  float keplerOmega = uDiskSpeed * 2.2 * pow(Rs / r, 1.5);
  float spiralAngle = angle + uTime * keplerOmega;

  // Fine Concentric Ring Striae (Matching Interstellar Gargantua's thread rings)
  float ringNoise = fbm(vec3(r * 1.5, pos.y * 4.0, uTime * 0.1));
  float striaePattern = sin(normR * 125.0 + ringNoise * 5.0) * 0.5 + 0.5;
  striaePattern = pow(striaePattern, 1.5);

  // Swirling plasma turbulence
  float turbulence = fbm(vec3(r * 2.5, spiralAngle * 3.8, pos.y * 6.0 + uTime * 0.25));
  float plasmaTurb = smoothstep(-0.35, 0.75, turbulence);

  float density = radialEnvelope * hFactor * (0.4 + 0.6 * striaePattern) * (0.6 + 0.7 * plasmaTurb);

  // --- Relativistic Doppler Beaming ---
  vec3 vGas = normalize(vec3(-pos.z, 0.0, pos.x));
  float vMag = 0.58 * sqrt(Rs / r);
  vGas *= vMag;

  float beta = dot(vGas, -rayDir);
  beta = clamp(beta, -0.76, 0.76);

  float gamma = 1.0 / sqrt(1.0 - vMag * vMag);
  float doppler = 1.0 / (gamma * (1.0 - beta));
  float beaming = pow(doppler, 3.4);

  // Base Color Palette
  vec3 baseColor = getGargantuaColor(normR);

  // Doppler Shift Color Modulation
  vec3 dopplerColor = baseColor;
  if (beta > 0.0) {
    // Approaching side: intense bright pale cream/white boost
    dopplerColor = mix(dopplerColor, vec3(1.8, 1.85, 2.0), clamp(beta * 1.2, 0.0, 0.75));
  } else {
    // Receding side: dimming into deep rose-copper
    dopplerColor = mix(dopplerColor, vec3(0.38, 0.07, 0.04), clamp(-beta * 1.2, 0.0, 0.85));
  }

  vec3 finalRadiance = dopplerColor * beaming * density * 3.6;
  return vec4(finalRadiance, density * 0.45);
}

void main() {
  vec3 rayOrigin = uCameraPos;
  vec3 rayDir = normalize(vRayDir);

  float Rs = uRadius;
  float R_eventHorizon = Rs;
  float R_photonSphere = 1.5 * Rs;

  vec3 currentPos = rayOrigin;
  vec3 currentDir = rayDir;

  vec4 accumulatedDisk = vec4(0.0);
  float photonRingGlow = 0.0;
  float minDistanceToOrigin = 1000.0;
  bool hitHorizon = false;

  // Step-wise Geodesic Light Bending Integration
  for (int i = 0; i < MAX_STEPS; i++) {
    float r = length(currentPos);
    minDistanceToOrigin = min(minDistanceToOrigin, r);

    // Crisp Pure Black Event Horizon
    if (r <= R_eventHorizon * 1.002) {
      hitHorizon = true;
      break;
    }

    // Outer escape boundary
    if (r > 45.0 && dot(currentPos, currentDir) > 0.0) {
      break;
    }

    // Adaptive integration step size
    float dt = max(0.018 * r, 0.008 * Rs);

    // Schwarzschild Geodesic Ray Bending:
    // Force accel perpendicular to ray direction towards origin
    vec3 P_perp = currentPos - dot(currentPos, currentDir) * currentDir;
    vec3 accel = - (1.5 * Rs * uLensingStrength) / (r * r * r) * P_perp;

    currentDir = normalize(currentDir + accel * dt);
    vec3 nextPos = currentPos + currentDir * dt;

    // Sample Equatorial Accretion Disk (accumulating both front sweep and back halo arches)
    if (abs(currentPos.y) < 0.65 * Rs) {
      vec4 diskSample = sampleAccretionDisk(currentPos, currentDir, Rs);
      if (diskSample.a > 0.001) {
        float alpha = (1.0 - accumulatedDisk.a) * diskSample.a;
        accumulatedDisk.rgb += diskSample.rgb * alpha;
        accumulatedDisk.a += alpha;

        if (accumulatedDisk.a >= 0.985) break;
      }
    }

    // Razor-Sharp White Photon Ring sitting at r = 1.5 * Rs
    float distToPhotonSphere = abs(r - R_photonSphere);
    if (distToPhotonSphere < 0.09 * Rs) {
      float ringProfile = exp(- (distToPhotonSphere * distToPhotonSphere) / (0.0012 * Rs * Rs));
      float flicker = 0.92 + 0.08 * sin(uTime * 16.0 + currentPos.x * 12.0);
      photonRingGlow += ringProfile * flicker * 0.052 * (1.0 - accumulatedDisk.a);
    }

    currentPos = nextPos;
  }

  // --- Background Starfield & Gravitational Lensing ---
  vec3 finalColor = vec3(0.0);

  if (!hitHorizon) {
    vec3 bgStar = textureCube(uStarfieldMap, currentDir).rgb;

    if (minDistanceToOrigin < 3.2 * Rs) {
      float warpFactor = clamp(1.0 - (minDistanceToOrigin / (3.2 * Rs)), 0.0, 1.0);
      bgStar *= (1.0 + warpFactor * 1.6);
    }

    finalColor = bgStar;
  } else {
    // Pure Absolute Black Event Horizon
    finalColor = vec3(0.0);
  }

  // Composite Accretion Disk & Halo Arches over background
  finalColor = mix(finalColor, accumulatedDisk.rgb, accumulatedDisk.a);

  // Razor-sharp White Photon Ring
  vec3 photonRingColor = vec3(2.0, 2.0, 2.15) * photonRingGlow * 4.0;
  finalColor += photonRingColor;

  // Space fog / subtle rim light scattering
  if (minDistanceToOrigin < 2.5 * Rs && !hitHorizon) {
    float fog = exp(- (minDistanceToOrigin - Rs) * 1.2) * 0.05;
    finalColor += vec3(0.05, 0.10, 0.22) * fog;
  }

  // Apply dynamic exposure
  finalColor *= uExposure;

  gl_FragColor = vec4(finalColor, 1.0);
}
`;
