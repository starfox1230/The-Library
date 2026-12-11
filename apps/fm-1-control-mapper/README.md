# FM-1 Control Mapper for SLOOP Play & Learn

This version adapts [Yakov Khalinsky's MIT-licensed FM-1 Control Mapper](https://github.com/yakovkhalinsky/fm-1-control-mapper). It opens with the Play & Learn control map. Open **Show combinations**, optionally filter by control and screen or layer, then select a row to highlight the controls on the panel.

The reference covers SEQ and HOME combinations in SLOOP 2.8.5 and Play & Learn v3.2. The full SLOOP assignments come from the upstream mapper's community map. Combination behavior is based on [the SLOOP guide](https://github.com/isod89/sloop-fm1/blob/main/GUIDE.md#9-the-layers-hold-a-button) and the Play & Learn input handlers in `family.c` and `dragon.c`. In particular, the Play & Learn two-button shortcuts take priority over the corresponding stock layer locks while stopped and disarmed.

`control-map.json` includes a `combinations` object with filterable `contexts` and `gestures`. Each gesture names its hardware `controls`, applicable `contexts`, displayed `keys`, `action` and optional `condition`. The mapper preserves this section in local autosave and JSON exports. Unmapped controls and combinations may still be in use. Use the firmware or emulator to verify behavior before reassigning a control.
