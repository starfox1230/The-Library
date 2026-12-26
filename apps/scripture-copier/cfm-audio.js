(() => {
  'use strict';
  const el = name => document.getElementById('audio-' + name);
  const container = document.getElementById('daily-audio');
  const player = el('player'), toggle = el('open'), panel = el('panel');
  const speed = el('speed'), recap = el('recap'), seek = el('seek');
  const key = 'cfm-audio:';
  const get = name => localStorage.getItem(key + name);
  const save = (name, value) => localStorage.setItem(key + name, value);
  let family = get('mode') === 'family';
  let selection, day, track, offset = 0, pendingPosition = null;
  const catalog = new URL('audio/2027/catalog.json', document.baseURI);
  const weeks = new Map();
  let published;

  for (const rate of [.75, 1, 1.1, 1.25, 1.4, 1.5, 1.6, 1.75, 2, 2.25, 2.5, 2.75, 3]) {
    speed.add(new Option(rate + '×', String(rate)));
  }
  speed.value = get('speed') || '1';
  if (!speed.value) speed.value = '1';
  recap.checked = get('recap') !== 'false';

  function applyRate() {
    player.defaultPlaybackRate = player.playbackRate = Number(speed.value);
  }
  speed.addEventListener('change', () => {
    applyRate();
    save('speed', speed.value);
  });

  function clock(seconds) {
    const whole = Math.max(0, Math.floor(seconds));
    return Math.floor(whole / 60) + ':' + String(whole % 60).padStart(2, '0');
  }
  function message(text = '') {
    el('status').textContent = text;
    el('status').hidden = !text;
  }
  function update() {
    if (!track) return;
    const time = pendingPosition ?? player.currentTime;
    seek.max = track.seconds - offset;
    seek.value = Math.max(0, time - offset);
    el('elapsed').textContent = clock(Number(seek.value));
    el('total').textContent = clock(Number(seek.max));
    seek.setAttribute('aria-valuetext', clock(Number(seek.value)) + ' of ' + clock(Number(seek.max)));
    el('skip').hidden = family || !recap.checked || time >= day.readingStart;
    el('play').textContent = player.paused ? '▶' : 'Ⅱ';
    el('play').setAttribute('aria-label', player.paused ? 'Play' : 'Pause');
  }
  function remember() {
    if (!track || pendingPosition !== null || !player.readyState) return;
    const time = player.currentTime;
    save('resume:' + track.revision, player.ended || time >= track.seconds - 1 ? 0 : time);
  }
  function jump(seconds) {
    if (!track) return;
    const time = Math.min(track.seconds, Math.max(offset, seconds));
    if (player.readyState) {
      pendingPosition = null;
      player.currentTime = time;
    } else pendingPosition = time;
    update();
  }
  function stop() {
    remember();
    player.pause();
    track = null;
    pendingPosition = null;
    player.removeAttribute('src');
    player.load();
  }
  async function play() {
    const active = track;
    if (!active) return;
    message();
    if (player.error) load();
    if (player.ended || player.currentTime >= track.seconds - .1) jump(offset);
    applyRate();
    try {
      await player.play();
    } catch (error) {
      if (track === active && error.name !== 'AbortError') {
        message('Could not start the recording. Check your connection and press Play again.');
      }
    }
  }
  function playPause() {
    if (player.paused) play();
    else player.pause();
  }
  function load(resume = true) {
    stop();
    message();
    const version = selection.version;
    track = day[family ? 'Family' : version];
    offset = family || recap.checked ? 0 : day.readingStart;
    const saved = Number(get('resume:' + track.revision));
    pendingPosition = resume && saved < track.seconds - 1 ? Math.max(offset, saved) : offset;
    el('reading').setAttribute('aria-pressed', String(!family));
    el('family').setAttribute('aria-pressed', String(family));
    el('recap-label').hidden = family;
    el('reference').textContent = (family ? 'Family' : version === 'KJV' ? 'KJV' : 'NRSVue') + ' · ' + day.reference;
    el('notes-title').textContent = family ? 'Read family lesson' : 'Read recap';
    el('transcript').textContent = family ? day.family : day.intro;
    el('notes').open = false;
    const url = new URL(track.file, catalog);
    url.searchParams.set('v', track.revision);
    player.preload = 'metadata';
    player.src = url.href;
    applyRate();
    update();
  }
  function expand(open) {
    panel.hidden = !open;
    toggle.setAttribute('aria-expanded', String(open));
    toggle.textContent = open ? 'Hide audio ▴' : '▶ Play audio';
    if (open) {
      load();
      play();
    } else stop();
  }
  function changeMode(next) {
    if (family === next) return;
    const playing = !player.paused;
    family = next;
    save('mode', family ? 'family' : 'reading');
    load();
    if (playing) play();
  }
  el('family').onclick = () => changeMode(true);
  el('reading').onclick = () => changeMode(false);
  recap.onchange = () => {
    save('recap', recap.checked);
    offset = recap.checked ? 0 : day.readingStart;
    jump(offset);
    save('resume:' + track.revision, offset);
  };
  el('back').onclick = () => jump((pendingPosition ?? player.currentTime) - 10);
  el('next').onclick = () => jump((pendingPosition ?? player.currentTime) + 10);
  el('start').onclick = () => jump(offset);
  el('skip').onclick = () => jump(day.readingStart);
  el('play').onclick = playPause;
  seek.oninput = () => jump(Number(seek.value) + offset);
  player.onloadedmetadata = () => {
    if (!track) return;
    applyRate();
    jump(pendingPosition ?? offset);
  };
  player.onplay = update;
  player.onpause = () => { remember(); update(); };
  player.ontimeupdate = () => { update(); remember(); };
  player.onended = () => { remember(); update(); };
  player.onerror = () => {
    if (track) message('Recording unavailable. Check your connection and press Play to retry.');
  };
  window.addEventListener('pagehide', remember);
  document.getElementById('play-quiz').addEventListener('click', () => player.pause());
  document.addEventListener('keydown', event => {
    if (!track || panel.hidden || event.defaultPrevented || event.altKey || event.metaKey || event.ctrlKey ||
        event.target.closest('input, textarea, select, [contenteditable], summary') ||
        document.querySelector('.cfm-quiz:not([hidden]), .version-modal.open, #nfc-autostart-overlay')) return;
    if (event.key === 'ArrowLeft' || event.key === 'ArrowRight') {
      event.preventDefault();
      el(event.key === 'ArrowLeft' ? 'back' : 'next').click();
    } else if (event.code === 'Space' || event.key === ' ') {
      if (event.target.closest('button, a') && !container.contains(event.target)) return;
      event.preventDefault();
      if (!event.repeat) playPause();
    }
  });

  async function json(url) {
    const response = await fetch(url, {cache: 'no-cache'});
    if (!response.ok) throw new Error('Audio list unavailable');
    return response.json();
  }
  async function select(date, week, version, retry = false) {
    if (!retry && selection?.date === date && selection.version === version) return;
    const open = !panel.hidden && selection?.date === date;
    const active = {date, week, version};
    selection = active;
    expand(false);
    day = null;
    container.hidden = !date;
    if (!date) return;
    toggle.disabled = true;
    toggle.textContent = 'Loading audio…';
    try {
      published ??= json(catalog);
      const index = await published;
      if (selection !== active) return;
      if (index.expiredThrough && date <= index.expiredThrough) {
        toggle.textContent = 'Audio expired';
        return;
      }
      const file = index[week];
      if (!file) {
        toggle.textContent = 'Audio coming soon';
        return;
      }
      if (!weeks.has(file)) weeks.set(file, json(new URL(file, catalog)));
      const result = (await weeks.get(file))[date];
      if (selection !== active) return;
      if (!result) throw new Error('Missing day');
      day = result;
      toggle.textContent = '▶ Play audio';
      toggle.disabled = false;
      if (open) {
        panel.hidden = false;
        toggle.setAttribute('aria-expanded', 'true');
        toggle.textContent = 'Hide audio ▴';
        load();
      }
    } catch {
      if (selection !== active) return;
      published = null;
      weeks.clear();
      toggle.disabled = false;
      toggle.textContent = 'Retry audio';
    }
  }
  toggle.onclick = () => {
    if (day) expand(panel.hidden);
    else select(selection.date, selection.week, selection.version, true);
  };
  window.CFMAudio = {select};
})();
