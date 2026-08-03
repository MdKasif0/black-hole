/**
 * Synthesized Web Audio API Sound Engine for Deep Space Black Hole Ambience
 */
export class AudioEngine {
  constructor() {
    this.audioCtx = null;
    this.isMuted = true;
    this.isInitialized = false;
  }

  init() {
    if (this.isInitialized) return;

    const AudioContext = window.AudioContext || window.webkitAudioContext;
    if (!AudioContext) return;

    this.audioCtx = new AudioContext();

    // Master Gain Node
    this.masterGain = this.audioCtx.createGain();
    this.masterGain.gain.setValueAtTime(0.0, this.audioCtx.currentTime);
    this.masterGain.connect(this.audioCtx.destination);

    // --- 1. Low Frequency Sub-Bass Rumble (45Hz - 60Hz) ---
    this.subOsc = this.audioCtx.createOscillator();
    this.subOsc.type = 'sine';
    this.subOsc.frequency.setValueAtTime(48.0, this.audioCtx.currentTime);

    // LFO for sub-bass frequency pulse
    this.subLfo = this.audioCtx.createOscillator();
    this.subLfo.type = 'sine';
    this.subLfo.frequency.setValueAtTime(0.15, this.audioCtx.currentTime); // 0.15 Hz slow breath

    this.subLfoGain = this.audioCtx.createGain();
    this.subLfoGain.gain.setValueAtTime(6.0, this.audioCtx.currentTime);
    this.subLfo.connect(this.subLfoGain);
    this.subLfoGain.connect(this.subOsc.frequency);

    this.subGain = this.audioCtx.createGain();
    this.subGain.gain.setValueAtTime(0.45, this.audioCtx.currentTime);
    this.subOsc.connect(this.subGain);
    this.subGain.connect(this.masterGain);

    this.subOsc.start();
    this.subLfo.start();

    // --- 2. Solar Wind Space Resonance (Filtered Pink/Brownian Noise) ---
    const bufferSize = 2 * this.audioCtx.sampleRate;
    const noiseBuffer = this.audioCtx.createBuffer(1, bufferSize, this.audioCtx.sampleRate);
    const output = noiseBuffer.getChannelData(0);
    let b0 = 0, b1 = 0, b2 = 0, b3 = 0, b4 = 0, b5 = 0, b6 = 0;
    for (let i = 0; i < bufferSize; i++) {
      const white = Math.random() * 2 - 1;
      b0 = 0.99886 * b0 + white * 0.0555179;
      b1 = 0.99332 * b1 + white * 0.0750759;
      b2 = 0.96900 * b2 + white * 0.1538520;
      b3 = 0.86650 * b3 + white * 0.3104856;
      b4 = 0.55000 * b4 + white * 0.5329522;
      b5 = -0.7616 * b5 - white * 0.0168980;
      output[i] = b0 + b1 + b2 + b3 + b4 + b5 + b6 + white * 0.5362;
      output[i] *= 0.11;
      b6 = white * 0.115926;
    }

    this.noiseSource = this.audioCtx.createBufferSource();
    this.noiseSource.buffer = noiseBuffer;
    this.noiseSource.loop = true;

    // Resonant Filter for Space Resonance
    this.noiseFilter = this.audioCtx.createBiquadFilter();
    this.noiseFilter.type = 'bandpass';
    this.noiseFilter.frequency.setValueAtTime(180, this.audioCtx.currentTime);
    this.noiseFilter.Q.setValueAtTime(3.5, this.audioCtx.currentTime);

    this.noiseGain = this.audioCtx.createGain();
    this.noiseGain.gain.setValueAtTime(0.25, this.audioCtx.currentTime);

    this.noiseSource.connect(this.noiseFilter);
    this.noiseFilter.connect(this.noiseGain);
    this.noiseGain.connect(this.masterGain);

    this.noiseSource.start();

    this.isInitialized = true;
  }

  toggleSound() {
    if (!this.isInitialized) {
      this.init();
    }

    if (this.audioCtx.state === 'suspended') {
      this.audioCtx.resume();
    }

    this.isMuted = !this.isMuted;
    const targetGain = this.isMuted ? 0.0 : 0.65;
    this.masterGain.gain.setTargetAtTime(targetGain, this.audioCtx.currentTime, 0.4);
    return !this.isMuted;
  }

  update(cameraDistance) {
    if (!this.isInitialized || this.isMuted) return;

    // Modulate space resonance filter frequency based on proximity to black hole
    // Closer = lower frequency, heavier bass resonance
    const freq = Math.max(80, Math.min(450, cameraDistance * 18));
    this.noiseFilter.frequency.setTargetAtTime(freq, this.audioCtx.currentTime, 0.1);
  }
}
