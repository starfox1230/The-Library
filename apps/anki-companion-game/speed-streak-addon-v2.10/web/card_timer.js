(function () {
  if (window.SpeedStreakCardTimer) {
    return;
  }

  const state = {
    mounted: false,
    data: null,
    timerLoopId: 0,
    timerLoopSignature: "",
    timerVisualSignature: "",
    timerWebgl: null,
    lastBackground: "",
    lastBackgroundProbeAt: 0,
    lastBackgroundProbeKey: "",
  };

  const DEFAULT_CUSTOM_COLORS = {
    core: "#566ed4",
    crystal: "#566ed4",
    red: "#c34f69",
    yellow: "#c69430",
    green: "#2b9d73",
    blue: "#4a74dd",
  };

  const THEME_CUSTOM_COLOR_DEFAULTS = {
    light: { core: "#68bcff", crystal: "#56c3f1", red: "#ff527e", yellow: "#ffb627", green: "#17d5a0", blue: "#408dff" },
    classic: { core: "#5b6fcf", crystal: "#5b6fcf", red: "#c9546d", yellow: "#c89a38", green: "#2ea36f", blue: "#4b7de2" },
    cardmatch: { core: "#84a6c7", crystal: "#84a6c7", red: "#b26a6a", yellow: "#b786ad", green: "#419c5f", blue: "#4d8d8d" },
    card: { core: "#84a6c7", crystal: "#84a6c7", red: "#b26a6a", yellow: "#b786ad", green: "#419c5f", blue: "#4d8d8d" },
    graphite: { core: "#6982b8", crystal: "#6982b8", red: "#b65b70", yellow: "#b48c42", green: "#3d9b79", blue: "#557fd6" },
    midnight: { core: "#566ed4", crystal: "#566ed4", red: "#c34f69", yellow: "#c69430", green: "#2b9d73", blue: "#4a74dd" },
    forest: { core: "#4f8f9c", crystal: "#4f8f9c", red: "#b45a62", yellow: "#b89a43", green: "#2d9a66", blue: "#3d73b8" },
    ember: { core: "#c66a4b", crystal: "#c66a4b", red: "#cf5664", yellow: "#c98a33", green: "#4e9a72", blue: "#4d74c9" },
    violet: { core: "#7761c5", crystal: "#7761c5", red: "#c15a7f", yellow: "#bc8f3d", green: "#4b9c82", blue: "#5b7ed6" },
    ocean: { core: "#4d8fc2", crystal: "#4d8fc2", red: "#bd5c6c", yellow: "#c39932", green: "#2f9a82", blue: "#3e79cc" },
  };

  function ensureMounted() {
    if (state.mounted) {
      return;
    }
    const host = document.body || document.documentElement;
    if (!host) {
      return;
    }
    host.insertAdjacentHTML(
      "beforeend",
      `
      <aside id="sstLab" aria-label="Speed Streak" hidden>
        <div id="sstLabTouch" hidden>
          <button type="button" data-sst-touch="pause">Pause</button>
          <button type="button" data-sst-touch="drain">Time Drain</button>
          <button type="button" data-sst-touch="later">Review Later</button>
        </div>
        <div id="sstLabSaved" hidden></div>
        <div id="sstLabRace" hidden>
          <span>You</span><div class="sst-race-track"><i></i></div>
          <span>Best</span><div class="sst-race-track best"><i></i></div>
        </div>
      </aside>
      <div id="speed-streak-card-timer" class="hidden">
        <div id="sstBalance" hidden>
          <div class="balance-line"><span id="sstMode"></span><strong id="sstAmount"></strong><span id="sstChange"></span></div>
          <div class="balance-track"><i></i><b></b></div>
        </div>
        <div class="sst-head">
          <div class="sst-track">
            <canvas id="sstCanvas" class="sst-canvas" aria-hidden="true"></canvas>
            <div id="sstFill" class="sst-fill"></div>
          </div>
          <div id="sstValue" class="sst-value">--</div>
        </div>
      </div>
      `
    );
    document.getElementById("sstLabTouch").addEventListener("click", (event) => {
      const button = event.target.closest("button[data-sst-touch]");
      if (button && state.data?.labTouch && typeof pycmd === "function") {
        pycmd(`speed-streak:lab-touch:${button.dataset.sstTouch}:${state.data.currentCardId}`);
      }
    });
    state.mounted = true;
  }

  function clamp(value, min, max) {
    return Math.max(min, Math.min(max, value));
  }

  function setText(node, value) {
    if (!node) {
      return;
    }
    const next = String(value ?? "");
    if (node.textContent !== next) {
      node.textContent = next;
    }
  }

  function setStyleProperty(node, property, value) {
    if (!node) {
      return;
    }
    const next = String(value ?? "");
    if (node.style.getPropertyValue(property) !== next) {
      node.style.setProperty(property, next);
    }
  }

  function getVisualMode(data) {
    const normalized = String(data?.visualMode || "").trim().toLowerCase();
    if (normalized === "lightweight_rows" || normalized === "rows") {
      return "lightweight_rows";
    }
    const legacy = String(data?.renderMode || "").trim().toLowerCase();
    if (legacy === "lightweight_rows" || legacy === "rows") {
      return "lightweight_rows";
    }
    return "sphere";
  }

  function setSmoothTimerProgress(root, ratio, remainingMs, signature, active) {
    if (!root) {
      return;
    }
    const progress = clamp(Number(ratio || 0), 0, 1);
    if (!active || remainingMs <= 0) {
      state.timerVisualSignature = "";
      setStyleProperty(root, "--sst-transition-ms", "0ms");
      setStyleProperty(root, "--sst-progress", `${progress}`);
      return;
    }
    if (signature === state.timerVisualSignature) {
      return;
    }
    state.timerVisualSignature = signature;
    setStyleProperty(root, "--sst-transition-ms", "0ms");
    setStyleProperty(root, "--sst-progress", `${progress}`);
    window.requestAnimationFrame(() => {
      if (signature !== state.timerVisualSignature) {
        return;
      }
      setStyleProperty(root, "--sst-transition-ms", `${Math.max(0, Math.round(remainingMs))}ms`);
      setStyleProperty(root, "--sst-progress", "0");
    });
  }

  function parseTimerColor(color) {
    const text = String(color || "").trim();
    const rgbMatch = text.match(/^rgba?\(([^)]+)\)$/i);
    if (rgbMatch) {
      const parts = rgbMatch[1].split(",").map((part) => Number(part.trim()));
      return [clamp(parts[0] || 0, 0, 255) / 255, clamp(parts[1] || 0, 0, 255) / 255, clamp(parts[2] || 0, 0, 255) / 255, 1];
    }
    const normalized = normalizeHexColor(text) || "#7fb0ff";
    return [
      Number.parseInt(normalized.slice(1, 3), 16) / 255,
      Number.parseInt(normalized.slice(3, 5), 16) / 255,
      Number.parseInt(normalized.slice(5, 7), 16) / 255,
      1,
    ];
  }

  function parseTimerRgb(color, fallback) {
    if (Array.isArray(color) && color.length >= 3) {
      return [
        clamp(Number(color[0] || 0), 0, 255) / 255,
        clamp(Number(color[1] || 0), 0, 255) / 255,
        clamp(Number(color[2] || 0), 0, 255) / 255,
      ];
    }
    const parsed = parseTimerColor(color || fallback);
    return parsed.slice(0, 3);
  }

  function createShader(gl, type, source) {
    const shader = gl.createShader(type);
    gl.shaderSource(shader, source);
    gl.compileShader(shader);
    if (!gl.getShaderParameter(shader, gl.COMPILE_STATUS)) {
      throw new Error(gl.getShaderInfoLog(shader) || "WebGL shader compile failed.");
    }
    return shader;
  }

  function createTimerBarProgram(gl) {
    const vertex = createShader(gl, gl.VERTEX_SHADER, `
      attribute vec2 a_position;
      void main() {
        gl_Position = vec4(a_position, 0.0, 1.0);
      }
    `);
    const fragment = createShader(gl, gl.FRAGMENT_SHADER, `
      precision mediump float;
      uniform vec2 u_resolution;
      uniform float u_progress;
      uniform vec4 u_color;
      uniform float u_use_ramp;
      uniform vec3 u_ramp_green;
      uniform vec3 u_ramp_yellow;
      uniform vec3 u_ramp_red;
      void main() {
        vec2 uv = gl_FragCoord.xy / u_resolution;
        float progress = clamp(u_progress, 0.0, 1.0);
        float edgeWidth = max(0.75 / u_resolution.x, 0.0005);
        float fill = 1.0 - smoothstep(progress - edgeWidth, progress + edgeWidth, uv.x);
        vec3 lowerRamp = mix(u_ramp_red, u_ramp_yellow, clamp(progress * 2.0, 0.0, 1.0));
        vec3 upperRamp = mix(u_ramp_yellow, u_ramp_green, clamp((progress - 0.5) * 2.0, 0.0, 1.0));
        vec3 rampColor = mix(lowerRamp, upperRamp, step(0.5, progress));
        vec3 displayColor = mix(u_color.rgb, rampColor, u_use_ramp);
        gl_FragColor = vec4(displayColor, u_color.a * fill);
      }
    `);
    const program = gl.createProgram();
    gl.attachShader(program, vertex);
    gl.attachShader(program, fragment);
    gl.linkProgram(program);
    if (!gl.getProgramParameter(program, gl.LINK_STATUS)) {
      throw new Error(gl.getProgramInfoLog(program) || "WebGL timer bar link failed.");
    }
    return program;
  }

  function ensureTimerBarRenderer() {
    const canvas = document.getElementById("sstCanvas");
    if (!canvas) {
      return null;
    }
    if (state.timerWebgl?.canvas === canvas && state.timerWebgl.gl) {
      return state.timerWebgl;
    }
    try {
      const gl = canvas.getContext("webgl", { alpha: true, antialias: true, premultipliedAlpha: false });
      if (!gl) {
        return null;
      }
      const program = createTimerBarProgram(gl);
      const buffer = gl.createBuffer();
      gl.bindBuffer(gl.ARRAY_BUFFER, buffer);
      gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 1, -1, -1, 1, 1, 1]), gl.STATIC_DRAW);
      const renderer = {
        canvas,
        gl,
        program,
        buffer,
        positionLocation: gl.getAttribLocation(program, "a_position"),
        resolutionLocation: gl.getUniformLocation(program, "u_resolution"),
        progressLocation: gl.getUniformLocation(program, "u_progress"),
        colorLocation: gl.getUniformLocation(program, "u_color"),
        useRampLocation: gl.getUniformLocation(program, "u_use_ramp"),
        rampGreenLocation: gl.getUniformLocation(program, "u_ramp_green"),
        rampYellowLocation: gl.getUniformLocation(program, "u_ramp_yellow"),
        rampRedLocation: gl.getUniformLocation(program, "u_ramp_red"),
        frameId: 0,
        timer: null,
        animationSignature: "",
        resizeObserver: null,
        needsResize: true,
        cssWidth: 0,
        cssHeight: 0,
        bufferWidth: 1,
        bufferHeight: 1,
        dpr: 0,
      };
      if (typeof ResizeObserver === "function") {
        renderer.resizeObserver = new ResizeObserver((entries) => {
          const rect = entries[0]?.contentRect;
          if (rect) {
            renderer.cssWidth = Math.max(1, Number(rect.width || 0));
            renderer.cssHeight = Math.max(1, Number(rect.height || 0));
          }
          renderer.needsResize = true;
          if (renderer.timer && !renderer.frameId) {
            renderer.frameId = window.requestAnimationFrame(() => drawTimerBarFrame(renderer));
          }
        });
        renderer.resizeObserver.observe(canvas);
      }
      gl.enable(gl.BLEND);
      gl.blendFunc(gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA);
      state.timerWebgl = renderer;
      return renderer;
    } catch (_error) {
      return null;
    }
  }

  function resizeTimerBarCanvas(renderer) {
    const canvas = renderer.canvas;
    const dpr = clamp(window.devicePixelRatio || 1, 1, 2);
    if (!renderer.needsResize && renderer.dpr === dpr) {
      return { bufferWidth: renderer.bufferWidth, bufferHeight: renderer.bufferHeight };
    }
    let width = Number(renderer.cssWidth || 0);
    let height = Number(renderer.cssHeight || 0);
    if (width <= 1 || height <= 1) {
      const rect = canvas.getBoundingClientRect();
      width = Math.max(1, Number(rect.width || canvas.offsetWidth || 1));
      height = Math.max(1, Number(rect.height || canvas.offsetHeight || 1));
    }
    const nextWidth = Math.max(1, Math.round(width * dpr));
    const nextHeight = Math.max(1, Math.round(height * dpr));
    if (canvas.width !== nextWidth || canvas.height !== nextHeight) {
      canvas.width = nextWidth;
      canvas.height = nextHeight;
    }
    renderer.cssWidth = width;
    renderer.cssHeight = height;
    renderer.bufferWidth = nextWidth;
    renderer.bufferHeight = nextHeight;
    renderer.dpr = dpr;
    renderer.needsResize = false;
    renderer.gl.viewport(0, 0, nextWidth, nextHeight);
    return { bufferWidth: nextWidth, bufferHeight: nextHeight };
  }

  function drawTimerBarFrame(renderer) {
    renderer.frameId = 0;
    const timer = renderer.timer;
    if (!timer) {
      return;
    }
    const { bufferWidth, bufferHeight } = resizeTimerBarCanvas(renderer);
    let progress = clamp(Number(timer.progress || 0), 0, 1);
    if (timer.active && timer.total > 0 && timer.deadlineEpochMs > 0) {
      progress = clamp((timer.deadlineEpochMs - Date.now()) / timer.total, 0, 1);
    }
    const color = timer.color;
    const gl = renderer.gl;
    gl.clearColor(0, 0, 0, 0);
    gl.clear(gl.COLOR_BUFFER_BIT);
    gl.useProgram(renderer.program);
    gl.bindBuffer(gl.ARRAY_BUFFER, renderer.buffer);
    gl.enableVertexAttribArray(renderer.positionLocation);
    gl.vertexAttribPointer(renderer.positionLocation, 2, gl.FLOAT, false, 0, 0);
    gl.uniform2f(renderer.resolutionLocation, bufferWidth, bufferHeight);
    gl.uniform1f(renderer.progressLocation, progress);
    gl.uniform4f(renderer.colorLocation, color[0], color[1], color[2], color[3]);
    gl.uniform1f(renderer.useRampLocation, timer.rampColors ? 1 : 0);
    const rampGreen = timer.rampColors?.green || color;
    const rampYellow = timer.rampColors?.yellow || color;
    const rampRed = timer.rampColors?.red || color;
    gl.uniform3f(renderer.rampGreenLocation, rampGreen[0], rampGreen[1], rampGreen[2]);
    gl.uniform3f(renderer.rampYellowLocation, rampYellow[0], rampYellow[1], rampYellow[2]);
    gl.uniform3f(renderer.rampRedLocation, rampRed[0], rampRed[1], rampRed[2]);
    gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
    if (timer.active && progress > 0) {
      renderer.frameId = window.requestAnimationFrame(() => drawTimerBarFrame(renderer));
    } else {
      renderer.frameId = 0;
    }
  }

  function stopTimerBarWebgl() {
    const renderer = state.timerWebgl;
    if (!renderer) {
      return;
    }
    if (renderer.frameId) {
      window.cancelAnimationFrame(renderer.frameId);
      renderer.frameId = 0;
    }
    renderer.timer = null;
    renderer.animationSignature = "";
  }

  function syncTimerBarWebgl(root, timer, color, progress, active, signature, deadlineEpochMs, rampColors = null) {
    const renderer = ensureTimerBarRenderer();
    if (!renderer) {
      root?.classList.remove("webgl-timer-ready");
      return;
    }
    root?.classList.add("webgl-timer-ready");
    const nextSignature = String(signature || "");
    const signatureChanged = nextSignature !== renderer.animationSignature;
    renderer.timer = {
      color: parseTimerColor(color),
      progress,
      active: Boolean(active),
      total: Number(timer?.total || 0),
      deadlineEpochMs: Number(deadlineEpochMs || 0),
      rampColors: rampColors ? {
        green: parseTimerRgb(rampColors.green, "#65f0c2"),
        yellow: parseTimerRgb(rampColors.yellow, "#ffd978"),
        red: parseTimerRgb(rampColors.red, "#ff6f96"),
      } : null,
    };
    if (signatureChanged && renderer.frameId) {
      window.cancelAnimationFrame(renderer.frameId);
      renderer.frameId = 0;
    }
    renderer.animationSignature = nextSignature;
    if (!renderer.timer.active && renderer.frameId) {
      window.cancelAnimationFrame(renderer.frameId);
      renderer.frameId = 0;
    }
    if (signatureChanged || !renderer.frameId || !renderer.timer.active) {
      drawTimerBarFrame(renderer);
    }
  }

  function getRenderMode(data) {
    const normalized = String(data?.renderMode || "classic").trim().toLowerCase();
    if (normalized === "ultra_low_resource") {
      return "ultra_low_resource";
    }
    return normalized === "low_resource" ? "low_resource" : "classic";
  }

  function getTimerStepMs(data) {
    const explicit = Math.max(0, Number(data?.timerDisplayStepMs || 0));
    if (explicit) {
      return explicit;
    }
    if (getVisualMode(data) === "lightweight_rows") {
      return 100;
    }
    return getRenderMode(data) === "ultra_low_resource" ? 500 : 100;
  }

  function stopTimerLoop() {
    if (state.timerLoopId) {
      window.clearTimeout(state.timerLoopId);
      state.timerLoopId = 0;
    }
  }

  function timerLoopSignature(data) {
    const phase = String(data?.phase || "idle");
    return [
      getTimerStepMs(data),
      phase,
      Number(data?.phaseStartEpochMs || 0),
      Number(data?.phaseLimitMs || 0),
      Number(data?.paused || 0),
      Number(data?.timeDrainAutoPaused || 0),
      Number(data?.firstCardFree || 0),
      Number(data?.enabled || 0),
      Number(data?.visualsEnabled || 0),
      Number(data?.showCardTimer || 0),
    ].join("|");
  }

  function needsLiveTimerLoop(data) {
    if (!data || !Number(data.enabled || 0) || !Number(data.visualsEnabled || 0) || !Number(data.showCardTimer || 0)) {
      return false;
    }
    const phase = String(data.phase || "idle");
    if (phase !== "question" && phase !== "answer") {
      return false;
    }
    if (Boolean(data.paused) || Boolean(data.timeDrainAutoPaused)) {
      return false;
    }
    if (Boolean(data.firstCardFree)) {
      return false;
    }
    return Number(data.phaseLimitMs || 0) > 0;
  }

  function nextTimerLoopDelayMs(data) {
    if (data.bankMs != null || data.paceMs != null) return 60;
    const stepMs = Math.max(1, getTimerStepMs(data));
    const anchorMs = Number(data?.timerDisplayNowEpochMs || 0);
    if (!anchorMs) {
      return stepMs;
    }
    const elapsed = Math.max(0, Date.now() - anchorMs);
    const remainder = elapsed % stepMs;
    const delay = remainder === 0 ? stepMs : stepMs - remainder;
    return Math.max(16, delay);
  }

  function scheduleTimerLoop() {
    if (!state.data || state.timerLoopId) {
      return;
    }
    state.timerLoopId = window.setTimeout(() => {
      state.timerLoopId = 0;
      if (!state.data) {
        return;
      }
      renderTimerState(state.data);
      if (needsLiveTimerLoop(state.data)) {
        scheduleTimerLoop();
      }
    }, nextTimerLoopDelayMs(state.data));
  }

  function syncTimerLoop() {
    if (!state.data || !needsLiveTimerLoop(state.data)) {
      state.timerLoopSignature = "";
      stopTimerLoop();
      return;
    }
    const signature = timerLoopSignature(state.data);
    if (signature !== state.timerLoopSignature) {
      state.timerLoopSignature = signature;
      stopTimerLoop();
    }
    scheduleTimerLoop();
  }

  function computeSharedRemainingMs(data) {
    const baseRemaining = Math.max(0, Number(data?.timerDisplayRemainingMs || 0));
    const anchorMs = Number(data?.timerDisplayNowEpochMs || 0);
    const stepMs = Math.max(1, getTimerStepMs(data));
    if (!anchorMs || baseRemaining <= 0) {
      return baseRemaining;
    }
    const elapsed = Math.max(0, Date.now() - anchorMs);
    const elapsedSteps = Math.floor(elapsed / stepMs);
    return Math.max(0, baseRemaining - (elapsedSteps * stepMs));
  }

  function formatTimerSecondsText(remainingMs, data) {
    const seconds = Math.max(0, Number(remainingMs || 0)) / 1000;
    return (data?.cardTimerNumberMode ?? data?.timerNumberMode) === "seconds" ? String(Math.ceil(seconds)) : seconds.toFixed(1);
  }

  function computeTimer(data) {
    const phase = data.phase || "idle";
    const limit = Number(data.phaseLimitMs || 0);
    const free = Boolean(data.firstCardFree);
    const phasePolicyLimit = phase === "question"
      ? Number(data.timerPolicyQuestionLimitMs ?? -1)
      : Number(data.timerPolicyAnswerLimitMs ?? -1);
    const untimed = Boolean(data.answerTimerPaused) || String(data.timerPolicyMode || "") === "no_timeout" || phasePolicyLimit === 0;
    const paused = Boolean(data.paused);
    const autoPaused = Boolean(data.timeDrainAutoPaused);

    if (!data.enabled || !data.visualsEnabled || !data.showCardTimer || phase === "idle" || !Number(data.phaseStartEpochMs || 0)) {
      return { visible: false };
    }
    if (free) {
      return { visible: true, free: true, untimed: false, phase, paused: false, autoPaused: false, remaining: 0, total: 0, secondsText: "0.0" };
    }
    if (untimed && !limit) {
      return { visible: true, free: false, untimed: true, phase, paused: false, autoPaused: false, remaining: 0, total: 0, secondsText: "0.0" };
    }
    if (!limit) {
      return { visible: true, free: true, untimed: false, phase, paused: false, autoPaused: false, remaining: 0, total: 0, secondsText: "0.0" };
    }
    const remaining = paused || autoPaused
      ? Math.max(0, Number(data.timerDisplayRemainingMs || 0))
      : computeSharedRemainingMs(data);
    if (paused) {
      return {
        visible: true,
        free: false,
        untimed: false,
        phase,
        paused: true,
        autoPaused: false,
        remaining,
        total: limit,
        secondsText: formatTimerSecondsText(remaining, data),
      };
    }
    if (autoPaused) {
      return {
        visible: true,
        free: false,
        untimed: false,
        phase,
        paused: false,
        autoPaused: true,
        remaining,
        total: limit,
        secondsText: formatTimerSecondsText(remaining, data),
      };
    }
    return {
      visible: true,
      free: false,
      untimed: false,
      phase,
      paused: false,
      autoPaused: false,
      remaining,
      total: limit,
      secondsText: formatTimerSecondsText(remaining, data),
    };
  }

  function blendRgb(a, b, t) {
    const r = Math.round(a[0] + ((b[0] - a[0]) * t));
    const g = Math.round(a[1] + ((b[1] - a[1]) * t));
    const bl = Math.round(a[2] + ((b[2] - a[2]) * t));
    return `rgb(${r}, ${g}, ${bl})`;
  }

  function normalizeHexColor(value) {
    const raw = String(value || "").trim();
    if (!raw) {
      return "";
    }
    const withHash = raw.startsWith("#") ? raw : `#${raw}`;
    if (!/^#([0-9a-f]{3}|[0-9a-f]{6})$/i.test(withHash)) {
      return "";
    }
    if (withHash.length === 4) {
      return `#${withHash[1]}${withHash[1]}${withHash[2]}${withHash[2]}${withHash[3]}${withHash[3]}`.toLowerCase();
    }
    return withHash.toLowerCase();
  }

  function hexToRgb(hex) {
    const normalized = normalizeHexColor(hex);
    if (!normalized) {
      return [127, 176, 255];
    }
    return [
      Number.parseInt(normalized.slice(1, 3), 16),
      Number.parseInt(normalized.slice(3, 5), 16),
      Number.parseInt(normalized.slice(5, 7), 16),
    ];
  }

  function rgbToHex(rgb) {
    return `#${rgb.map((value) => clamp(Math.round(value), 0, 255).toString(16).padStart(2, "0")).join("")}`;
  }

  function adjustHex(hex, level) {
    const [r, g, b] = hexToRgb(hex);
    const amount = clamp(Number(level || 0), -1, 1);
    if (amount === 0) {
      return hex;
    }
    const target = amount > 0 ? 255 : 0;
    const mix = Math.abs(amount);
    return rgbToHex([
      r + ((target - r) * mix),
      g + ((target - g) * mix),
      b + ((target - b) * mix),
    ]);
  }

  function normalizeThemeKey(themeKey) {
    const normalized = String(themeKey || "midnight").trim().toLowerCase() || "midnight";
    return normalized === "card" ? "cardmatch" : normalized;
  }

  function themeDefaultColors(themeKey) {
    return { ...DEFAULT_CUSTOM_COLORS, ...(THEME_CUSTOM_COLOR_DEFAULTS[normalizeThemeKey(themeKey)] || {}) };
  }

  function normalizeCustomColors(customColors) {
    const normalized = {};
    if (!customColors || typeof customColors !== "object") {
      return normalized;
    }
    Object.keys(DEFAULT_CUSTOM_COLORS).forEach((key) => {
      const value = normalizeHexColor(customColors[key]);
      if (value) {
        normalized[key] = value;
      }
    });
    return normalized;
  }

  function resolveCustomColors(data) {
    return {
      ...themeDefaultColors(data?.lightPreview ? "light" : data?.appearanceMode || "midnight"),
      ...normalizeCustomColors(data?.customColors || {}),
    };
  }

  function getTimerRampColors(data) {
    if ((data.lightPreview || data.appearanceMode === "light") && !data.customTimerColors) {
      return { idle: "#538ffa", free: "#0cc49b", green: [9, 204, 162], yellow: [255, 180, 33], red: [255, 74, 109] };
    }
    if (Boolean(data?.customTimerColors)) {
      const palette = resolveCustomColors(data);
      const level = Number(data?.customTimerColorLevel || 0);
      // Limit displayed luminance against the pale timer track while preserving saved swatches.
      const accent = color => {
        const adjusted = adjustHex(color, level);
        if (!data.lightPreview && data.appearanceMode !== "light") return adjusted;
        const linear = hexToRgb(adjusted).map(channel => {
          const value = channel / 255;
          return value <= .04045 ? value / 12.92 : ((value + .055) / 1.055) ** 2.4;
        });
        const luminance = linear[0] * .2126 + linear[1] * .7152 + linear[2] * .0722;
        if (luminance <= .43) return adjusted;
        return rgbToHex(linear.map(value => {
          const scaled = value * .43 / luminance;
          return 255 * (scaled <= .0031308 ? 12.92 * scaled : 1.055 * scaled ** (1 / 2.4) - .055);
        }));
      };
      return {
        idle: accent(palette.blue),
        free: accent(palette.green),
        green: hexToRgb(accent(palette.green)),
        yellow: hexToRgb(accent(palette.yellow)),
        red: hexToRgb(accent(palette.red)),
      };
    }
    return {
      idle: "#7fb0ff",
      free: "#65f0c2",
      green: [101, 240, 194],
      yellow: [255, 217, 120],
      red: [255, 111, 150],
    };
  }

  function isTransparentColor(value) {
    if (!value) return true;
    const normalized = String(value).trim().toLowerCase();
    return normalized === "transparent" || normalized === "rgba(0, 0, 0, 0)" || normalized === "rgba(0,0,0,0)";
  }

  function detectCardBackground() {
    const selectors = ["#qa", ".card", "body", "html"];
    for (const selector of selectors) {
      const node = document.querySelector(selector);
      if (!node) continue;
      const color = window.getComputedStyle(node).backgroundColor;
      if (!isTransparentColor(color)) {
        return color;
      }
    }
    return "";
  }

  function syncSidebarBackground(data, root) {
    const probeKey = `${Number(data?.phaseStartEpochMs || 0)}|${String(data?.phase || "idle")}`;
    const now = Date.now();
    if (probeKey === state.lastBackgroundProbeKey && (now - state.lastBackgroundProbeAt) < 1000) {
      return;
    }
    state.lastBackgroundProbeKey = probeKey;
    state.lastBackgroundProbeAt = now;
    const color = detectCardBackground();
    // Session Pace sits directly on the card, which can override Anki's theme.
    const rgb = color.match(/^rgba?\((\d+),\s*(\d+),\s*(\d+)/);
    if (rgb) {
      const brightness = .299 * rgb[1] + .587 * rgb[2] + .114 * rgb[3];
      root.dataset.cardTone = brightness >= 145 ? "light" : "dark";
    } else {
      delete root.dataset.cardTone;
    }
    if (!color || color === state.lastBackground) {
      return;
    }
    state.lastBackground = color;
    if (typeof pycmd === "function") {
      pycmd(`speed-streak:card-background:${encodeURIComponent(JSON.stringify({ color }))}`);
    }
  }

  function duration(ms, signed = false) {
    const sec = Math.abs(ms) / 1000;
    const sign = !signed || sec < .05 ? "" : ms < 0 ? "−" : "+";
    if (signed && sec < 60) return sign + sec.toFixed(1) + "s";
    const n = Math.ceil(sec);
    return sign + Math.floor(n / 60) + ":" + String(n % 60).padStart(2, "0");
  }

  function renderBalance(root, data, timer) {
    const node = document.getElementById("sstBalance");
    const bank = data.bankMs != null;
    const show = timer.visible && (bank || data.paceMs != null);
    node.hidden = !show;
    root.classList.toggle("has-balance", !!show);
    if (!show) return false;
    const stopped = timer.paused || timer.autoPaused;
    const timed = !!timer.total && !data.bankExpired;
    const extra = stopped ? 0 : Math.max(0, Date.now() - (data.timerDisplayNowEpochMs || Date.now()));
    const elapsed = Number(data.paceElapsedMs || 0) + extra;
    const base = data.phaseBaseLimitMs || timer.total || 0;
    const delta = timed ? base - elapsed : 0;
    const amount = bank ? (timed ? timer.remaining : data.bankMs) : data.paceMs + delta;
    const negative = bank ? amount <= 15000 : delta < 0;
    let label = bank ? "Time bank" : "Session pace";
    let detail = stopped ? "Paused" : !timed ? (timer.free ? "Free card" : "Untimed")
      : bank ? "+12s per card" : duration(delta, true) + " this side";
    if (data.bankExpired) {
      label = "Run ended";
      detail = data.bankFinal + (data.bankRecorded && data.bankFinal ? " cards saved" : " cards") + " · Finish untimed";
    }
    setText(document.getElementById("sstMode"), label);
    setText(document.getElementById("sstAmount"), duration(amount, !bank));
    setText(document.getElementById("sstChange"), detail);
    node.classList.toggle("down", negative);
    node.classList.toggle("bank", bank);
    node.classList.toggle("empty", !!data.bankExpired);
    // Pace scales to this side, independent of how many hours are already saved.
    const span = bank ? Math.max(180000, Math.ceil(Math.max(data.bankMs, timer.total || 0) / 60000) * 60000)
                      : Math.max(1000, base, Math.abs(delta));
    node.style.setProperty("--start", bank ? "0%" : Math.min(50, 50 + 50 * delta / span) + "%");
    node.style.setProperty("--extent", (bank ? 100 * amount / span : 50 * Math.abs(delta) / span) + "%");
    node.style.setProperty("--tick", bank ? 120000 / span * 100 + "%" : "50%");
    root.classList.remove("hidden", "lab-quiet", "webgl-timer-ready");
    if (state.timerVisualSignature) stopTimerBarWebgl();
    state.timerVisualSignature = "";
    setStyleProperty(document.documentElement, "--speed-streak-card-offset", "74px");
    return true;
  }

  function renderTimerState(data) {
    const root = document.getElementById("speed-streak-card-timer");
    const value = document.getElementById("sstValue");
    const fill = document.getElementById("sstFill");
    if (!root || !value || !fill) {
      return;
    }

    const timer = computeTimer(data);
    if (renderBalance(root, data, timer)) return;
    root.classList.toggle("lab-quiet", Boolean(data.labQuiet));
    const hideNumbers = data.labQuiet || (data.cardTimerNumberMode ?? data.timerNumberMode) === "hidden" && !timer.free && !timer.untimed;
    value.style.display = hideNumbers ? "none" : "";
    if (!timer.visible) {
      state.timerVisualSignature = "";
      stopTimerBarWebgl();
      root.classList.remove("webgl-timer-ready");
      root.classList.add("hidden");
      setStyleProperty(document.documentElement, "--speed-streak-card-offset", "0px");
      return;
    }

    root.classList.remove("hidden");
    root.classList.remove("danger");
    root.classList.toggle("untimed", timer.untimed);
    root.classList.toggle("answer-paused", Boolean(timer.untimed && data.answerTimerPaused));
    root.classList.toggle("auto-paused", Boolean(timer.autoPaused));
    setStyleProperty(document.documentElement, "--speed-streak-card-offset", data.labQuiet ? "10px" : "42px");
    const animationSignature = [
      String(data.phase || "idle"),
      Number(data.phaseStartEpochMs || 0),
      Number(data.phaseLimitMs || 0),
      Number(Boolean(data.paused)),
      Number(Boolean(data.timeDrainAutoPaused)),
      Number(Boolean(timer.free)),
      Number(Boolean(timer.untimed)),
    ].join("|");
    const deadlineEpochMs = Number(data.phaseStartEpochMs || 0) + Number(data.phaseLimitMs || 0);

    if (timer.untimed) {
      const timerRamp = getTimerRampColors(data);
      setText(value, data.answerTimerPaused ? "ANSWER\nUNTIMED" : "UNTIMED");
      setSmoothTimerProgress(root, 1, 0, "", false);
      setStyleProperty(root, "--sst-color", timerRamp.idle);
      syncTimerBarWebgl(root, timer, timerRamp.idle, 1, false, animationSignature, 0);
      return;
    }

    if (timer.free) {
      const timerRamp = getTimerRampColors(data);
      setText(value, "FREE");
      setSmoothTimerProgress(root, 1, 0, "", false);
      setStyleProperty(root, "--sst-color", timerRamp.free);
      syncTimerBarWebgl(root, timer, timerRamp.free, 1, false, animationSignature, 0);
      return;
    }

    if (timer.autoPaused) {
      const timerRamp = getTimerRampColors(data);
      const ratio = timer.total ? clamp(timer.remaining / timer.total, 0, 1) : 1;
      setStyleProperty(root, "--sst-value-width", "4ch");
      setText(value, "--");
      setSmoothTimerProgress(root, ratio, 0, "", false);
      setStyleProperty(root, "--sst-color", timerRamp.yellow);
      syncTimerBarWebgl(root, timer, timerRamp.yellow, ratio, false, animationSignature, 0, timerRamp);
      return;
    }

    const timerRamp = getTimerRampColors(data);
    const ratio = timer.total ? clamp(timer.remaining / timer.total, 0, 1) : 0;
    const maxLabelSeconds = Math.max(Number(timer.total || 0) / 1000, Number(timer.secondsText || 0));
    const labelWidth = Math.max(4, `${maxLabelSeconds.toFixed(1)}s`.length);
    const warningMs = Math.max(1000, Number(data?.countdownWarningSeconds || 3) * 1000);
    const danger = timer.remaining > 0 && timer.remaining <= warningMs;
    const blendTarget = ratio > 0.5 ? timerRamp.yellow : timerRamp.red;
    const blendStart = ratio > 0.5 ? timerRamp.green : timerRamp.yellow;
    const localT = ratio > 0.5 ? (1 - ratio) / 0.5 : (0.5 - ratio) / 0.5;
    // Pass through lime on light surfaces to avoid a muddy olive midpoint.
    const color = blendStart === timerRamp.green && (data.lightPreview || data.appearanceMode === "light") && !data.customTimerColors
      ? (localT < .5 ? blendRgb(blendStart, [152, 209, 57], localT * 2) : blendRgb([152, 209, 57], blendTarget, localT * 2 - 1))
      : blendRgb(blendStart, blendTarget, clamp(localT, 0, 1));

    setStyleProperty(root, "--sst-value-width", `${labelWidth}ch`);
    setText(value, `${timer.secondsText}s`);
    setStyleProperty(root, "--sst-color", color);
    syncTimerBarWebgl(
      root,
      timer,
      color,
      ratio,
      !timer.paused && !timer.autoPaused && timer.remaining > 0,
      animationSignature,
      deadlineEpochMs,
      timerRamp,
    );
    setSmoothTimerProgress(
      root,
      ratio,
      timer.remaining,
      `${String(data.phase || "")}|${Number(data.phaseStartEpochMs || 0)}|${Number(data.phaseLimitMs || 0)}|${Number(data.paused || 0)}|${Number(data.timeDrainAutoPaused || 0)}`,
      !timer.paused && !timer.autoPaused && timer.remaining > 0
    );
    root.classList.toggle("danger", danger);
  }

  function renderLab(data) {
    const lab = document.getElementById("sstLab");
    const show = Boolean(data.enabled && (data.labTouch || data.labSavedMs != null));
    lab.hidden = !show;
    if (!show) return;
    const touch = document.getElementById("sstLabTouch");
    touch.hidden = !data.labTouch;
    if (!touch.hidden) {
      const [pause, drain, later] = touch.querySelectorAll("button");
      setText(pause, data.paused ? "▶  Resume" : "Ⅱ  Pause");
      pause.setAttribute("aria-pressed", String(!!data.paused));
      pause.disabled = !data.visualsEnabled || !data.phaseLimitMs || (data.noPauseMode && !data.paused);
      for (const [button, flag] of [[drain, data.timeDrainFlag], [later, data.reviewLaterFlag]]) {
        button.disabled = !flag;
        const color = data.flagPalette?.[flag] || "#3872bd";
        button.style.setProperty("--button-fill", color);
        const rgb = color.match(/^#([a-f0-9]{6})$/i);
        const [r,g,b] = (rgb ? rgb[1] : "3872bd").match(/../g).map(hex => {
          const v = parseInt(hex, 16) / 255;
          return v < .04045 ? v / 12.92 : ((v + .055) / 1.055) ** 2.4;
        });
        button.style.setProperty("--button-ink", r*.2126 + g*.7152 + b*.0722 > .18 ? "#07101c" : "#ffffff");
        button.setAttribute("aria-pressed", String(Boolean(flag && flag === data.currentCardFlag)));
      }
    }
    const saved = document.getElementById("sstLabSaved");
    saved.hidden = data.labSavedMs == null;
    const racing = data.labRaceBestMs != null;
    if (!saved.hidden) {
      const best = racing ? ` · Best ${(data.labRaceBestMs / 1000).toFixed(1)} s` : "";
      setText(saved, `${(data.labSavedMs / 1000).toFixed(1)} s saved${best}`);
    }
    const race = document.getElementById("sstLabRace");
    race.hidden = !racing;
    if (racing) {
      const scale = Math.max(1000, Math.abs(data.labSavedMs), data.labRaceBestMs);
      const snakes = race.querySelectorAll("i");
      snakes[0].style.width = `${100 * Math.max(0,data.labSavedMs) / scale}%`;
      snakes[1].style.width = `${100 * data.labRaceBestMs / scale}%`;
    }
  }

  function render(data) {
    ensureMounted();
    const root = document.getElementById("speed-streak-card-timer");
    const value = document.getElementById("sstValue");
    const fill = document.getElementById("sstFill");
    if (!root || !value || !fill) {
      return;
    }

    state.data = data;
    const light = data.lightPreview || data.appearanceMode === "light";
    root.classList.toggle("sst-light", Boolean(light));
    document.getElementById("sstLab")?.classList.toggle("sst-light", Boolean(light));
    renderLab(data);
    syncSidebarBackground(data, root);
    renderTimerState(data);
  }

  window.SpeedStreakCardTimer = {
    receiveState(nextState) {
      ensureMounted();
      render(nextState);
      syncTimerLoop();
    },
    hide() {
      const lab = document.getElementById("sstLab");
      if (lab) lab.hidden = true;
      state.data = null;
      state.timerLoopSignature = "";
      state.timerVisualSignature = "";
      stopTimerLoop();
      stopTimerBarWebgl();
      setStyleProperty(document.documentElement, "--speed-streak-card-offset", "0px");
      const root = document.getElementById("speed-streak-card-timer");
      if (root) {
        root.classList.add("hidden");
      }
    },
  };

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", ensureMounted, { once: true });
  } else {
    ensureMounted();
  }
})();
