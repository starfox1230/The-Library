/* FM-1 Control Mapper combinations view. */
const FM1Combinations = (() => {
  const element = id => document.getElementById(id);
  const allContexts = 'All mapped contexts';
  let dataset;
  let restorePanel;

  function validate(data, controls) {
    if (!Array.isArray(data?.contexts) || !Array.isArray(data?.gestures)) return;
    const contexts = [...new Set(data.contexts.filter(entry =>
      typeof entry === 'string' && entry.trim().length > 0 && entry.length <= 100
    ).slice(0, 64))];
    const gestures = [];
    for (const gesture of data.gestures.slice(0, 300)) {
      if (!gesture || !Array.isArray(gesture.controls) || !Array.isArray(gesture.contexts)) continue;
      const ids = [...new Set(gesture.controls)];
      const where = [...new Set(gesture.contexts)];
      if (ids.length < 2 || !ids.every(id => typeof id === 'string' && Object.hasOwn(controls, id))) continue;
      if (!where.length || !where.every(name => contexts.includes(name))) continue;
      if (typeof gesture.keys !== 'string' || typeof gesture.action !== 'string') continue;
      gestures.push({
        keys: gesture.keys.slice(0, 120),
        action: gesture.action.slice(0, 300),
        condition: typeof gesture.condition === 'string' ? gesture.condition.slice(0, 500) : '',
        controls: ids,
        contexts: where,
      });
    }
    return { contexts, gestures };
  }

  function highlight(gesture) {
    for (const control of document.querySelectorAll('.ctl[data-cid]')) {
      control.classList.toggle('combo-hit', gesture?.controls.includes(control.dataset.cid) ?? false);
    }
    element('scrSel').textContent = gesture?.keys ?? 'Choose a combination';
  }

  function refresh(focusFilter = false) {
    const control = element('comboControl').value;
    const context = element('comboContext').value;
    const list = element('comboList');
    const gestures = (dataset?.gestures ?? []).filter(gesture =>
      (!control || gesture.controls.includes(control)) && (!context || gesture.contexts.includes(context))
    );
    list.replaceChildren();
    element('scrPage').textContent = context || allContexts;
    element('footCount').textContent = 'SEQ / HOME';
    element('panelLegend').textContent = 'Aqua outline = controls in the selected combination';
    element('comboSummary').textContent = !dataset
      ? 'This project has no combination data.'
      : gestures.length
        ? `${gestures.length} mapped · Select a row to highlight its controls.`
        : 'No combinations mapped here for this control. The rest of the panel may still have assignments.';

    for (const gesture of gestures) {
      const button = document.createElement('button');
      button.type = 'button';
      button.className = 'combo-row';
      button.setAttribute('aria-pressed', 'false');
      for (const [tag, value] of [
        ['strong', gesture.keys], ['span', gesture.action],
        ['small', gesture.condition], ['small', gesture.contexts.join(' · ')],
      ]) {
        if (!value) continue;
        const label = document.createElement(tag);
        label.textContent = value;
        button.append(label);
      }
      button.addEventListener('click', () => {
        for (const row of list.children) row.setAttribute('aria-pressed', String(row === button));
        highlight(gesture);
      });
      list.append(button);
    }
    highlight();
    list.firstElementChild?.click();
    if (focusFilter) element('comboControl').focus();
  }

  function setProject(combinations) {
    if (dataset !== combinations || !element('comboContext').options.length) {
      dataset = combinations;
      element('comboContext').replaceChildren(
        new Option(allContexts, ''),
        ...(dataset?.contexts ?? []).map(name => new Option(name, name)),
      );
    }
    refresh();
  }

  function clear() {
    highlight();
    element('panelLegend').textContent = 'Amber = assigned · dim = undocumented here';
    restorePanel();
  }

  function bind(renderPanel) {
    restorePanel = renderPanel;
    element('comboControl').addEventListener('change', () => refresh());
    element('comboContext').addEventListener('change', () => refresh());
  }

  return { validate, bind, setProject, refresh, clear };
})();
