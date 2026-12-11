(() => {
  if (window.pocketKnifeQuestRumble) return;

  // The native Steam Input / XInput backend gets first choice in Python.
  let pendingStep;
  window.pocketKnifeQuestRumble = (sequence) => {
    const actuators = Array.from(navigator.getGamepads?.() || [], (pad) =>
      pad?.vibrationActuator || pad?.hapticActuators?.[0]
    );
    const actuator = actuators.find(Boolean);
    if (!actuator) return;

    clearTimeout(pendingStep);
    function play(index) {
      const step = sequence[index];
      if (!step) return;
      const { duration, weak, strong } = step;
      try {
        const effect = actuator.playEffect
          ? actuator.playEffect("dual-rumble", {
              duration,
              startDelay: 0,
              weakMagnitude: weak,
              strongMagnitude: strong,
            })
          : actuator.pulse(Math.max(weak, strong), duration);
        Promise.resolve(effect).catch(() => {});
      } catch {
        return;
      }
      pendingStep = setTimeout(() => play(index + 1), duration);
    }
    play(0);
  };

  // Quest marks its timer as over when it expires. Its answer screen can
  // also show this class for a late reveal, together with the "done" class.
  function watchTimer() {
    const timer = document.getElementById("aq-topline");
    if (!timer) return;
    discovery.disconnect();
    const watcher = new MutationObserver((changes) => {
      if (!timer.classList.contains("t-over") || timer.classList.contains("t-done")) return;
      if (changes.some(({oldValue}) => !(oldValue || "").split(/\s+/).includes("t-over"))) {
        window.pycmd?.("anki_pocket_knife:quest_timeout");
      }
    });
    watcher.observe(timer, { attributes: true, attributeFilter: ["class"], attributeOldValue: true });
  }

  const discovery = new MutationObserver(watchTimer);
  discovery.observe(document.documentElement, { childList: true, subtree: true });
  watchTimer();
})();
