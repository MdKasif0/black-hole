/**
 * Minimal Translucent Glassmorphic UI Overlay Manager with Auto-Hide
 */
export class UIOverlay {
  constructor(callbacks) {
    this.callbacks = callbacks;
    this.container = null;
    this.idleTimer = null;
    this.isHidden = false;
    this.isPaused = false;
    this.isAudioActive = false;
    this.isCinematicCam = true;

    this.createUI();
    this.setupInactivityListener();
  }

  createUI() {
    this.container = document.createElement('div');
    this.container.id = 'ui-container';
    this.container.className = 'glass-panel';

    this.container.innerHTML = `
      <div class="ui-header">
        <div class="ui-title">
          <span class="pulse-dot"></span>
          <h1>KERR-BH // SIMULATION</h1>
        </div>
        <button id="btn-toggle-ui" class="icon-btn" title="Hide UI (H)">
          <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <path d="M17.94 17.94A10.07 10.07 0 0 1 12 20c-7 0-11-8-11-8a18.45 18.45 0 0 1 5.06-5.94M9.9 4.24A9.12 9.12 0 0 1 12 4c7 0 11 8 11 8a18.5 18.5 0 0 1-2.16 3.19m-6.72-1.07a3 3 0 1 1-4.24-4.24"></path>
            <line x1="1" y1="1" x2="23" y2="23"></line>
          </svg>
        </button>
      </div>

      <div class="ui-body">
        <!-- Radius Selector -->
        <div class="control-group">
          <div class="label-row">
            <label for="radius-slider">BLACK HOLE RADIUS</label>
            <span id="radius-val">3.0</span>
          </div>
          <input type="range" id="radius-slider" min="1.5" max="8.0" step="0.5" value="3.0">
          <div class="preset-pills">
            <button class="pill-btn" data-val="2.0">2</button>
            <button class="pill-btn active" data-val="3.0">3</button>
            <button class="pill-btn" data-val="5.0">5</button>
            <button class="pill-btn" data-val="8.0">8</button>
          </div>
        </div>

        <!-- Disk Speed Slider -->
        <div class="control-group">
          <div class="label-row">
            <label for="speed-slider">ACCRETION DISK SPEED</label>
            <span id="speed-val">1.0</span>
          </div>
          <input type="range" id="speed-slider" min="0.0" max="3.0" step="0.1" value="1.0">
        </div>

        <!-- Lensing Strength Slider -->
        <div class="control-group">
          <div class="label-row">
            <label for="lensing-slider">GRAVITATIONAL LENSING</label>
            <span id="lensing-val">1.0</span>
          </div>
          <input type="range" id="lensing-slider" min="0.0" max="2.5" step="0.1" value="1.0">
        </div>

        <!-- Exposure Slider -->
        <div class="control-group">
          <div class="label-row">
            <label for="exposure-slider">EXPOSURE</label>
            <span id="exposure-val">1.0</span>
          </div>
          <input type="range" id="exposure-slider" min="0.4" max="2.2" step="0.05" value="1.0">
        </div>

        <!-- Bloom Slider -->
        <div class="control-group">
          <div class="label-row">
            <label for="bloom-slider">BLOOM INTENSITY</label>
            <span id="bloom-val">0.65</span>
          </div>
          <input type="range" id="bloom-slider" min="0.0" max="2.0" step="0.05" value="0.65">
        </div>

        <!-- Action Buttons -->
        <div class="button-grid">
          <button id="btn-pause" class="btn-action">
            <span class="btn-icon">⏸</span> <span id="pause-text">PAUSE</span>
          </button>
          <button id="btn-cam" class="btn-action active">
            <span class="btn-icon">🎥</span> <span id="cam-text">AUTO CAM</span>
          </button>
          <button id="btn-audio" class="btn-action">
            <span class="btn-icon">🔊</span> <span id="audio-text">SOUND OFF</span>
          </button>
        </div>
      </div>
    `;

    document.body.appendChild(this.container);
    this.bindEvents();
  }

