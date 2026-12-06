/* SPDX-License-Identifier: GPL-3.0-only */
/* Include from SLOOP/firmware/host/preview.c (or compile with -I to that folder). */
#include "preview.c"

uint32_t audition_catalog_count(void) { return NENGINES; }
const char *audition_engine_name(uint32_t e) { return ENGINES[e]->name; }
uint32_t audition_preset_count(uint32_t e) { return ENGINES[e]->npresets; }
const char *audition_preset_name(uint32_t e,uint32_t p) { return ENGINES[e]->presets[p].name; }
int32_t audition_bank(uint32_t e,uint32_t p) {
    return (e == 4u || e == ENGI_GRAIN) ? ENGINES[e]->presets[p].e[0] : -1;
}
uint32_t audition_drum_count(void) { return DRUM_USR; }
const char *audition_drum_name(uint32_t k) { return DRUM_KIT_NAMES[k]; }
const char *audition_drum_style(uint32_t k) { return DRUM_KIT_STYLES[k]; }
const char *audition_lane_name(uint32_t k) { return LANE_NAME[k]; }
void audition_preset(uint32_t e,uint32_t pi) {
    if (e >= NENGINES || pi >= ENGINES[e]->npresets) return;
    track_t *t = &trk[0];
    const preset_t *pr = &ENGINES[e]->presets[pi];
    static const uint8_t fx_def[4] = {0,24,28,36};
    preview_track(0,e,pi);
    for (uint32_t i = 0; i < P_E0; i++) t->p[i] = TP[i].def;
    for (uint32_t i = 0; i < 8; i++) t->p[P_E0+i] = pr->e[i];
    t->p[P_ATK] = pr->env[0]; t->p[P_DEC] = pr->env[1];
    t->p[P_SUS] = pr->env[2]; t->p[P_REL] = pr->env[3];
    t->p[P_ED_FLT] = pr->fenv;
    t->p[P_ED_FX] = preset_trim(e, pi);
    t->p[P_VOICE] = pr->mono ? V_LEGATO : V_POLY;
    for (uint32_t i = 0; i < 4u; i++) {
        t->p[P_DIST+i] = pr->fx[i] ? pr->fx[i] - 1 : fx_def[i];
        t->p[P_AMODE+i] = pr->arp[i] ? pr->arp[i] - 1 : TP[P_AMODE+i].def;
    }
    preset_extras(t->p,pr);
    fm6_track_loaded(t);
    preview_select(0,0);
}
void audition_drum(uint32_t kit) {
    if (kit >= DRUM_USR) return;
    TDRUM->p[P_E0] = kit;
    preview_select(3,0);
}
void audition_hit(uint32_t lane) {
    if (lane < DRUM_LANES) drum_on(LANE_NOTE[lane],100);
}
