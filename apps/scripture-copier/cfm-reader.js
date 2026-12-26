document.addEventListener('DOMContentLoaded', async () => {
    const course = document.documentElement.dataset.course;
    const params = new URLSearchParams(location.search);
    // Keep existing bookmarks and NFC tags pointed at the active course.
    if (course === '2026' && !params.has('archive')) {
      location.replace('cfm-2027.html' + location.search + location.hash);
      return;
    }
    /* ===== Menu / embed ===== */
    const ddTitle = document.getElementById('dropdown-btn');
    const ddMenu = document.getElementById('dropdown-menu');
    const youtubeMenuItem = ddMenu.querySelector('.youtube-menu');
    const youtubeEntries = Array.from(ddMenu.querySelectorAll('.youtube-entry'));
    const quickYoutubeBtn = document.getElementById('quick-youtube-btn');
    const favoriteMenu = document.getElementById('favorite-menu');
    const favoriteList = document.getElementById('favorite-list');
    const favoriteMenuClose = document.getElementById('favorite-menu-close');
    const favoriteEmpty = favoriteMenu.querySelector('.empty-state');
    const favoriteCheckboxes = Array.from(document.querySelectorAll('.favorite-checkbox'));

    function closeMenu(){
      ddMenu.style.display = 'none';
      youtubeMenuItem?.classList.remove('menu-item-open');
      youtubeEntries.forEach(a => a.classList.remove('youtube-highlight'));
    }

    function openMenu(opts = {}){
      const { expandYoutube = false, highlightYoutube = false } = opts;
      closeFavoriteMenu();
      ddMenu.style.display = 'block';
      if (expandYoutube && youtubeMenuItem){
        youtubeMenuItem.classList.add('menu-item-open');
      }
      if (highlightYoutube){
        youtubeEntries.forEach(a => a.classList.add('youtube-highlight'));
      }
    }

    const favoriteStorageKey = `cfm-${course}-favorite-youtube`;
    let favoriteLinks = loadFavoritesFromStorage();

    function loadFavoritesFromStorage(){
      try {
        const saved = localStorage.getItem(favoriteStorageKey);
        if (course === '2027' && saved === null) {
          const old = JSON.parse(localStorage.getItem('cfm-2026-favorite-youtube') || '[]');
          return old.flatMap(item => {
            const title = item.title === 'Finding Christ in the Old Testament'
              ? 'Scripture Central · New Testament' : item.title;
            const match = favoriteCheckboxes.find(cb => cb.dataset.title === title);
            return match ? [{ title, href: match.dataset.href }] : [];
          });
        }
        const parsed = JSON.parse(saved || '[]');
        if (Array.isArray(parsed)) return parsed.filter(item => item && item.href);
      } catch {}
      return [];
    }

    function saveFavorites(){
      localStorage.setItem(favoriteStorageKey, JSON.stringify(favoriteLinks));
    }

    function closeFavoriteMenu(){
      favoriteMenu.classList.remove('open');
      favoriteMenu.setAttribute('aria-hidden', 'true');
    }

    function openFavoriteMenu(){
      closeMenu();
      renderFavoritesMenu();
      favoriteMenu.classList.add('open');
      favoriteMenu.setAttribute('aria-hidden', 'false');
    }

    function syncFavoriteCheckboxes(){
      favoriteCheckboxes.forEach(cb => {
        cb.checked = favoriteLinks.some(item => item.href === cb.dataset.href);
      });
    }

    function renderFavoritesMenu(){
      favoriteList.innerHTML = '';
      if (!favoriteLinks.length){
        favoriteEmpty.style.display = 'block';
        return;
      }
      favoriteEmpty.style.display = 'none';

      favoriteLinks.forEach(item => {
        const li = document.createElement('li');
        const link = document.createElement('a');
        link.href = item.href;
        link.textContent = item.title || 'Favorite link';
        link.className = 'youtube-entry';
        li.appendChild(link);
        favoriteList.appendChild(li);
      });
    }

    function updateFavoriteListFromCheckbox(cb){
      const href = cb.dataset.href;
      const title = cb.dataset.title || cb.closest('.youtube-option-row')?.querySelector('.youtube-entry')?.textContent?.trim() || 'Favorite link';

      if (cb.checked){
        if (!favoriteLinks.some(item => item.href === href)) {
          favoriteLinks.push({ href, title });
        }
      } else {
        favoriteLinks = favoriteLinks.filter(item => item.href !== href);
      }
      saveFavorites();
      renderFavoritesMenu();
    }

    ddTitle.addEventListener('click', e => {
      e.stopPropagation();
      const isOpen = ddMenu.style.display === 'block';
      isOpen ? closeMenu() : openMenu();
    });
    document.addEventListener('click', () => {
      closeMenu();
      closeFavoriteMenu();
    });
    ddMenu.addEventListener('click', e => {
      e.stopPropagation();
      const trigger = e.target.closest('.submenu-trigger');
      if (!trigger) return;
      const parentLi = trigger.parentElement;
      Array.from(parentLi.parentElement.children).forEach(sib => {
        if (sib !== parentLi) { sib.classList.remove('menu-item-open'); sib.querySelector('.menu-item-open')?.classList.remove('menu-item-open'); }
      });
      parentLi.classList.toggle('menu-item-open');
    });

    quickYoutubeBtn.addEventListener('click', e => {
      e.stopPropagation();
      if (favoriteMenu.classList.contains('open')) closeFavoriteMenu();
      else openFavoriteMenu();
    });

    favoriteMenuClose.addEventListener('click', e => {
      e.stopPropagation();
      closeFavoriteMenu();
    });

    favoriteMenu.addEventListener('click', e => e.stopPropagation());

    favoriteCheckboxes.forEach(cb => {
      cb.addEventListener('change', () => {
        updateFavoriteListFromCheckbox(cb);
      });
    });

    syncFavoriteCheckboxes();
    renderFavoritesMenu();

    const embedModal = document.getElementById('embed-modal');
    const embedIframe = document.getElementById('embed-iframe');
    const embedCloseBtn = document.getElementById('embed-close');
    function openEmbed(url){ embedIframe.src = url; embedModal.style.display='block'; closeMenu(); closeFavoriteMenu(); }
    function closeEmbed(){ embedIframe.src='about:blank'; embedModal.style.display='none'; }
    document.querySelectorAll('.embed-link').forEach(link=>{
      link.addEventListener('click', e=>{ e.preventDefault(); openEmbed(link.dataset.url); });
    });
    embedCloseBtn.addEventListener('click', closeEmbed);

    /* ===== Bible version preference ===== */
    const versionModal = document.getElementById('version-modal');
    const preferencesBtn = document.getElementById('preferences-btn');
    const versionOptions = Array.from(document.querySelectorAll('#version-modal .version-option'));
    const versionStorageKey = 'cfm-bible-version-choice';
    let currentBibleVersion = localStorage.getItem(versionStorageKey) === 'NRSVUE' ? 'NRSVUE' : 'KJV';

    const YOUVERSION_TRANSLATIONS = {
      NRSVUE: { bibleId: 3523, versionCode: 'NRSVUE' },
    };

    // YouVersion/Bible.com format: https://www.bible.com/bible/{bibleId}/{USFM}.{chapter}[.{verseOrRange}].{versionCode}
    const CHURCH_SLUG_TO_USFM = {
      // Old Testament
      'gen':'GEN','ex':'EXO','lev':'LEV','num':'NUM','deut':'DEU','josh':'JOS','judg':'JDG','ruth':'RUT',
      '1-sam':'1SA','2-sam':'2SA','1-kgs':'1KI','2-kgs':'2KI','1-chr':'1CH','2-chr':'2CH','ezra':'EZR','neh':'NEH',
      'esth':'EST','job':'JOB','ps':'PSA','prov':'PRO','eccl':'ECC','song':'SNG','isa':'ISA','jer':'JER','lam':'LAM',
      'ezek':'EZK','dan':'DAN','hosea':'HOS','joel':'JOL','amos':'AMO','obad':'OBA','jonah':'JON','micah':'MIC',
      'nahum':'NAM','hab':'HAB','zeph':'ZEP','hag':'HAG','zech':'ZEC','mal':'MAL',

      // New Testament
      'matt':'MAT','mark':'MRK','luke':'LUK','john':'JHN','acts':'ACT','rom':'ROM','1-cor':'1CO','2-cor':'2CO',
      'gal':'GAL','eph':'EPH','philip':'PHP','col':'COL','1-thes':'1TH','2-thes':'2TH','1-tim':'1TI','2-tim':'2TI',
      'titus':'TIT','philem':'PHM','heb':'HEB','james':'JAS','1-pet':'1PE','2-pet':'2PE','1-jn':'1JN','2-jn':'2JN',
      '3-jn':'3JN','jude':'JUD','rev':'REV'
    };

    // FIX: Use window.location.href instead of window.open to prevent blank tabs when app intercepts link
    function openScriptureInGospelLibrary(href){ window.location.href = href; }

    function buildYouVersionUrl(churchHref, versionKey){
      const cfg = YOUVERSION_TRANSLATIONS[versionKey];
      if (!cfg) return null;
      let url;
      try { url = new URL(churchHref, window.location.origin); }
      catch { return null; }
      const parts = url.pathname.split('/').filter(Boolean);
      const idx = parts.findIndex(p => p === 'ot' || p === 'nt');
      if (idx === -1 || !parts[idx+1] || !parts[idx+2]) return null;
      const bookSlug = parts[idx+1];
      const chapterSegment = parts[idx+2];
      const usfm = CHURCH_SLUG_TO_USFM[bookSlug];
      if (!usfm) return null;

      let chapter = chapterSegment;
      let verseRange = '';
      if (chapter.includes('.')){
        const [ch, rest] = chapter.split('.', 2);
        chapter = ch;
        verseRange = rest;
      }
      const chapterNum = parseInt(chapter, 10);
      if (!Number.isFinite(chapterNum)) return null;
      const ref = verseRange ? `${usfm}.${chapterNum}.${verseRange}` : `${usfm}.${chapterNum}`;
      return `https://www.bible.com/bible/${cfg.bibleId}/${ref}.${cfg.versionCode}`;
    }

    function openPreferences(){
      versionOptions.forEach(btn => btn.setAttribute('aria-current', String(btn.dataset.version === currentBibleVersion)));
      versionModal.classList.add('open');
      versionModal.setAttribute('aria-hidden', 'false');
    }
    function closePreferences(){
      versionModal.classList.remove('open');
      versionModal.setAttribute('aria-hidden', 'true');
    }

    versionOptions.forEach(btn => {
      btn.addEventListener('click', async () => {
        currentBibleVersion = btn.dataset.version;
        localStorage.setItem(versionStorageKey, currentBibleVersion);
        weekCache = {};
        closePreferences();
        await render();
      });
    });

    preferencesBtn.addEventListener('click', () => {
      closeMenu();
      openPreferences();
    });
    versionModal.addEventListener('click', e => { if (e.target === versionModal) closePreferences(); });
    document.addEventListener('keydown', e => { if (e.key === 'Escape' && versionModal.classList.contains('open')) closePreferences(); });

    document.addEventListener('click', evt => {
        const anchor = evt.target.closest('a');
        if (!anchor) return;

        const targetHref = anchor.getAttribute('href');
        if (!targetHref || targetHref === '#') return;

        // Preserve the original attribute-based href when the element already has an absolute href set
        if (anchor.href !== targetHref) {
          anchor.href = targetHref;
        }

        if (!targetHref.includes('/study/scriptures/')) return;
        const isBible = targetHref.includes('/study/scriptures/ot/') || targetHref.includes('/study/scriptures/nt/');
        if (!isBible) return;
        evt.preventDefault();
        evt.stopPropagation();
        if (currentBibleVersion === 'KJV') {
          openScriptureInGospelLibrary(targetHref);
          return;
        }
        const youVersionUrl = buildYouVersionUrl(targetHref, currentBibleVersion);
        window.location.href = youVersionUrl || targetHref;
      }, true);

    /* ===== Helpers ===== */
    const parseDate = s => { const [y,m,d] = s.split('-').map(Number); return new Date(y, m-1, d); };
    const toISODate = d => `${d.getFullYear()}-${String(d.getMonth()+1).padStart(2,'0')}-${String(d.getDate()).padStart(2,'0')}`;
    const fmtDate = d => `${String(d.getMonth()+1).padStart(2,'0')}/${String(d.getDate()).padStart(2,'0')}/${d.getFullYear()}`;
    function showCopiedMessage(){
      copyBtn.textContent = 'Copied!';
      setTimeout(()=>copyBtn.textContent='Copy', 1500);
    }

    function fallbackCopy(text){
      const temp = document.createElement('textarea');
      temp.value = text;
      temp.setAttribute('readonly','');
      temp.style.position = 'absolute';
      temp.style.left = '-9999px';
      document.body.appendChild(temp);
      temp.focus({ preventScroll: true });
      temp.select();
      temp.setSelectionRange(0, temp.value.length);
      try {
        return document.execCommand('copy');
      } finally {
        document.body.removeChild(temp);
      }
    }

    async function copyTextToClipboard(text){
      if (!text.trim()) return;
      try {
        if (navigator.clipboard?.writeText) {
          await navigator.clipboard.writeText(text);
        } else {
          fallbackCopy(text);
        }
        showCopiedMessage();
      } catch {
        fallbackCopy(text);
        showCopiedMessage();
      }
    }

    function normalizeGptTarget(raw) {
      if (!raw) return '';
      // Use ChatGPT's current canonical domain so supported app links can resolve correctly.
      if (/^https?:\/\//i.test(raw)) {
        return raw.replace(/^https?:\/\/chat\.openai\.com\//i, 'https://chatgpt.com/');
      }
      // Otherwise treat as GPT ID
      return `https://chatgpt.com/g/${raw}`;
    }

    /* ===== NFC autostart flow (copy + open GPT) ===== */
    async function buildNfcPayloadText() {
      const dateLine = (dayInfo?.textContent || '').trim();   // e.g. "Reading date: 02/26/2027"
      const weekLine = (weekInfo?.textContent || '').trim();  // week range + title/readings

      const todaysReading = (contentTA?.value || '').trim();

      // Full week reading (context)
      let fullWeekReading = '';
      try {
        const { flat } = await loadWeek(cw);
        fullWeekReading = (buildWeekReadingText(flat) || '').trim();
      } catch {}

      // Optional manual (only include if a real manual file exists and loaded OK)
      let manualText = '';
      try {
        const man = await loadManual(cw);
        if (man?.ok && (man.text || '').trim()) manualText = man.text.trim();
      } catch {}

      const parts = [];

      // Top meta (optional but useful)
      if (dateLine) parts.push(dateLine);
      if (weekLine) parts.push(weekLine);

      // Labeled payload
      if (todaysReading) {
        parts.push(`TODAY'S READING\n${todaysReading}`);
      }

      if (fullWeekReading) {
        parts.push(`FULL WEEK READING (CONTEXT)\n${fullWeekReading}`);
      }

      if (manualText) {
        parts.push(`MANUAL\n${manualText}`);
      }

      return parts.filter(Boolean).join('\n\n---\n\n');
    }

    function injectNfcOverlay(message) {
      const overlay = document.createElement('div');
      overlay.id = 'nfc-autostart-overlay';
      overlay.style.position = 'fixed';
      overlay.style.inset = '0';
      overlay.style.background = 'rgba(0,0,0,0.78)';
      overlay.style.zIndex = '5000';
      overlay.style.display = 'flex';
      overlay.style.alignItems = 'center';
      overlay.style.justifyContent = 'center';
      overlay.style.padding = '24px';
      overlay.style.textAlign = 'center';

      // A real tapped link lets iOS hand off to the app; a scripted redirect may stay in Chrome.
      const continueLink = document.createElement('a');
      continueLink.style.position = 'absolute';
      continueLink.style.inset = '0';
      continueLink.style.cursor = 'wait';
      continueLink.style.outlineOffset = '-6px';
      continueLink.setAttribute('aria-label', 'Copy today’s material and continue');
      continueLink.setAttribute('aria-disabled', 'true');
      continueLink.tabIndex = -1;
      overlay.appendChild(continueLink);

      const card = document.createElement('div');
      card.style.position = 'relative';
      card.style.pointerEvents = 'none';
      card.style.maxWidth = '520px';
      card.style.width = '100%';
      card.style.background = '#1e1e1e';
      card.style.border = '1px solid #444';
      card.style.borderRadius = '12px';
      card.style.boxShadow = '0 12px 30px rgba(0,0,0,0.6)';
      card.style.padding = '18px';

      const title = document.createElement('div');
      title.style.fontSize = '1.05rem';
      title.style.fontWeight = '700';
      title.style.marginBottom = '10px';
      title.textContent = 'NFC: Copy today’s material';

      const msg = document.createElement('div');
      msg.style.fontSize = '0.95rem';
      msg.style.opacity = '0.95';
      msg.style.whiteSpace = 'pre-line';
      msg.style.marginBottom = '14px';
      msg.textContent = message;

      const controls = document.createElement('div');
      controls.style.display = 'flex';
      controls.style.flexDirection = 'column';
      controls.style.gap = '10px';
      controls.style.alignItems = 'center';

      const hint = document.createElement('div');
      hint.style.fontSize = '0.9rem';
      hint.style.opacity = '0.85';
      hint.textContent = 'Loading today’s material…';

      const cancelBtn = document.createElement('button');
      cancelBtn.type = 'button';
      cancelBtn.textContent = 'Cancel';
      cancelBtn.style.background = '#303030';
      cancelBtn.style.color = '#fff';
      cancelBtn.style.border = '1px solid #555';
      cancelBtn.style.borderRadius = '8px';
      cancelBtn.style.padding = '8px 16px';
      cancelBtn.style.fontSize = '0.9rem';
      cancelBtn.style.cursor = 'pointer';
      cancelBtn.style.pointerEvents = 'auto';

      controls.appendChild(hint);
      controls.appendChild(cancelBtn);

      card.appendChild(title);
      card.appendChild(msg);
      card.appendChild(controls);
      overlay.appendChild(card);
      document.body.appendChild(overlay);

      return {
        overlay,
        continueLink,
        cancelBtn,
        setMessage: (t) => { msg.textContent = t; },
        setHint: (t) => { hint.textContent = t; },
        remove: () => overlay.remove()
      };
    }

    async function waitUntilReady(timeoutMs = 10000) {
      const start = Date.now();
      return new Promise(resolve => {
        const tick = () => {
          const ready =
            viewMode === 'day' &&
            copyBtn && !copyBtn.disabled &&
            contentTA && (contentTA.value || '').trim().length > 0;

          if (ready) return resolve(true);
          if (Date.now() - start > timeoutMs) return resolve(false);
          setTimeout(tick, 120);
        };
        tick();
      });
    }

    async function startNfcAutostartFlowIfNeeded() {
      const autostart = params.get('autostart') === '1';
      if (!autostart) return;

      const gptRaw = params.get('gpt') || '';
      const gptUrl = normalizeGptTarget(gptRaw);

      // Force today + Day view so it always copies the current day’s assignment
      setCurrentDate(new Date(today), { keepMode: false });

      const ui = injectNfcOverlay(gptUrl
        ? 'Will copy today’s text, then open your GPT.'
        : 'Will copy today’s text.'
      );

      ui.cancelBtn.addEventListener('click', (e) => {
        e.preventDefault();
        e.stopPropagation();
        window.location.href = `${window.location.origin}${window.location.pathname}`;
      });

      const ok = await waitUntilReady(10000);
      if (!ok) {
        ui.setMessage('Could not load content in time. Tap to dismiss and try again.');
        ui.setHint('');
        ui.overlay.addEventListener('click', () => ui.remove(), { once: true });
        return;
      }

      // Finish all reading/manual fetches before the user taps the actual app link.
      const text = await buildNfcPayloadText();
      if (!text.trim()) {
        ui.setMessage('Could not load today’s text. Tap to dismiss and try again.');
        ui.setHint('');
        ui.overlay.addEventListener('click', () => ui.remove(), { once: true });
        return;
      }
      ui.continueLink.href = gptUrl || '#';
      ui.continueLink.removeAttribute('aria-disabled');
      ui.continueLink.tabIndex = 0;
      ui.continueLink.style.cursor = 'pointer';
      ui.setHint('Tap once anywhere to copy and continue.');

      let copied = false;
      let copying = false;
      ui.continueLink.addEventListener('click', async (e) => {
        if (copying) {
          e.preventDefault();
          return;
        }
        // Copy synchronously inside the tap, then let the anchor's native navigation run.
        if (!copied) {
          try { copied = fallbackCopy(text); } catch {}
        }
        if (copied) {
          showCopiedMessage();
          if (gptUrl) {
            ui.setMessage('Copied. Opening ChatGPT…');
          } else {
            e.preventDefault();
            ui.remove();
          }
          return;
        }

        // If synchronous copy is unavailable, keep the text safe before allowing another tap.
        e.preventDefault();
        copying = true;
        ui.setMessage('Copying…');
        try {
          await navigator.clipboard.writeText(text);
          copied = true;
          showCopiedMessage();
          if (gptUrl) {
            ui.setMessage('Copied. Tap once more to open ChatGPT.');
            ui.setHint('Tap anywhere to open ChatGPT.');
          } else {
            ui.remove();
          }
        } catch {
          ui.setMessage('Could not copy. Tap again to retry.');
        } finally {
          copying = false;
        }
      });
    }

    /* ===== State ===== */
    const today = new Date(); today.setHours(0,0,0,0);
    const schedule = await fetch('cfm-schedule-' + course + '.json').then(r=>r.json());
    const firstDate = parseDate(schedule[0].start);
    const lastDate = parseDate(schedule.at(-1).end);
    function withinCourse(date) {
      return new Date(Math.max(firstDate, Math.min(lastDate, date)));
    }
    let currentDate = withinCourse(today);
    let cw = findWeekIndexForDate(currentDate);
    let dayIdx = computeDayIdx(currentDate, cw);
    let viewMode = 'day';            // 'day' | 'week' | 'manual'
    let displayMode = 'verses';      // 'verses' | 'sections'
    const bookCache = new Map();
    let weekCache = {};
    const manualCache = {};

    /* ===== Elements ===== */
    const weekInfo = document.getElementById('week-info');
    const dayInfo = document.getElementById('day-info');
    const scriptureLinks = document.getElementById('scripture-links');
    const manualLinks = document.getElementById('manual-links');
    const contentTA = document.getElementById('content-text');
    const prevBtn = document.getElementById('prev-btn');
    const nextBtn = document.getElementById('next-btn');
    const toggleBtn = document.getElementById('toggle-btn');
    const copyBtn = document.getElementById('copy-btn');
    const copyModal = document.getElementById('copy-modal');
    const copyManualOnlyBtn = document.getElementById('copy-manual-only');
    const copyManualReadingBtn = document.getElementById('copy-manual-reading');

    const segBtns = Array.from(document.querySelectorAll('.seg-btn'));
    const todayDateSpan = document.getElementById('today-date');
    const dateInput = document.getElementById('date-input');
    const quiz = window.CFMQuiz.create(document.getElementById('play-quiz'));

    /* ---- Place manual links above scripture links without changing markup ---- */
    if (scriptureLinks && manualLinks && scriptureLinks.parentNode) {
      scriptureLinks.parentNode.insertBefore(manualLinks, scriptureLinks);
    }

    dateInput.min = toISODate(firstDate);
    dateInput.max = toISODate(lastDate);
    let renderId = 0;
    /* ===== Init ===== */
    todayDateSpan.textContent = fmtDate(currentDate);
    dateInput.value = toISODate(currentDate);

    // IMPORTANT: clicking anywhere on the pill actually clicks the input (native picker).
    // We only need to react to "change" events.
    dateInput.addEventListener('change', () => {
      if (!dateInput.value) return;
      setCurrentDate(parseDate(dateInput.value));
    });

    segBtns.forEach(btn=>{
      btn.addEventListener('click', ()=>{
        segBtns.forEach(b=>b.setAttribute('aria-selected','false'));
        btn.setAttribute('aria-selected','true');
        viewMode = btn.dataset.mode;
        updateNavLabels();
        render();
      });
    });

    function navigate(direction) {
      const day = viewMode === 'day' ? new Date(currentDate) : parseDate(schedule[cw].start);
      day.setDate(day.getDate() + direction * (viewMode === 'day' ? 1 : 7));
      setCurrentDate(day, {keepMode:true});
    }
    prevBtn.addEventListener('click', () => navigate(-1));
    nextBtn.addEventListener('click', () => navigate(1));

    toggleBtn.addEventListener('click', ()=>{
      if (toggleBtn.disabled) return;
      displayMode = (displayMode === 'verses') ? 'sections' : 'verses';
      render();
    });

    copyBtn.addEventListener('click', async ()=>{
      if (viewMode === 'manual') {
        openCopyModal();
        return;
      }
      await copyTextToClipboard(contentTA.value || '');
    });

    copyModal.addEventListener('click', (e)=>{
      if (e.target === copyModal) closeCopyModal();
    });

    copyManualOnlyBtn.addEventListener('click', async ()=>{
      const text = await getManualTextForCopy();
      await copyTextToClipboard(text);
      closeCopyModal();
    });

    copyManualReadingBtn.addEventListener('click', async ()=>{
      const manualPlusReading = await getManualAndWeeklyReadingText();
      await copyTextToClipboard(manualPlusReading);
      closeCopyModal();
    });

    // Initial render
    updateNavLabels();
    await render();
    startNfcAutostartFlowIfNeeded();

    /* ===== Core ===== */
    function findWeekIndexForDate(d){
      const day = new Date(d.getFullYear(), d.getMonth(), d.getDate());
      for (let i=0;i<schedule.length;i++){
        const s = parseDate(schedule[i].start), e = parseDate(schedule[i].end);
        if (day >= s && day <= e) return i;
      }
      if (day < parseDate(schedule[0].start)) return 0;
      return schedule.length - 1;
    }
    function computeDayIdx(d, weekIndex){
      const wk = schedule[weekIndex];
      const s = parseDate(wk.start);
      const diff = Math.round((d - s)/86400000);
      return Math.max(0, Math.min(6, diff));
    }
    function setCurrentDate(d, opts={}){
      d.setHours(0,0,0,0);
      currentDate = withinCourse(d);
      todayDateSpan.textContent = fmtDate(currentDate);
      dateInput.value = toISODate(currentDate);
      cw = findWeekIndexForDate(currentDate);
      dayIdx = computeDayIdx(currentDate, cw);
      if (!opts.keepMode) {
        viewMode = 'day';
        document.querySelectorAll('.seg-btn').forEach(b=>b.setAttribute('aria-selected', String(b.dataset.mode==='day')));
      }
      updateNavLabels();
      render();
    }
    function updateNavLabels(){
      if (viewMode === 'day') {
        prevBtn.textContent = '← Previous Day';
        nextBtn.textContent = 'Next Day →';
      } else {
        prevBtn.textContent = '← Previous Week';
        nextBtn.textContent = 'Next Week →';
      }
    }
    function autoResizeTA(){
      contentTA.style.height = 'auto';
      contentTA.style.height = contentTA.scrollHeight + 'px';
    }

    function openCopyModal(){
      copyModal.classList.add('open');
      copyModal.setAttribute('aria-hidden','false');
    }

    function closeCopyModal(){
      copyModal.classList.remove('open');
      copyModal.setAttribute('aria-hidden','true');
    }

    function getBook(path) {
      if (!bookCache.has(path)) {
        bookCache.set(path, fetch(path).then(r => {
          if (!r.ok) throw new Error('Could not load ' + path);
          return r.json();
        }).catch(error => { bookCache.delete(path); throw error; }));
      }
      return bookCache.get(path);
    }

    // Both translations use the same verse slots to preserve daily quiz boundaries.
    async function loadWeek(i){
      const cache = weekCache;
      if (cache[i]) return cache[i];
      const wk = schedule[i];
      const version = currentBibleVersion;
      const sources = wk.readings || [];
      const chapters = new Map();
      const assigns = Array.from({length:7}, () => []);
      const parts = await Promise.all(sources.map(async reading => {
        const {volume, book, display, linkBase, chapStart, chapEnd, verses} = reading;
        const useTranslation = version === 'NRSVUE' && ['oldtestament', 'newtestament'].includes(volume);
        const path = 'data/' + (useTranslation ? 'nrsvue/' : '') + volume + '/' + book + '.json';
        const data = await getBook(path);
        const ranges = verses?.split(',').map(range => range.split('-').map(Number));
        const selected = [];
        for (let c = chapStart; c <= chapEnd; c++) {
          const ch = data.chapters.find(x => x.number === c);
          const all = ch.verses.map((v,j) => ({
            book, bookDisplay:display, linkBase, chapter:c, verse:j+1, text:v.text
          }));
          chapters.set(linkBase + '/' + c, all);
          selected.push(...all.filter(v => !ranges || ranges.some(([a,b=a]) => v.verse >= a && v.verse <= b)));
        }
        return selected;
      }));
      const flat = parts.flat();
      if (sources[0]?.day != null) {
        // Easter and Christmas have their own day-by-day study plans.
        sources.forEach((source, index) => assigns[source.day].push(...parts[index]));
      } else {
        const per = Math.floor(flat.length/7);
        let pos = 0;
        for (let d=0; d<7; d++){
          const count = per + (d < flat.length % 7 ? 1 : 0);
          assigns[d] = flat.slice(pos, pos+count);
          pos += count;
        }
      }
      return cache[i] = { wk, flat, assigns, sources, chapters };
    }

    async function loadManual(i){
      if (manualCache[i]) return manualCache[i];
      const wk = schedule[i];
      const manualUrl = wk.manualUrl || wk.manualLink;
      const path = wk.manualPath || `manual/${course}/week-${String(i+1).padStart(2,'0')}.txt`;
      try {
        const res = await fetch(path);
        if (!res.ok) throw new Error('missing');
        const text = await res.text();
        manualCache[i] = { ok:true, text, path, url: manualUrl };
      } catch {
        return {ok:false, text:'Manual unavailable. Open the manual online or try again.', url: manualUrl};
      }
      return manualCache[i];
    }

    async function getManualTextForCopy(){
      const man = await loadManual(cw);
      return man.ok ? man.text : '';
    }

    async function getManualAndWeeklyReadingText(){
      const manualText = await getManualTextForCopy();
      const { flat } = await loadWeek(cw);
      const readingText = buildWeekReadingText(flat);
      return [manualText, readingText].filter(Boolean).join('\n\n');
    }

    // The 2027 schedule supplies explicit URLs. Legacy weeks use their ordinal.
    function getManualUrlForWeek(i){
      const wk = schedule[i] || {};
      const override = wk.manualUrl || wk.manualLink;
      if (override) return override;
      const nn = String(i+1).padStart(2,'0');
      return `https://www.churchofjesuschrist.org/study/manual/come-follow-me-for-home-and-church-old-testament-2026/${nn}?lang=eng`;
    }

    function buildHeaderRange(arr){
      const ranges = [];
      arr.forEach((it,i)=>{
        const prev = arr[i-1];
        if (!prev || it.bookDisplay!==prev.bookDisplay || it.chapter!==prev.chapter || it.verse!==prev.verse+1){
          ranges.push({ book:it.bookDisplay, chapter:it.chapter, start:it.verse, end:it.verse });
        } else {
          ranges[ranges.length-1].end = it.verse;
        }
      });
      return ranges.map(r => `${r.book} ${r.chapter}:${r.start}` + (r.end>r.start ? `–${r.end}`:'')).join(', ');
    }

    function groupByChapter(list){
      const groups = [];
      for (const v of list) {
        const last = groups.at(-1);
        if (!last || last.bookDisplay !== v.bookDisplay || last.chapter !== v.chapter || v.verse <= last.verses.at(-1).verse) {
          groups.push({bookDisplay:v.bookDisplay, chapter:v.chapter, verses:[v]});
        } else last.verses.push(v);
      }
      return groups;
    }

    function buildWeekReadingText(flat){
      if (!flat || !flat.length) return '';
      const groups = groupByChapter(flat);
      let out = '';
      for (const g of groups){
        out += `${g.bookDisplay} ${g.chapter}\n\n` + g.verses.map(v=>`${v.verse}. ${v.text}`).join('\n') + '\n\n';
      }
      return out.trim();
    }

    function renderChapterLinks(arr){
      const linkMap = new Map();
      arr.forEach(({ bookDisplay, chapter, linkBase })=>{
        if (!linkBase) return;
        const key = `${linkBase}|${chapter}`;
        if (!linkMap.has(key)) {
          const href = `https://www.churchofjesuschrist.org/study/scriptures/${linkBase}/${chapter}?lang=eng`;
          linkMap.set(key, `<a href="${href}" target="_blank" rel="noopener">${bookDisplay} ${chapter}</a>`);
        }
      });
      scriptureLinks.innerHTML = [...linkMap.values()].join(' | ');
    }

    async function render(){
      const request = ++renderId;
      window.CFMAudio?.select(viewMode === 'day' ? toISODate(currentDate) : null, cw + 1, currentBibleVersion);
      copyBtn.disabled = true;
      let week;
      try {
        week = await loadWeek(cw);
      } catch (error) {
        if (request !== renderId) return;
        weekInfo.textContent = 'Reading unavailable. Please try again.';
        contentTA.value = '';
        scriptureLinks.replaceChildren();
        manualLinks.replaceChildren();
        quiz.setDate('', false);
        console.error(error);
        return;
      }
      if (request !== renderId) return;
      const { wk, assigns, flat, sources, chapters } = week;

      const rangeLine = `Week: ${fmtDate(parseDate(wk.start))} – ${fmtDate(parseDate(wk.end))}`;
      const extra = [];
      if (wk.title) extra.push(wk.title);
      if (wk.note) extra.push(wk.note);
      if (sources.length && sources[0].day == null){
        const s = sources.map(src => `${src.display} ${src.chapEnd>src.chapStart?`${src.chapStart}–${src.chapEnd}`:src.chapStart}`).join('; ');
        extra.push(`Readings: ${s}`);
      }
      weekInfo.textContent = extra.length ? `${rangeLine}\n${extra.join('\n')}` : rangeLine;

      const dt = new Date(parseDate(wk.start)); dt.setDate(dt.getDate()+dayIdx);
      quiz.setDate(toISODate(dt), viewMode === 'day');
      dayInfo.textContent = (viewMode==='day')
        ? `Reading date: ${fmtDate(dt)}`
        : `Week view: ${fmtDate(parseDate(wk.start))} – ${fmtDate(parseDate(wk.end))}`;

      if (viewMode === 'day'){
        prevBtn.disabled = (cw===0 && dayIdx===0);
        nextBtn.disabled = (cw===schedule.length-1 && dayIdx===6);
      } else {
        prevBtn.disabled = (cw===0);
        nextBtn.disabled = (cw===schedule.length-1);
      }

      /* ---- Always show manual link above chapter links in Day/Week views ---- */
      const weekNumLabel = String(cw+1).padStart(2,'0');
      const manualUrlForCW = getManualUrlForWeek(cw);
      if (course === '2027') {
        const nt = (viewMode === 'day' && assigns[dayIdx].find(v => v.linkBase.startsWith('nt/'))) || sources.find(s => s.volume === 'newtestament');
        const bp = ddMenu.querySelector('a[href^="bible-project-copier"]');
        bp.href = 'bible-project-copier.html?volume=new-testament' + (nt ? '&book=' + nt.book + '&chapter=' + (nt.chapter || nt.chapStart) : '');
      }
      const manualAnchor = `<a href="${manualUrlForCW}" target="_blank" rel="noopener">Open Manual (Week ${weekNumLabel})</a>`;

      if (viewMode==='day'){
        const arr = assigns[dayIdx] || [];
        const hasContent = arr.length>0;
        toggleBtn.disabled = !hasContent;
        toggleBtn.textContent = (displayMode==='verses') ? 'Show Chapters' : 'Show Verses';
        copyBtn.disabled = !hasContent;

        manualLinks.style.display = '';
        manualLinks.innerHTML = manualAnchor;
        scriptureLinks.style.display = '';
        renderChapterLinks(arr);

        if (!hasContent){
          contentTA.value = wk.title || 'No reading assignment for this week yet. Check back soon!';
          autoResizeTA();
          return;
        }
        if (displayMode==='verses'){
          const hdr = buildHeaderRange(arr);
          const body = arr.map(it=>`${it.verse}. ${it.text}`).join('\n');
          contentTA.value = hdr ? `${hdr}\n\n${body}` : body;
        } else {
          const keys = new Set(arr.map(v => v.linkBase + '/' + v.chapter));
          contentTA.value = buildWeekReadingText([...keys].flatMap(key => chapters.get(key)));
        }
        autoResizeTA();
        return;
      }

      if (viewMode==='week'){
        const hasContent = flat.length>0;
        toggleBtn.disabled = true;
        toggleBtn.textContent = 'Show Chapters';
        copyBtn.disabled = !hasContent;

        manualLinks.style.display = '';
        manualLinks.innerHTML = manualAnchor;
        scriptureLinks.style.display = '';
        renderChapterLinks(flat);

        if (!hasContent){
          contentTA.value = 'No scripture readings listed for this week.';
          autoResizeTA();
          return;
        }

        contentTA.value = buildWeekReadingText(flat);
        autoResizeTA();
        return;
      }

      if (viewMode==='manual'){
        toggleBtn.disabled = true;
        toggleBtn.textContent = 'Show Chapters';
        scriptureLinks.style.display = 'none';
        manualLinks.style.display = '';

        const man = await loadManual(cw);
        if (request !== renderId) return;
        const fallbackUrl = getManualUrlForWeek(cw);
        if (man.url){
          manualLinks.innerHTML = `<a href="${man.url}" target="_blank" rel="noopener">Open Manual (web)</a>`;
        } else if (fallbackUrl){
          manualLinks.innerHTML = `<a href="${fallbackUrl}" target="_blank" rel="noopener">Open Manual (Week ${weekNumLabel})</a>`;
        } else {
          manualLinks.innerHTML = `<span style="opacity:.8;">No manual URL set for this week.</span>`;
        }
        contentTA.value = man.text || '';
        copyBtn.disabled = !man.ok || !man.text.trim();
        autoResizeTA();
        return;
      }
    }
  });