  bindEvents() {
    // Radius Slider & Pills
    const radiusSlider = document.getElementById('radius-slider');
    const radiusVal = document.getElementById('radius-val');
    const pills = document.querySelectorAll('.pill-btn');

    const updateRadius = (val) => {
      const parsed = parseFloat(val);
      radiusSlider.value = parsed;
      radiusVal.textContent = parsed.toFixed(1);
      pills.forEach(p => p.classList.toggle('active', parseFloat(p.dataset.val) === parsed));
      this.callbacks.onRadiusChange(parsed);
    };

    radiusSlider.addEventListener('input', (e) => updateRadius(e.target.value));
    pills.forEach(pill => pill.addEventListener('click', () => updateRadius(pill.dataset.val)));

    // Disk Speed
    const speedSlider = document.getElementById('speed-slider');
    const speedVal = document.getElementById('speed-val');
    speedSlider.addEventListener('input', (e) => {
      const val = parseFloat(e.target.value);
      speedVal.textContent = val.toFixed(1);
      this.callbacks.onSpeedChange(val);
    });

    // Lensing
    const lensingSlider = document.getElementById('lensing-slider');
    const lensingVal = document.getElementById('lensing-val');
    lensingSlider.addEventListener('input', (e) => {
      const val = parseFloat(e.target.value);
      lensingVal.textContent = val.toFixed(1);
      this.callbacks.onLensingChange(val);
    });

    // Exposure
    const exposureSlider = document.getElementById('exposure-slider');
    const exposureVal = document.getElementById('exposure-val');
    exposureSlider.addEventListener('input', (e) => {
      const val = parseFloat(e.target.value);
      exposureVal.textContent = val.toFixed(2);
      this.callbacks.onExposureChange(val);
    });

    // Bloom
    const bloomSlider = document.getElementById('bloom-slider');
    const bloomVal = document.getElementById('bloom-val');
    bloomSlider.addEventListener('input', (e) => {
      const val = parseFloat(e.target.value);
      bloomVal.textContent = val.toFixed(2);
      this.callbacks.onBloomChange(val);
    });

    // Pause Button
    const btnPause = document.getElementById('btn-pause');
    const pauseText = document.getElementById('pause-text');
    btnPause.addEventListener('click', () => {
      this.isPaused = !this.isPaused;
      pauseText.textContent = this.isPaused ? 'RESUME' : 'PAUSE';
      btnPause.classList.toggle('active', this.isPaused);
      this.callbacks.onPauseToggle(this.isPaused);
    });

    // Camera Mode Button
    const btnCam = document.getElementById('btn-cam');
    const camText = document.getElementById('cam-text');
    btnCam.addEventListener('click', () => {
      this.isCinematicCam = !this.isCinematicCam;
      camText.textContent = this.isCinematicCam ? 'AUTO CAM' : 'MANUAL';
      btnCam.classList.toggle('active', this.isCinematicCam);
      this.callbacks.onCamToggle(this.isCinematicCam);
    });

    // Audio Button
    const btnAudio = document.getElementById('btn-audio');
    const audioText = document.getElementById('audio-text');
    btnAudio.addEventListener('click', () => {
      this.isAudioActive = this.callbacks.onAudioToggle();
      audioText.textContent = this.isAudioActive ? 'SOUND ON' : 'SOUND OFF';
      btnAudio.classList.toggle('active', this.isAudioActive);
    });

    // Toggle UI Button & Keyboard 'H' shortcut
    const btnToggleUI = document.getElementById('btn-toggle-ui');
    btnToggleUI.addEventListener('click', () => this.toggleUIVisibility());

    window.addEventListener('keydown', (e) => {
      if (e.key === 'h' || e.key === 'H') {
        this.toggleUIVisibility();
      }
    });
  }

  toggleUIVisibility(forceState) {
    this.isHidden = forceState !== undefined ? forceState : !this.isHidden;
    if (this.isHidden) {
      this.container.classList.add('ui-hidden');
    } else {
      this.container.classList.remove('ui-hidden');
      this.resetIdleTimer();
    }
  }

  setupInactivityListener() {
    const handleActivity = () => {
      if (this.isHidden) return;
      this.container.classList.remove('ui-fade-out');
      this.resetIdleTimer();
    };

    window.addEventListener('mousemove', handleActivity);
    window.addEventListener('touchstart', handleActivity);
    this.resetIdleTimer();
  }

  resetIdleTimer() {
    clearTimeout(this.idleTimer);
    this.idleTimer = setTimeout(() => {
      if (!this.isHidden) {
        this.container.classList.add('ui-fade-out');
      }
    }, 3000); // 3 seconds idle timeout
  }
}
