(() => {
  'use strict';

  function create(trigger) {
    const reader = document.createElement('dialog');
    reader.className = 'kids-reader';
    reader.setAttribute('aria-label', 'Kids’ reading');
    reader.innerHTML = `
      <header>
        <button id="kids-close" aria-label="Close kids’ reading" title="Close">
          <svg viewBox="0 0 24 24"><path d="M5 5l14 14M19 5L5 19"/></svg>
        </button>
        <label class="kids-reference">
          <span></span>
          <svg viewBox="0 0 24 24"><path d="M6 9l6 6 6-6"/></svg>
          <select id="kids-jump" aria-label="Jump to verse"></select>
        </label>
        <div class="kids-size">
          <button id="kids-smaller" aria-label="Smaller text">A−</button>
          <button id="kids-larger" aria-label="Larger text">A+</button>
        </div>
        <button id="kids-full" aria-label="Full screen">
          <svg viewBox="0 0 24 24"><path d="M3 9V3h6m6 0h6v6m0 6v6h-6m-6 0H3v-6"/></svg>
        </button>
      </header>
      <div id="kids-stage" role="group" tabindex="-1" autofocus aria-label="Tap the left half to go back or the right half to advance">
        <div id="kids-page"></div>
      </div>
      <footer>
        <button id="kids-back" aria-label="Previous word">
          <svg viewBox="0 0 24 24"><path d="M15 5l-7 7 7 7"/></svg>Back
        </button>
        <div class="kids-progress">
          <progress aria-label="Daily reading progress"></progress>
          <span></span>
        </div>
        <button id="kids-next" aria-label="Next word">
          <span>Next</span><svg viewBox="0 0 24 24"><path d="M9 5l7 7-7 7"/></svg>
        </button>
      </footer>`;
    document.body.append(reader);
    const el = id => reader.querySelector('#kids-' + id);
    const stage = el('stage');
    const page = el('page');
    const jump = el('jump');
    const full = el('full');
    const progress = reader.querySelector('progress');
    const sizes = [0.72, 0.86, 1, 1.18, 1.4, 1.65];
    let size = 2;
    let verses, total, position, bookmark;
    let current, words, pages, visiblePage, active;
    let ownsFullscreen = false;
    let gameFrame, held;
    try {
      const saved = Number(localStorage.getItem('cfm-kids-size') ?? size);
      if (sizes[saved]) size = saved;
    } catch { /* Storage is optional. */ }

    function setReading(reading, date, version) {
      total = 0;
      verses = [];
      for (const verse of reading) {
        // Keep separated closing quotes with the word they belong to.
        const tokens = verse.text.trim().replace(/\s+([’”.,!?]+)(?=\s|$)/gu, '$1').match(/\S+/g);
        if (!tokens || !/[\p{L}\p{N}]/u.test(verse.text)) continue;
        const reference = `${verse.bookDisplay} ${verse.chapter}:${verse.verse}`;
        verses.push({ reference, tokens, start: total });
        total += tokens.length;
      }
      bookmark = 'cfm-kids:' + date + ':' + version;
      trigger.hidden = !total;
    }

    // Measure the browser's actual line breaks once per verse or size change.
    // Split whole lines evenly so the last page isn't just one leftover word.
    function layout() {
      if (!reader.open || !stage.clientWidth) return;
      page.style.setProperty('--scale', sizes[size]);
      page.style.removeProperty('font-size');
      if (position === total) return;
      page.replaceChildren(...words);
      const margin = parseFloat(getComputedStyle(words[0]).marginLeft);
      const width = Math.max(...words.map(word => word.offsetWidth)) + 2 * margin;
      if (width > page.clientWidth) {
        page.style.fontSize = parseFloat(getComputedStyle(page).fontSize) * (page.clientWidth - 2) / width + 'px';
      }
      const lines = [];
      let top;
      words.forEach((word, i) => {
        if (word.offsetTop !== top) {
          lines.push(i);
          top = word.offsetTop;
        }
      });
      const capacity = Math.max(1, Math.floor((stage.clientHeight - 1) / parseFloat(getComputedStyle(page).lineHeight)));
      const count = Math.ceil(lines.length / capacity);
      pages = Array.from({length: count}, (_, i) => lines[Math.round(i * lines.length / count)]);
      visiblePage = -1;
      showWord();
    }

    function showWord() {
      const index = position - current.start;
      const n = pages.findLastIndex(start => start <= index);
      if (n !== visiblePage) {
        visiblePage = n;
        const visible = words.slice(pages[n], pages[n + 1]);
        page.replaceChildren(...visible);
        stage.setAttribute('aria-label', current.reference + ' — ' + visible.map(word => word.textContent).join(' '));
      }
      active?.removeAttribute('aria-current');
      active = words[index];
      active.setAttribute('aria-current', 'true');
    }

    function go(index) {
      position = Math.max(0, Math.min(index, total));
      const finished = position === total;
      progress.value = Math.min(position + 1, total);
      progress.nextElementSibling.textContent = finished ? 'Complete' : `${position + 1} / ${total}`;
      el('back').disabled = position === 0;
      const next = finished ? 'Read again' : position === total - 1 ? 'Finish' : 'Next';
      el('next').firstElementChild.textContent = next;
      el('next').setAttribute('aria-label', next === 'Next' ? 'Next word' : next);
      try {
        if (finished || !position) localStorage.removeItem(bookmark);
        else localStorage.setItem(bookmark, position);
      } catch { /* Keep reading even when storage is unavailable. */ }

      if (finished) {
        current = null;
        page.style.removeProperty('font-size');
        page.textContent = 'Well done!';
        stage.setAttribute('aria-label', 'Reading complete');
        return;
      }
      const verse = verses.findLast(v => v.start <= position);
      if (current === verse) return showWord();
      current = verse;
      jump.value = verse.start;
      jump.parentElement.querySelector('span').textContent = verse.reference;
      words = verse.tokens.map((token, i) => {
        const word = document.createElement('span');
        word.textContent = token;
        word.dataset.index = verse.start + i;
        return word;
      });
      layout();
    }

    function step(direction) {
      if (position < total || direction < 0) go(position + direction);
    }

    function updateSizeButtons() {
      el('smaller').disabled = size === 0;
      el('larger').disabled = size === sizes.length - 1;
    }

    function resize(delta) {
      size += delta;
      updateSizeButtons();
      try { localStorage.setItem('cfm-kids-size', size); } catch {}
      layout();
    }

    // A paired keyboard remote uses the same keys as Word Glow.
    reader.addEventListener('keydown', event => {
      if (event.altKey || event.metaKey || event.ctrlKey || event.target === jump) return;
      const key = event.key;
      if (event.target.closest('button') && [' ', 'Enter'].includes(key)) return;
      if (['ArrowLeft', 'ArrowRight', ' ', 'Enter'].includes(key)) {
        event.preventDefault();
        if (!event.repeat) {
          if (position === total && key === 'Enter') go(0);
          else step(key === 'ArrowLeft' ? -1 : 1);
        }
      }
    });

    // Standard gamepads report held buttons each frame. Advance only on press.
    function pollPad() {
      let pad;
      try {
        pad = navigator.getGamepads().find(p => p?.mapping === 'standard');
      } catch { return; } // The browser can deny gamepad access.
      const pressed = n => pad?.buttons[n]?.pressed;
      const direction = pressed(14) || pressed(1) ? -1 : pressed(15) || pressed(0) ? 1 : 0;
      if (direction && direction !== held && document.hasFocus() && document.activeElement !== jump) step(direction);
      held = direction;
      gameFrame = requestAnimationFrame(pollPad);
    }

    let holdTimer, jumped = false;
    function cancelHold() {
      clearTimeout(holdTimer);
    }
    reader.addEventListener('pointerdown', event => {
      cancelHold();
      if (!event.isPrimary || event.button !== 0) return;
      jumped = false;
      const word = event.target.closest('[data-index]');
      if (!word) return;
      word.setPointerCapture(event.pointerId);
      holdTimer = setTimeout(() => {
        if (!reader.open || !page.contains(word)) return;
        jumped = true;
        go(Number(word.dataset.index));
      }, 450);
    });
    reader.addEventListener('pointerup', cancelHold);
    reader.addEventListener('pointercancel', cancelHold);
    reader.addEventListener('lostpointercapture', cancelHold);
    reader.addEventListener('close', cancelHold);
    window.addEventListener('blur', cancelHold);
    stage.addEventListener('contextmenu', event => event.preventDefault());
    reader.addEventListener('click', event => {
      if (event.target.closest('header, footer')) {
        if (event.target.closest('button') && reader.open) stage.focus();
        return;
      }
      // A completed hold can still produce a click on release.
      if (!jumped) step(event.clientX < innerWidth / 2 ? -1 : 1);
      jumped = false;
      stage.focus();
    });

    el('back').onclick = () => step(-1);
    el('next').onclick = () => position === total ? go(0) : step(1);
    el('smaller').onclick = () => resize(-1);
    el('larger').onclick = () => resize(1);
    el('close').onclick = () => reader.close();
    jump.onchange = () => {
      go(Number(jump.value));
      stage.focus();
    };

    function updateFullscreen() {
      if (!document.fullscreenElement) ownsFullscreen = false;
      full.setAttribute('aria-label', document.fullscreenElement ? 'Exit full screen' : 'Full screen');
      full.title = full.getAttribute('aria-label');
    }
    full.hidden = !document.fullscreenEnabled;
    full.onclick = async () => {
      try {
        if (document.fullscreenElement) await document.exitFullscreen();
        else {
          await document.documentElement.requestFullscreen();
          ownsFullscreen = true;
        }
      } catch { /* A browser may restrict fullscreen. The dialog still fills the window. */ }
    };
    document.addEventListener('fullscreenchange', updateFullscreen);
    new ResizeObserver(layout).observe(stage);
    trigger.onclick = () => {
      document.getElementById('audio-player')?.pause();
      jump.replaceChildren(...verses.map(v => new Option(v.reference, v.start)));
      progress.max = total;
      current = null;
      let start = 0;
      try { start = Number(localStorage.getItem(bookmark)); } catch {}
      reader.showModal();
      updateFullscreen();
      go(Number.isInteger(start) && start >= 0 && start < total ? start : 0);
      updateSizeButtons();
      held = 0;
      if (navigator.getGamepads) pollPad();
    };
    reader.addEventListener('close', () => {
      cancelAnimationFrame(gameFrame);
      if (ownsFullscreen && document.fullscreenElement) document.exitFullscreen().catch(() => {});
      trigger.focus({preventScroll:true});
    });
    return { setReading };
  }

  window.CFMKids = { create };
})();
