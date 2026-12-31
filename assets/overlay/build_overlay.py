#!/usr/bin/env python3
"""Give the Eden launcher overlays the colours of the TokaZerk UI.

Reads the overlay files the launcher ships (resources/app.asar), writes the
colours below into the first :root block of each module and saves the result
in the launcher's overlay folder. Run it again after every launcher update:
an override that stays behind goes stale, because it replaces the newer file.

It also gives characters whose windows are all at the client's built-in alpha 100
the values of Eden's default.ini, which our windows are made for. The Summary
window gets 100 when a character still has Eden's defaults, there it is at 68.

    python3 assets/overlay/build_overlay.py --dry-run        # show what it would do
    python3 assets/overlay/build_overlay.py                  # find the launcher, apply
    python3 assets/overlay/build_overlay.py --asar PATH      # a given resources/app.asar
    python3 assets/overlay/build_overlay.py --write-palette my.json
    python3 assets/overlay/build_overlay.py --palette my.json

Only the Python standard library is needed. On Windows without Python use
TokaZerkOverlay.exe from the release: the same script, started with a double click.

Explained in docs/OVERLAY.md, colours from docs/COLOURS.md.
"""
import argparse, base64, json, os, pathlib, re, shutil, struct, subprocess, sys, tempfile, time

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parent.parent

# ---- palette (docs/COLOURS.md) ---------------------------------------------
# The named colours the themes below are built from. --palette FILE replaces
# any of them; --write-palette FILE saves these defaults as a starting point.
DEFAULT_PALETTE = {
    'bg': 'rgba(21, 21, 21, 0.75)',     # window background #151515, alpha 191
    'bg_solid': '#151515',              # the same, opaque
    'tooltip': 'rgba(12, 12, 12, 0.96)',  # tooltip #0C0C0C, alpha 245
    'raised': '#1c1c1c',                # raised panel
    'well': 'rgba(10, 10, 10, 0.25)',   # lists and inputs #0A0A0A, alpha 64, on top of bg
    'well_solid': '#0a0a0a',
    'edge': 'rgba(204, 205, 210, 0.35)',
    'edge_soft': 'rgba(204, 205, 210, 0.15)',
    'silver': '#cccdd2', 'light_grey': '#e5e5e5', 'white': '#ffffff', 'grey': '#808080',
    'teal': '#38a59d', 'gold': '#e2b862',
    'teal_hi': '#5fc4bc', 'teal_lit': '#87d6cf', 'teal_dark': '#2a7f79',  # hover, highlight, gradient foot
    'red': '#c22f2f',                   # warnings
    'health': '#721010', 'endurance': '#1c7507', 'power': '#f1d032', 'blue': '#1f4169', 'pet': '#93541c',
    'albion': '#c22f2f', 'midgard': '#3f6fd8', 'hibernia': '#3c9a46',
    'mez': '#00ffff', 'disease': '#fd8f4d', 'nearsight': '#d19dfb',
    'black': '#000000', 'menu': '#0c0c0c',  # tooltip and menu rows, opaque
    'well_soft': '#0f0f0f',             # bag list, the shallower inset
    # Buffs, storm and cast bar
    'resist': '#9999ff',                # resists header: the resist text colour of Mini Resists
    'storm': '#d19dfb',
    'cast_pet': '#93541c', 'cast_uninterruptible': 'rgba(255, 255, 255, 0.75)',
    'style_fill': '#e2b862', 'quickcast_glow': '#e2b862', 'moc_glow': '#d19dfb',
    'interrupted': '#c22f2f', 'interrupted_edge': '#721010',
    # Floating combat text (docs/COLOURS.md, Floating combat text): the nearest UI
    # colour where there is one; crit, crit heal, immune and miss keep their own.
    'fct_damage': '#e2b862', 'fct_spell_damage': '#e2b862', 'fct_crit': '#b300b3',
    'fct_damage_taken': '#c22f2f', 'fct_damage_taken_crit': '#ff0000', 'fct_pet': '#38a59d', 'fct_heal': '#3f6fd8',
    'fct_heal_crit': '#00a0d6', 'fct_heal_res': '#38a59d', 'fct_immune': '#800080',
    'fct_miss': '#c0c0c0', 'fct_block': '#9cc4dc', 'fct_parry': '#d19dfb', 'fct_evade': '#9bff85',
    'fct_morph': '#d19dfb', 'fct_message': '#e2b862', 'fct_message_alt1': '#9cc4dc',
    'fct_message_alt2': '#c0c0c0',
    'font': "'Toka', sans-serif",       # the launcher's 'Toka' is IBM Plex Sans, the UI font
}

def rgba(hex_, a):
    h = hex_.lstrip('#')
    return f'rgba({int(h[0:2],16)}, {int(h[2:4],16)}, {int(h[4:6],16)}, {a})'

def make_theme(P):
    """THEME (module file -> variables) and PRESETS (module -> variables) for palette P."""
    BG, BG_S, TIP, RAISED = P['bg'], P['bg_solid'], P['tooltip'], P['raised']
    WELL, WELL_S, EDGE, EDGE_SOFT = P['well'], P['well_solid'], P['edge'], P['edge_soft']
    SILVER, LGREY, WHITE, GREY = P['silver'], P['light_grey'], P['white'], P['grey']
    TEAL, GOLD, RED = P['teal'], P['gold'], P['red']
    TEAL_HI, TEAL_LIT, TEAL_DARK = P['teal_hi'], P['teal_lit'], P['teal_dark']
    HP, END, POW, BLUE, PET = P['health'], P['endurance'], P['power'], P['blue'], P['pet']
    ALB, MID, HIB = P['albion'], P['midgard'], P['hibernia']
    MEZ, DISEASE, NEARSIGHT = P['mez'], P['disease'], P['nearsight']
    FONT = P['font']
    F = lambda k: P['fct_' + k]
    # Panels with an "Eden - Dark" design take the colours in their --*-dark-* twins.
    TEXT_PANEL = {  # tooltip and notify share these names
        '--dark-panel-bg': TIP, '--dark-panel-border': SILVER,
        '--dark-header-bg': RAISED, '--dark-header-border': EDGE,
        '--dark-spell-name-text': WHITE, '--dark-body-text': LGREY,
        '--dark-stat-label-text': SILVER, '--dark-stat-value-text': TEAL,
        '--dark-section-heading-text': TEAL, '--dark-description-text': LGREY,
        '--dark-sheen': WHITE,
    }
    SLATE_TEXT = {  # dialog and timed missions: no design switch, base names
        '--spell-name-text': WHITE, '--body-text': LGREY, '--stat-label-text': SILVER,
        '--stat-value-text': TEAL, '--sheen': WHITE, '--gold': GOLD,
        '--tone-success': HIB, '--tone-warning': POW, '--tone-danger': RED,
    }
    FRONT = {  # war and logistics
        '--teal': TEAL, '--teal-hi': TEAL_HI, '--gold': GOLD, '--gold-hi': GOLD, '--red': RED,
        '--alb': ALB, '--mid': MID, '--hib': HIB,
        '--dark-bg-1': BG, '--dark-surface-floor': BG_S, '--dark-surface-tint': BG_S,
        '--dark-sheen': WHITE, '--dark-ink': LGREY, '--dark-ink-dim': SILVER,
        '--dark-ink-faint': GREY, '--dark-cream': LGREY,
    }

    THEME = {
        'buffwindow.css': {'--bw-debuff': RED, '--bw-immunity': SILVER, '--bw-low': POW,
                           '--bw-pulse': TEAL, '--bw-resist': P['resist'], '--bw-coexist': RED},
        'debuffwindow.css': {'--bw-debuff': RED, '--bw-immunity': SILVER, '--bw-low': POW, '--bw-pulse': TEAL},
        'concwindow.css': {'--cw-pool': BLUE, '--cw-pool-high': POW, '--cw-pool-full': RED,
                           '--cw-mine': POW, '--cw-charge': PET},
        'pulsewindow.css': {'--pw-bar': BLUE, '--pw-tick': WHITE, '--pw-num': WHITE, '--pw-warn': RED},
        'storm.css': {'--storm-fill': P['storm'], '--bg-darker': BG},
        'links.css': {'--link-guard': END, '--link-protect': BLUE, '--link-intercept': POW, '--link-engage': HP},
        'hidder.css': {'--color-text': TEAL},
        'cooldown.css': {'--bg-icon': RAISED, '--border-icon': EDGE, '--color-name': LGREY, '--color-timer': WHITE},
        'group-pets.css': {
            '--gp-cc-mez': MEZ, '--gp-cc-stun': P['midgard'], '--gp-cc-root': POW, '--gp-cc-disease': DISEASE,
            '--gp-cc-nearsight': NEARSIGHT, '--gp-cc-diffregion': SILVER,
            '--gp-dark-surf': BG, '--gp-dark-border': rgba(SILVER, 0.75), '--gp-dark-name': SILVER,
            '--gp-dark-lvl': WHITE, '--gp-dark-hi': HP, '--gp-dark-mid': HP, '--gp-dark-low': HP,
            '--gp-dark-scroll': SILVER},
        'tooltip.css': TEXT_PANEL,
        'notify.css': {**TEXT_PANEL, '--tone-success': HIB, '--tone-warning': POW, '--tone-error': RED},
        'tasks.css': {
            '--dark-spell-name-text': GOLD, '--dark-body-text': LGREY, '--dark-stat-label-text': SILVER,
            '--dark-stat-value-text': TEAL, '--dark-section-heading-text': TEAL,
            '--dark-objective-text': LGREY, '--tone-success': HIB, '--tone-warning': POW,
            '--zone-here-text': WHITE},
        'dialog.css': SLATE_TEXT,
        'timed-missions.css': {**SLATE_TEXT, '--realm-alb': ALB, '--realm-mid': MID, '--realm-hib': HIB},
        'compass.css': {
            '--c-dark-b1': rgba(WELL_S, 0.59), '--c-dark-b2': rgba(WELL_S, 0.59), '--c-dark-surf': BG,
            '--c-dark-tick': rgba(SILVER, 0.35), '--c-dark-tickmaj': rgba(SILVER, 0.8),
            '--c-dark-acc': GOLD, '--c-dark-char': TEAL, '--c-dark-n': SILVER,
            '--c-dark-text': SILVER, '--c-dark-dim': rgba(SILVER, 0.67), '--c-dark-bd': SILVER,
            '--c-dark-wp': POW, '--c-dark-rally': WHITE,
            '--c-dialscale': '0.5'},  # ours: size of the round dial, 1 = 160px
        'maps.css': {
            '--maps-dark-bg': BG, '--maps-dark-surface': BG, '--maps-dark-surface-2': rgba(WELL_S, 0.75),
            '--maps-dark-map-frame': WELL_S, '--maps-dark-edge': EDGE, '--maps-dark-edge-soft': EDGE_SOFT,
            '--maps-dark-title': WHITE, '--maps-dark-text': LGREY, '--maps-dark-muted': SILVER,
            '--maps-dark-faint': GREY, '--maps-dark-accent': TEAL, '--maps-dark-accent-bright': WHITE,
            '--maps-dark-accent-dim': TEAL, '--maps-dark-on-accent': BG_S, '--maps-dark-scrim': TIP,
            '--maps-dark-panel-floor': BG_S, '--maps-dark-panel-tint': BG_S, '--maps-dark-card': RAISED,
            '--maps-dark-card-well': WELL_S, '--maps-dark-ink-on-dim': BG_S, '--maps-dark-feed': GOLD,
            '--maps-dark-sheen': WHITE},
        'crafting.css': {
            '--teal': TEAL, '--teal-hi': TEAL_HI, '--gold': GOLD, '--gold-hi': GOLD,
            '--gold-edge': rgba(GOLD, 0.42), '--gold-glow': rgba(GOLD, 0.16), '--badge-bg': RAISED,
            '--serif': FONT, '--sans': FONT,
            '--dark-bg-0': BG_S, '--dark-bg-1': BG, '--dark-well': WELL,
            '--dark-edge': rgba(SILVER, 0.55), '--dark-edge-hi': SILVER,
            '--dark-surface-floor': BG_S, '--dark-surface-tint': BG_S, '--dark-surface-well': WELL_S,
            '--dark-surface-well-soft': P['well_soft'], '--dark-surface-deep': WELL_S, '--dark-surface-tile': RAISED,
            '--dark-surface-track': P['black'], '--dark-surface-scrim': P['menu'],
            '--dark-surface-float-hi': RAISED, '--dark-surface-float-lo': BG_S, '--dark-sheen': WHITE,
            '--dark-ink': LGREY, '--dark-ink-dim': SILVER, '--dark-ink-faint': GREY, '--dark-cream': LGREY,
            '--dark-teal-soft': SILVER},
        'war.css': FRONT,
        'logistics.css': {**FRONT, '--dark-surface-float-lo': BG_S, '--dark-teal-soft': SILVER},
        # The shop, item and dialog windows (prism, currency, merchant, vault,
        # market, auction, siege, quests ...) all paint with these --sh-* names.
        'shop.css': {
            '--sh-dark-bg': BG_S, '--sh-dark-surface': WELL_S, '--sh-dark-surface-2': RAISED,
            '--sh-dark-surface-tile': RAISED, '--sh-dark-panel-tint': BG_S, '--sh-dark-sheen': WHITE,
            '--sh-dark-edge': EDGE_SOFT, '--sh-dark-edge-hi': EDGE, '--sh-dark-title': WHITE,
            '--sh-dark-text': LGREY, '--sh-dark-muted': SILVER, '--sh-dark-faint': GREY,
            '--sh-dark-teal': TEAL, '--sh-dark-teal-hi': TEAL_HI, '--sh-dark-teal-soft': TEAL,
            '--sh-dark-gold': GOLD, '--sh-dark-gold-hi': GOLD,
            '--sh-gold-edge': rgba(GOLD, 0.42), '--sh-gold-glow': rgba(GOLD, 0.18),
            '--sh-red': RED},
        # No design switch: the base names.
        'groupbuilder.css': {
            '--bg-0': BG, '--bg-1': BG, '--well': WELL, '--edge': EDGE, '--edge-hi': rgba(SILVER, 0.6),
            '--ink': LGREY, '--ink-dim': SILVER, '--ink-faint': GREY, '--teal': TEAL, '--teal-hi': TEAL_HI,
            '--gold': GOLD, '--gold-hi': GOLD, '--gold-edge': rgba(GOLD, 0.42), '--gold-glow': rgba(GOLD, 0.18),
            '--cream': LGREY, '--red': RED},
        'conquests.css': {'--cq-bg': BG, '--cq-edge': EDGE, '--cq-title': GOLD, '--cq-text': LGREY,
                          '--cq-dim': GREY, '--cq-act': RED},
        'fightreplay.css': {'--fr-face': FONT, '--fr-ink': WHITE, '--fr-ink-2': LGREY, '--fr-ink-3': SILVER,
                            '--fr-ink-4': GREY, '--fr-danger': RED, '--fr-hp-top': HP, '--fr-hp-mid': HP,
                            '--fr-hp-low': HP, '--fr-end-top': END, '--fr-end-low': END,
                            '--fr-pow-top': POW, '--fr-pow-low': POW, '--fr-mez': MEZ},
        'crusades.css': {
            '--bg-window': BG, '--bg-map-area': WELL_S, '--border-window': EDGE, '--color-text': LGREY,
            '--color-accent': TEAL, '--color-muted': GREY, '--color-muted-hover': SILVER,
            '--bg-realm-alb-active': rgba(ALB, 0.4), '--bg-realm-mid-active': rgba(MID, 0.4),
            '--bg-realm-hib-active': rgba(HIB, 0.4), '--color-keep-alb': ALB, '--color-keep-mid': MID,
            '--color-keep-hib': HIB, '--color-keep-none': GREY, '--bg-tooltip': TIP, '--border-tooltip': SILVER,
            '--color-tooltip-info': SILVER, '--color-item': SILVER, '--color-order-type': TEAL,
            '--color-order-target': SILVER, '--color-order-completed': GREY, '--color-group-leader': GOLD,
            '--color-activity': SILVER, '--color-activity-time': GREY, '--color-player': TEAL,
            '--color-empty': GREY},
        'warmap.css': {'--bg-window': BG, '--border-window': EDGE, '--color-text': LGREY, '--color-muted': GREY,
                       '--color-section-hd': TEAL, '--color-alb': ALB, '--color-mid': MID, '--color-hib': HIB,
                       '--color-none': GREY},
    }

    # Presets: the launcher puts these over the module when its preset is "custom".
    PRESETS = {
        'fct': {  # the FCT keeps its own colours (docs/COLOURS.md)
            '--font-size-end': '24px', '--font-size-base': '36px', '--font-size-crit': '48px',
            '--font-family-numbers': FONT,
            # every colour of the FCT, so nothing depends on the launcher's defaults
            '--color-damage-out': F('damage'), '--color-damage-out-crit': F('crit'),
            '--color-damage-in': F('damage_taken'), '--color-damage-in-crit': F('damage_taken_crit'),
            '--color-spell-damage': F('spell_damage'),
            '--color-spell-resist': F('immune'), '--color-pet': F('pet'),
            '--color-healing-out': F('heal'), '--color-healing-out-crit': F('heal_crit'),
            '--color-healing-in': F('heal_res'),
            '--color-miss': F('miss'), '--color-miss-in': F('miss'), '--color-miss-out': F('miss'),
            '--color-block': F('block'), '--color-block-in': F('block'), '--color-block-out': F('block'),
            '--color-parry': F('parry'), '--color-parry-in': F('parry'), '--color-parry-out': F('parry'),
            '--color-evade': F('evade'), '--color-evade-in': F('evade'), '--color-evade-out': F('evade'),
            '--color-morph': F('morph'), '--color-message-0': F('message'),
            '--color-message-1': F('message_alt1'), '--color-message-2': F('message_alt2')},
        'action': {
            '--text': WHITE, '--text-mute': LGREY, '--bg-1': BG, '--bg-2': BG,
            '--cast-fill': BLUE, '--ramp-flash': BLUE, '--ramp-tick': P['black'],
            '--cast-uninterruptable': P['cast_uninterruptible'], '--pet-fill': P['cast_pet'],
            '--style-fill': P['style_fill'], '--style-tick': TEAL, '--style-fail': RED, '--style-grace': RED,
            '--glow-quickcast': P['quickcast_glow'], '--glow-moc': P['moc_glow'],
            '--interrupted-bg': P['interrupted'], '--interrupted-stroke': P['interrupted_edge'], '--interrupted-text': WHITE,
            '--classic-bg-1': BG, '--classic-bg-2': BG, '--classic-bg-darker': WELL_S, '--classic-text': LGREY,
            '--classic-teal': TEAL, '--classic-teal-hi': TEAL_HI, '--classic-interrupted-stroke': RED, '--classic-interrupted-text': WHITE},
        'perf': {'--bg-panel': BG, '--color-label': SILVER, '--color-value': TEAL, '--border-panel': EDGE,
                 '--font-family-mono': FONT, '--radius-panel': '4px'},
        'fight': {
            '--bg-window-tint': BG, '--border-window': EDGE, '--border-header': rgba(SILVER, 0.2),
            '--border-th': rgba(SILVER, 0.12),
            '--bg-realm-alb': rgba(ALB, 0.15), '--bg-realm-alb-hover': rgba(ALB, 0.25), '--bg-realm-alb-alt': rgba(ALB, 0.08),
            '--bg-realm-mid': rgba(MID, 0.15), '--bg-realm-mid-hover': rgba(MID, 0.25), '--bg-realm-mid-alt': rgba(MID, 0.08),
            '--bg-realm-hib': rgba(HIB, 0.15), '--bg-realm-hib-hover': rgba(HIB, 0.25), '--bg-realm-hib-alt': rgba(HIB, 0.08),
            '--color-text': LGREY, '--color-th': GOLD, '--color-class': SILVER, '--color-guild': GREY,
            '--color-mode': SILVER, '--color-close': SILVER, '--color-duration': TEAL, '--color-duration-hover': WHITE,
            '--color-winner': HIB, '--color-loser': RED, '--color-kills': GOLD, '--color-deaths': RED,
            '--color-dmg-done': F('damage'), '--color-dmg-taken': F('damage_taken'), '--color-heal-done': F('heal'),
            '--color-heal-recv': F('heal_res'), '--color-cc': POW},
    }
    return THEME, PRESETS

def scoped_vars(P):
    """Variables that a module declares outside its first :root (on #tasks, on the
    Explorer's panels ...). The customizer does not see them, so they are rewritten
    in place, wherever the module declares them."""
    TEAL, HI, LIT, DARK = P['teal'], P['teal_hi'], P['teal_lit'], P['teal_dark']
    GOLD, SILVER = P['gold'], P['silver']
    bare = lambda hex_: rgba(hex_, 1)[5:-4]  # 'r, g, b', for rgba(var(--accent-rgb), a)
    grad = lambda *stops: 'linear-gradient(180deg, ' + ', '.join(stops) + ')'
    return {
        'timed-missions.css': {'--teal-hi': HI, '--gold-hi': GOLD, '--k-label': SILVER},
        'prism.css': {'--teal-hi': HI, '--gold-hi': GOLD, '--k-label': SILVER},
        # Declared again for Eden - Dark and on .ic-panel, below the first :root.
        'item-card.css': {
            '--ic-d-surface': P['menu'], '--ic-d-tile': P['raised'], '--ic-d-edge': P['edge'],
            '--ic-d-title': P['white'], '--ic-d-text': P['light_grey'], '--ic-d-muted': SILVER,
            '--ic-d-faint': P['grey'], '--ic-d-teal': TEAL, '--ic-d-teal-soft': TEAL, '--ic-d-gold': GOLD},
        'explorer.css': {
            '--accent-rgb': bare(TEAL), '--accent-deep-rgb': bare(TEAL), '--accent-glow': rgba(TEAL, 0.22),
            '--accent-hover': HI, '--status-online': HI, '--accent-bright': HI, '--accent-lit': LIT,
            '--btn-solid-bg': grad('var(--accent-bright) 0%', 'var(--accent-deep) 60%', f'{DARK} 100%'),
            '--btn-solid-bg-hover': grad(f'{LIT} 0%', f'{HI} 60%', f'{TEAL} 100%'),
            '--btn-solid-bg-active': grad('var(--accent-deep) 0%', f'{DARK} 100%'),
            '--btn-solid-fill': grad(f'{LIT} 0%', 'var(--accent-bright) 55%', f'{TEAL} 100%')},
    }

def set_vars(css, values):
    """Give every declaration of the named custom properties a new value."""
    found = set()
    def decl(m):
        if m.group(2) not in values: return m.group(0)
        found.add(m.group(2))
        return m.group(1) + m.group(2) + m.group(3) + values[m.group(2)]
    parts = re.split(r'(/\*.*?\*/)', css, flags=re.S)  # leave comments alone
    css = ''.join(p if p.startswith('/*') else
                  re.sub(r'(^|[;{\s])(--[\w-]+)(\s*:\s*)([^;{}]+)', decl, p) for p in parts)
    return css, sorted(set(values) - found)

# Extra rules, appended to the module: the UI compass look (compass.xml).
# SILVER and RING are filled from the palette; the logo block is left out
# when there is no logo file.
COMPASS_RULES = """
/* ---- TokaZerk (Eden - Dark) ------------------------------------------------
   Look of the TokaZerk UI compass, round dial only. The pointer becomes the
   UI's ring at 12 o'clock, behind the letters and sized from the cardinal
   size. Its centre: radius 64 - 8 * cardscale (label arm 60px, span 4px past
   it, line-height 1). Written by build_overlay.py in the TokaZerk UI. */
.cm-root.design-dark .cm-label span,
.cm-root.design-dark .cm-out { text-shadow: 0 1px 2px rgba(0, 0, 0, 0.85); }
/* Size of the whole dial: --c-dialscale in the first :root, 1 = the launcher's 160px.
   Box and dial follow it. Up to 0.65 the letters NE, SE, SW and NW are too small to
   read and become dots: --c-letters is 1 above that and 0 below. */
.cm-root.design-dark.style-round {
  --cm-w: calc(188px * var(--c-dialscale, 1)); --cm-h: calc(188px * var(--c-dialscale, 1));
  --c-letters: clamp(0, (var(--c-dialscale, 1) - 0.65) * 1000, 1);
}
.cm-root.design-dark.style-round .cm-dial { zoom: var(--c-dialscale, 1); }
.cm-root.design-dark.style-round .cm-label.inter span {
  font-size: calc(9px * var(--c-interscale, 1) * var(--c-letters));
}
.cm-root.design-dark.style-round .cm-label.inter span::before {
  content: ''; display: block; border-radius: 50%; background: var(--c-dim);
  width: calc(6px * (1 - var(--c-letters))); height: calc(6px * (1 - var(--c-letters)));
}
.cm-root.design-dark.style-round .cm-dial { border-width: 1.5px; box-shadow: 0 1px 6px rgba(0, 0, 0, 0.45); }
.cm-root.design-dark.style-round .cm-ring { z-index: 2; }
.cm-root.design-dark.style-round .cm-char { z-index: 3; }
.cm-root.design-dark.style-round .cm-ptr {
  z-index: 1; box-sizing: border-box;
  top: calc(16px + 8px * var(--c-cardscale, 1)); transform: translate(-50%, -50%);
  width: calc(26px * var(--c-cardscale, 1)); height: calc(26px * var(--c-cardscale, 1));
  border: 1.5px solid var(--c-acc); border-radius: 50%;
  background: RING; filter: none;
}
"""
COMPASS_LOGO = """.cm-root.design-dark.style-round .cm-dial::after {
  content: ''; position: absolute; left: 50%; top: 50%; z-index: 0;
  width: 46px; height: 41px; transform: translate(-50%, -50%);
  background: SILVER; pointer-events: none;
  -webkit-mask: url("data:image/png;base64,LOGO") center / contain no-repeat;
          mask: url("data:image/png;base64,LOGO") center / contain no-repeat;
}
.cm-root.design-dark.style-round:not(.no-deg) .cm-dial::after { visibility: hidden; }
"""
# The Windows exe (see .github/workflows/release.yml) carries the logo inside itself.
FROZEN = getattr(sys, 'frozen', False)
DEFAULT_LOGO = (pathlib.Path(sys._MEIPASS) / 'daoc_logo.png' if FROZEN
                else REPO / 'assets/psd-files/tokazerk/daoc_logo.png')

# Toka's figures are wider than Rajdhani's: without this the profession list cuts
# off "Weaponcrafting" and "Leathercrafting".
CRAFTING_RULES = """
/* ---- TokaZerk: room for the wider figures in the profession list ---- */
.prof { padding-left: 4px; padding-right: 4px; }
.prof-s { font-size: 12px; letter-spacing: 0; }
"""

# The launcher paints these column titles in its "upgrade" green; the other shop
# windows have them in silver.
RESULTS_RULES = """
/* ---- TokaZerk: column titles like in the other shop windows ---- */
.mr-sort { color: var(--sh-muted); }
.mr-sort:hover { color: var(--sh-teal-hi); }
"""

def extra_rules(name, P, logo):
    """Rules appended after a module, or ''. logo: path of a PNG or None."""
    if name == 'crafting.css': return CRAFTING_RULES
    if name == 'market-results.css': return RESULTS_RULES
    if name != 'compass.css': return ''
    css = COMPASS_RULES.replace('RING', rgba(P['well_solid'], 0.92))
    if logo:
        data = base64.b64encode(pathlib.Path(logo).read_bytes()).decode()
        css += COMPASS_LOGO.replace('SILVER', P['silver']).replace('LOGO', data)
    return css

# ---- fixed colours in the rules ---------------------------------------------
# Some windows paint with fixed values instead of variables: the launcher's
# bright teal for active tabs, toggles and "ready" marks, and bluish slate for
# their surfaces. In these files every such value outside a custom property is
# rewritten: a teal accent becomes Eden teal, dark or pale teal and slate become
# the neutral grey of the same brightness, so layers keep their contrast.
# The launcher's pale and dull golds become our one gold.
# Not touched: other hues (realms, item quality, compare arrows, warnings) and
# files whose fixed colours are meaning or art (fct, compass skins, item-compare).
LITERAL_FILES = {
    'window-skin.css', 'shop.css', 'maps.css', 'action.css', 'logistics.css',
    'groupbuilder.css', 'quest-dialog.css', 'siege.css', 'search-shelf.css', 'currency.css',
    'appearance-picker.css', 'item-preview.css', 'item-panel.css', 'item-card.css',
    'item-viewport.css', 'twitch.css', 'twitch-poster.css', 'timed-missions.css', 'explorer.css',
    'item-chat-wheel.css', 'market-results.css', 'market.css', 'merchant.css', 'prism.css',
    'player-merchant.css', 'auction.css', 'slot-list.css', 'crafting.css', 'tasks.css',
    'war.css', 'fight.css', 'fightreplay.css', 'conquests.css', 'buffwindow.css', 'concwindow.css',
    'pulsewindow.css', 'tooltip.css', 'notify.css', 'links.css',
}
# Here the custom properties are rewritten too: they sit on the panels of the
# Explorer and the online market, and scoped_vars() names only the accents.
VAR_FILES = {'explorer.css', 'market.css'}
GOLDS = {(245, 215, 155), (240, 212, 146), (210, 178, 104)}
_COLOUR = re.compile(r'#[0-9a-fA-F]{3,8}\b|rgba?\(\s*\d+(?:\s*,\s*|\s+)\d+(?:\s*,\s*|\s+)\d+[^)]*\)')

def _neutral(rgb):
    y = round(0.2126 * rgb[0] + 0.7152 * rgb[1] + 0.0722 * rgb[2])
    return (y, y, y)

def recolour(rgb, teal, gold):
    """New (r, g, b) for an Eden teal, slate or gold, or None to keep it."""
    if rgb in GOLDS: return gold
    import colorsys
    r, g, b = (x / 255 for x in rgb)
    h, l, s = colorsys.rgb_to_hls(r, g, b); h *= 360
    if max(rgb) - min(rgb) < 6: return None                        # already neutral
    if 150 <= h <= 195:                                            # teal / cyan
        return teal if (0.25 <= l <= 0.8 and s >= 0.4) else _neutral(rgb)
    if 195 < h <= 230 and l < 0.25: return _neutral(rgb)           # dark slate
    return None

def _swap(m, teal, gold):
    t = m.group(0)
    if t.startswith('#'):
        h = t[1:]
        if len(h) in (3, 4): h = ''.join(c * 2 for c in h)
        if len(h) not in (6, 8): return t
        new = recolour(tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)), teal, gold)
        return t if new is None else '#' + ''.join(f'{x:02x}' for x in new) + h[6:]
    nums = re.match(r'(rgba?\(\s*)(\d+)((?:\s*,\s*|\s+))(\d+)((?:\s*,\s*|\s+))(\d+)(.*)', t, re.S)
    new = recolour(tuple(int(nums.group(i)) for i in (2, 4, 6)), teal, gold)
    if new is None: return t
    return f'{nums.group(1)}{new[0]}{nums.group(3)}{new[1]}{nums.group(5)}{new[2]}{nums.group(7)}'

# Some windows fix their opacity in the rule (shop 0.86, currency 0.92, map 0.76)
# instead of taking it from the colour. They get the alpha of 'bg', and the map's side
# rails, which lie on top of the window, the alpha of 'well'. The launcher's own
# opacity setting (--overlay-bg-opacity) still works on top.
_FLOOR = re.compile(r'(rgb\(from var\(--(sh-bg|maps-bg|maps-surface)(?:,[^)]*)?\) r g b / calc\()(0?\.\d+)( \* var\(--overlay-bg-opacity)')

def alpha_of(colour):
    m = re.fullmatch(r'rgba\(.*,\s*([\d.]+)\s*\)', colour)
    return m.group(1) if m else '1'

def fixed_opacity(css, P):
    return _FLOOR.sub(lambda m: m.group(1) + alpha_of(P['well' if m.group(2) == 'maps-surface' else 'bg'])
                      + m.group(4), css)

def fixed_colours(css, P, variables=False):
    """Rewrite the fixed colours in all declarations except url(), or, with
    variables, only those in custom properties."""
    teal, gold = (tuple(int(P[n].lstrip('#')[i:i + 2], 16) for i in (0, 2, 4)) for n in ('teal', 'gold'))
    swap = lambda m: _swap(m, teal, gold)
    def decl(m):
        prop, sep, val = m.group(1), m.group(2), m.group(3)
        if prop.startswith('--') != variables or prop == '--fam': return m.group(0)  # --fam: category colours
        parts = re.split(r'(url\([^)]*\))', val)
        return prop + sep + ''.join(p if p.startswith('url(') else _COLOUR.sub(swap, p) for p in parts)
    parts = re.split(r'(/\*.*?\*/)', css, flags=re.S)  # leave comments alone
    return ''.join(p if p.startswith('/*') else
                   re.sub(r'([\w-]+)(\s*:\s*)([^;{}]+)', decl, p) for p in parts)

# Many rules name the launcher's fonts directly or in variables of their own
# (--sans, --serif, --num): they get the family of the palette's font.
_FONTS = re.compile(r'''(?<![\w'"-])(?:(['"])(?:Inter|Rajdhani|Cinzel|Nunito Sans)\1|(?:Inter|Rajdhani|Cinzel)(?![\w'"-]))''')

def fixed_fonts(css, font):
    family = font.split(',')[0].strip()
    return re.sub(r'(?<![\w-])((?:font|font-family|--sans|--serif|--num|--font-[\w-]+)\s*:)([^;{}]+)',
                  lambda m: m.group(1) + _FONTS.sub(family, m.group(2)), css)

# The launcher deletes copies of its shared files (base.css, fonts.css, the
# helper scripts) from the overlay folder within a minute, so the font cannot
# go into base.css: every file the script writes ends with this block, and the
# presets carry the same two variables. A module's sheet loads after base.css,
# so its :root wins.
SHARED = {'base.css', 'fonts.css', 'helpers.js', 'icons.js', 'classes.js', 'zones.js'}

def font_block(font):
    return f'\n:root {{ /* TokaZerk font (build_overlay.py) */ --font-title: {font}; --font-body: {font}; }}\n'

MARK = '/* TokaZerk colours (build_overlay.py, docs/OVERLAY.md in the TokaZerk UI) */'

# ---- asar -------------------------------------------------------------------
def read_asar(path):
    f = open(path, 'rb')
    f.read(4); header_size = struct.unpack('<I', f.read(4))[0]
    f.read(4); json_size = struct.unpack('<I', f.read(4))[0]
    tree = json.loads(f.read(json_size)); base = 8 + header_size
    node = tree
    for part in ('resources', 'overlay'):
        node = node['files'][part]
    def get(name):
        e = node['files'][name]
        f.seek(base + int(e['offset'])); return f.read(e['size']).decode('utf-8')
    return {k for k in node['files']}, get

def find_launcher():
    """('asar', path) or ('appimage', path) of an installed Eden launcher, or None."""
    home = pathlib.Path.home()
    if os.name == 'nt':
        for root in (os.environ.get('LOCALAPPDATA'), os.environ.get('PROGRAMFILES'),
                     os.environ.get('PROGRAMFILES(X86)')):
            if not root: continue
            for sub in ('Programs/eden-launcher', 'Programs/Eden Launcher', 'eden-launcher', 'Eden Launcher'):
                p = pathlib.Path(root) / sub / 'resources/app.asar'
                if p.is_file(): return ('asar', p)
        return None
    # A desktop entry names the AppImage the user really starts.
    for d in (home / '.local/share/applications', pathlib.Path('/usr/share/applications')):
        for e in sorted(d.glob('*eden*launcher*.desktop')) if d.is_dir() else ():
            for line in e.read_text(errors='ignore').splitlines():
                if line.startswith('Exec='):
                    for word in line[5:].split():
                        if word.lower().endswith('.appimage') and pathlib.Path(word).is_file():
                            return ('appimage', pathlib.Path(word))
    for d in (home / 'AppImages', home / 'Applications', home / '.local/bin', home / 'Downloads',
              pathlib.Path('/opt')):
        if d.is_dir():
            hits = sorted((p for p in d.iterdir() if re.search(r'eden.*launcher.*\.appimage$', p.name, re.I)),
                          key=lambda p: p.stat().st_mtime, reverse=True)
            if hits: return ('appimage', hits[0])
    for p in (pathlib.Path('/opt/eden-launcher/resources/app.asar'),
              pathlib.Path('/usr/lib/eden-launcher/resources/app.asar')):
        if p.is_file(): return ('asar', p)
    return None

def load_palette(path):
    """Palette, extra variables and extra presets from a JSON file (see --write-palette)."""
    data = json.loads(pathlib.Path(path).read_text(encoding='utf-8'))
    unknown = sorted(set(data.get('palette', {})) - set(DEFAULT_PALETTE))
    if unknown: sys.exit(f'{path}: unknown palette names: {", ".join(unknown)}')
    return ({**DEFAULT_PALETTE, **data.get('palette', {})},
            data.get('overrides', {}), data.get('presets', {}))

def asar_from_appimage(appimage, tmp):
    subprocess.run([str(appimage), '--appimage-extract', 'resources/app.asar'], cwd=tmp,
                   check=True, stdout=subprocess.DEVNULL)
    return pathlib.Path(tmp) / 'squashfs-root/resources/app.asar'

# ---- first :root -------------------------------------------------------------
def first_root(s):
    """(start, end) of the body of the first :root block, comments skipped."""
    pat = re.compile(r'/\*.*?\*/|(:root\s*\{)', re.S); i = 0
    while True:
        m = pat.search(s, i)
        if not m: raise ValueError('no :root block')
        if m.group(1): break
        i = m.end()
    j, depth = m.end(), 1
    while depth:
        if s.startswith('/*', j): j = s.index('*/', j) + 2; continue
        depth += {'{': 1, '}': -1}.get(s[j], 0); j += 1
    return m.end(), j - 1

def declared(body):
    return set(re.findall(r'(--[\w-]+)\s*:', re.sub(r'/\*.*?\*/', '', body, flags=re.S)))

# Variables of our own rules, which no launcher file declares.
OWN_VARS = {'--c-dialscale'}

def themed(css, values, extra=''):
    a, b = first_root(css)
    body = css[a:b]
    unknown = sorted(set(values) - declared(body) - OWN_VARS)
    block = '\n  ' + MARK + '\n' + ''.join(f'  {k}: {v};\n' for k, v in values.items())
    return css[:a] + body.rstrip() + block + css[b:] + extra, unknown

def preset_css(values):
    return ':root {\n' + ''.join(f'  {k}: {v};\n' for k, v in values.items()) + '}\n'

# ---- share codes ----------------------------------------------------------------
# The launcher's Customize Overlays shares one overlay as a code: base64 of
# {"version": 1 (2 for fct), "overlay": id, "vars": {css var: value},
#  "customVars": {option: value}}. "Import settings" takes it. A code carries only
# the variables of the first :root and the options in <module>.vars.json; the
# extra rules (compass ring and logo), fixed-colour rewrites, scoped variables
# and the font do not travel with it.

def root_values(css):
    a, b = first_root(css)
    body = re.sub(r'/\*.*?\*/', '', css[a:b], flags=re.S)
    return {k: v.strip() for k, v in re.findall(r'(--[\w-]+)\s*:\s*([^;]+);', body)}

def share_code(overlay, vars_, custom):
    data = {'version': 2 if overlay == 'fct' else 1, 'overlay': overlay, 'vars': vars_}
    if custom: data['customVars'] = custom
    return base64.b64encode(json.dumps(data, separators=(',', ':'), ensure_ascii=False).encode()).decode()

def write_share(dest, names, get, THEME, PRESETS, files, profile_dir, P, logo):
    """Share codes for every overlay in share-codes.txt, and the compass as files."""
    dest.mkdir(parents=True, exist_ok=True)
    overlays = sorted({n[:-4] for n in THEME if n.endswith('.css')} | set(PRESETS))
    lines, skipped = [], []
    for ov in overlays:
        if f'{ov}.html' not in names or f'{ov}.css' not in names: skipped.append(ov); continue
        try: shipped = root_values(get(f'{ov}.css'))
        except ValueError: skipped.append(ov); continue
        wanted = {**THEME.get(f'{ov}.css', {}), **PRESETS.get(ov, {})}
        vars_ = {k: v for k, v in wanted.items() if k in shipped and shipped[k] != v}
        custom = {}
        vf, pf = f'{ov}.vars.json', (profile_dir / f'{ov}.vars-values.json' if profile_dir else None)
        if vf in names and pf and pf.is_file():
            defaults = {d['name']: d.get('default') for d in json.loads(get(vf)) if 'name' in d}
            saved = json.loads(pf.read_text(encoding='utf-8'))
            custom = {k: v for k, v in saved.items() if k in defaults and defaults[k] != v}
        if not vars_ and not custom: continue
        lines.append(f'## {ov} ({len(vars_)} colours/values, {len(custom)} options)\n{share_code(ov, vars_, custom)}\n')
    head = ('TokaZerk overlay settings for the Eden launcher, one share code per overlay.\n'
            'Apply: Customize Overlays > pick the overlay > Tools > Import settings > paste > Save Changes.\n'
            'Design "Eden - Dark". Made by build_overlay.py (TokaZerk UI).\n'
            'The compass ring and logo are not in the code: see the compass folder.\n\n')
    (dest / 'share-codes.txt').write_text(head + '\n'.join(lines), encoding='utf-8')
    comp = dest / 'compass'; comp.mkdir(exist_ok=True)
    (comp / 'compass.css').write_text(files['compass.css'], encoding='utf-8')
    (comp / 'compass-tokazerk.css').write_text(
        root_block(THEME['compass.css']) + extra_rules('compass.css', P, logo), encoding='utf-8')
    (comp / 'README.md').write_text(COMPASS_README, encoding='utf-8')
    print(f'wrote {dest / "share-codes.txt"} ({len(lines)} overlays) and {comp}/')
    if skipped: print('no share code (no customizer of their own):', ', '.join(skipped))

def root_block(values):
    return ':root {\n' + ''.join(f'  {k}: {v};\n' for k, v in values.items()) + '}\n'

COMPASS_README = """# TokaZerk compass for the Eden launcher overlay

The look of the TokaZerk UI compass in the **Round dial** style with the
**Eden - Dark** design: a gold ring as view pointer at 12 o'clock, behind the
letters, the DAoC logo in silver in the middle, silver letters and rim.

Settings it is made for: Style "Round dial", Cardinal size and In-between
size 155 %.

## Size

One variable sets the size of the whole dial, `--c-dialscale` in the first
`:root` of both files. Ring, logo, letters and the window box follow it.

| `--c-dialscale` | Dial | NE, SE, SW, NW |
|---|---|---|
| `1` | 160px, the launcher's size | letters |
| `0.7` | 112px | letters |
| `0.5` (ours) | 80px | dots |
| `0.4` | 64px | dots |

Up to 0.65 the four letters are too small to read, so they become dots.

To make it an option for players, a slider in `compass.vars.json` could set the
variable on `.cm-root`, the way "Cardinal size (%)" sets `--c-cardscale`:

```json
{ "name": "dialSize", "kind": "slider", "label": "Dial size (%)", "default": 100,
  "min": 40, "max": 150, "step": 5, "group": "Layout",
  "showWhen": { "style": ["Round dial"] } }
```

`compass.js` then has to set `--c-dialscale` to `dialSize / 100`. Without the
variable the rules fall back to 1.

## Files

- `compass.css`: the launcher's compass.css of this version with our values
  and rules, ready to drop into the overlay folder.
- `compass-tokazerk.css`: only what we add: the variables (first :root) and
  the rules. They only act on `.cm-root.design-dark.style-round`, so other
  styles and the light design stay as they are. The logo is a CSS mask with
  the PNG inline (base64).

Colours: disc #0A0A0A, rim, letters and logo #CCCDD2, ring #E2B862 on
#0A0A0A, facing marker #38A59D. The share code for the compass (colours and
options) is in share-codes.txt.
"""

# Launcher options that belong to the look. Stored per profile; a value the player has
# already set is kept.
OPTIONS = {
    'compass': {'style': 'Round dial', 'cardSize': 155, 'interSize': 155},
    'group-pets': {'dense': True, 'tint': 100, 'lowAnim': 'Glow pulse'},
}

def write_options(folder):
    for mod, wanted in OPTIONS.items():
        p = folder / f'{mod}.vars-values.json'
        saved = json.loads(p.read_text(encoding='utf-8')) if p.is_file() else {}
        merged = {**wanted, **saved}
        if merged != saved:
            folder.mkdir(parents=True, exist_ok=True)
            p.write_text(json.dumps(merged, indent=2) + '\n', encoding='utf-8')
            print(f'options set for {mod}:', ', '.join(k for k in wanted if k not in saved))

# Window alpha of the game itself. Our windows are made for the values of Eden's
# default.ini. Characters the client set up without that file have its built-in 100 in
# every window and look much darker. Only that untouched pattern is changed: one window at
# another value means the player has chosen, and the file stays as it is.
# The summary (CharInfo) and target (Custom2) windows belong at 100: solid bars. Eden's
# default.ini has the summary at 68. It is raised while all other windows still have
# Eden's values, so a new character gets it and own settings stay.
# {window: {field after "=": alpha}}, the same in all resolutions of Eden's default.ini
WINDOW_ALPHA = {
    **{w: {3: 68} for w in ('MiniGroup', 'MiniConc', 'MiniFriends', 'MiniPet', 'GroupFinder',
                            'Title', 'Mount', 'Community', 'MenuBar', 'NewGroup', 'NewSummary', 'FloatTarget')},
    **{w: {2: 68} for w in ('GroupBuffs', 'CasualGroupFinder', 'MapWindow')},
    'Stats': {4: 68, 5: 80, 6: 68, 7: 68, 8: 68, 9: 68, 18: 68},
    'TimeDisplay': {3: 38},
}
SUMMARY, SUMMARY_FIELD, SUMMARY_ALPHA = 'CharInfo', 3, ('68', '100')  # Eden's value, ours
CHAT_ALPHA = {'Main': 58, 'Combat': 38}
CHAT_FIELD = 5  # ChatWindowN=name,x,y,width,height,alpha,font alpha,...

def eden_alpha(data):
    """The character file with the window alphas our windows are made for, or None when it needs no change."""
    lines = data.decode('latin-1').split('\n')
    section, found = '', {}
    for i, line in enumerate(lines):
        text = line.strip()
        if text.startswith('['): section = text
        elif '=' in text:
            key, value = text.split('=', 1)
            if section == '[Panels]' and (key in WINDOW_ALPHA or key == SUMMARY): found[key] = (i, value.split(','))
            elif re.fullmatch(r'ChatWindow\d+', key): found[key] = (i, value.split(','))
    panels = [k for k in found if k in WINDOW_ALPHA and k != 'TimeDisplay']
    def all_at(value):
        return len(panels) >= 10 and all(
            n < len(found[k][1]) and found[k][1][n] == (value or str(a)) for k in panels for n, a in WINDOW_ALPHA[k].items())
    if all_at(None) and SUMMARY in found:
        f = found[SUMMARY][1]
        if len(f) > SUMMARY_FIELD and f[SUMMARY_FIELD] == SUMMARY_ALPHA[0]: f[SUMMARY_FIELD] = SUMMARY_ALPHA[1]
    if all_at('100'):
        for k, (i, f) in found.items():
            want = WINDOW_ALPHA.get(k) or ({CHAT_FIELD: CHAT_ALPHA[f[0]]} if f[0] in CHAT_ALPHA else {})
            for n, a in want.items():
                if n < len(f) and f[n] == '100': f[n] = str(a)
    # A chat window shows the alpha of its active tab. Tabs of one window share its place
    # and size; a tab still at 100 gets the alpha of the window's Main or Combat tab.
    chats = [f for k, (i, f) in found.items() if k.startswith('ChatWindow') and len(f) > CHAT_FIELD]
    for f in chats:
        if f[CHAT_FIELD] != '100': continue
        lead = next((g for g in chats if g[0] in CHAT_ALPHA and g[1:5] == f[1:5] and g[CHAT_FIELD] != '100'), None)
        if lead: f[CHAT_FIELD] = lead[CHAT_FIELD]
    for k, (i, f) in found.items():
        end = '\r' if lines[i].endswith('\r') else ''
        lines[i] = f'{k}={",".join(f)}{end}'
    out = '\n'.join(lines).encode('latin-1')
    return out if out != data else None

def character_dirs(config=None):
    """Folders with Eden's character files: %APPDATA%, else the Wine prefix this repo lies in
    and the Wine and Proton prefixes named in the launcher's config.json."""
    sub = 'Electronic Arts/Dark Age of Camelot/eden'
    if os.name == 'nt': return [d for d in [pathlib.Path(os.environ['APPDATA']) / sub] if d.is_dir()]
    drives = [d for d in pathlib.Path(__file__).resolve().parents if d.name == 'drive_c'][:1]
    try: cfg = json.loads(config.read_text(encoding='utf-8')) if config else {}
    except (OSError, ValueError): cfg = {}
    for key in ('protonPrefix', 'winePrefix'):
        if isinstance(cfg.get(key), str) and cfg[key]:
            prefix = pathlib.Path(cfg[key]).expanduser()
            drives += [prefix / 'pfx/drive_c', prefix / 'drive_c']
    dirs = {}
    for drive in drives:
        for d in sorted(drive.glob(f'users/*/AppData/Roaming/{sub}')):
            if d.is_dir(): dirs.setdefault(d.resolve(), d)
    return list(dirs.values())

def game_running():
    cmd = ['tasklist'] if os.name == 'nt' else ['ps', '-eo', 'comm']  # names only: arguments also match editors
    try: out = subprocess.run(cmd, capture_output=True, text=True, errors='replace').stdout
    except OSError: return False
    # Eden starts eden.dll through eden.exe (Proton) or game.dll; Wine shows the .exe name
    return any(n in out.lower() for n in ('game.dll', 'eden.dll', 'eden.exe', 'camelot.exe'))

def write_window_alpha(dirs, dry_run):
    if not dirs:
        print('! no character files found: window alphas not checked (use --characters PATH)'); return
    for d in dirs:
        todo = {}
        for p in sorted(d.glob('*.ini')):
            if not p.name.startswith('BACKUP_') and (new := eden_alpha(p.read_bytes())): todo[p] = new
        if not todo: print('window alphas: nothing to change'); continue
        if dry_run:
            print(f'would set the window alphas for {len(todo)} characters:', ', '.join(p.stem for p in todo))
            continue
        if game_running():
            print(f'! the game is running and would write its values back: {len(todo)} characters still have '
                  'the wrong window alpha. Close the game and run this again.'); return
        backup = d.with_name(f'{d.name}-backup-{time.strftime("%Y-%m-%d-%H%M%S")}')
        backup.mkdir()
        for p, new in todo.items():
            shutil.copy2(p, backup / p.name); p.write_bytes(new)
        print(f'window alphas: set for {len(todo)} characters, backup: {backup}')

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--appimage', help='the Eden launcher AppImage (found on its own when left out)')
    ap.add_argument('--asar', help="the launcher's resources/app.asar, instead of the AppImage")
    ap.add_argument('--overlay', help="overlay folder of the launcher's settings")
    ap.add_argument('--palette', help='JSON file with palette, overrides and presets (see --write-palette)')
    ap.add_argument('--write-palette', metavar='FILE', help='save the default palette as JSON and stop')
    ap.add_argument('--logo', help='PNG for the middle of the compass (default: the DAoC logo of the repo)')
    ap.add_argument('--no-logo', action='store_true', help='compass without a logo')
    ap.add_argument('--dry-run', action='store_true', help='only report, write nothing')
    ap.add_argument('--share', metavar='DIR', help='write share codes and the compass folder to DIR, '
                    'leave the overlay folder alone')
    ap.add_argument('--profile', default='default',
                    help='launcher profile that gets the options, or whose options go into the share codes '
                    '(default: default)')
    ap.add_argument('--characters', metavar='DIR', help="folder with the game's character files (*.ini)")
    ap.add_argument('--no-characters', action='store_true', help='leave the character files alone')
    o = ap.parse_args()

    if o.write_palette:
        pathlib.Path(o.write_palette).write_text(json.dumps(
            {'palette': DEFAULT_PALETTE, 'overrides': {}, 'presets': {}}, indent=2) + '\n', encoding='utf-8')
        print(f'wrote {o.write_palette}'); return
    P, overrides, extra_presets = load_palette(o.palette) if o.palette else (dict(DEFAULT_PALETTE), {}, {})
    THEME, PRESETS = make_theme(P)
    for name, values in overrides.items(): THEME[name] = {**THEME.get(name, {}), **values}
    for mod in PRESETS:
        PRESETS[mod] = {'--font-title': P['font'], '--font-body': P['font'], **PRESETS[mod]}
    for mod, values in extra_presets.items(): PRESETS[mod] = {**PRESETS.get(mod, {}), **values}
    # The same values in the module itself: that is what the launcher shows as long as
    # nobody has picked the preset "custom" (FCT, Action, Perf, Fight).
    for mod, values in PRESETS.items():
        THEME[f'{mod}.css'] = {**{k: v for k, v in values.items() if k not in ('--font-title', '--font-body')},
                               **THEME.get(f'{mod}.css', {})}

    logo = None
    if not o.no_logo:
        logo = pathlib.Path(o.logo) if o.logo else DEFAULT_LOGO
        if not logo.is_file():
            if o.logo: sys.exit(f'logo not found: {logo}')
            print(f'! no logo at {logo}: compass without logo (use --logo PATH)'); logo = None

    if o.overlay: out = pathlib.Path(o.overlay)
    elif os.name == 'nt': out = pathlib.Path(os.environ['APPDATA']) / 'eden-launcher/overlay'
    else: out = pathlib.Path.home() / '.config/eden-launcher/overlay'
    if not out.is_dir(): sys.exit(f'overlay folder not found: {out} (use --overlay PATH)')
    chars = [] if o.no_characters else [pathlib.Path(o.characters)] if o.characters \
        else character_dirs(out.parent / 'config.json')

    if o.asar: source = ('asar', pathlib.Path(o.asar))
    elif o.appimage: source = ('appimage', pathlib.Path(o.appimage))
    else:
        source = find_launcher()
        if not source: sys.exit('Eden launcher not found: use --appimage PATH or --asar PATH')
    if not source[1].is_file(): sys.exit(f'not found: {source[1]}')
    print(f'launcher: {source[1]}')

    with tempfile.TemporaryDirectory() as tmp:
        asar = source[1] if source[0] == 'asar' else asar_from_appimage(source[1], tmp)
        names, get = read_asar(asar)
        files = {}
        for name, values in THEME.items():
            if name not in names:
                print(f'! {name}: not in this launcher version, skipped'); continue
            css, unknown = themed(get(name), values, extra_rules(name, P, logo))
            if unknown: print(f'! {name}: no longer declares {", ".join(unknown)}')
            files[name] = css
        for name, values in scoped_vars(P).items():
            if name not in names: print(f'! {name}: not in this launcher version, skipped'); continue
            src = files.get(name) or get(name)
            if name in VAR_FILES: src = fixed_colours(src, P, variables=True)
            css, unknown = set_vars(src, values)
            if unknown: print(f'! {name}: no longer declares {", ".join(unknown)}')
            files[name] = css
        for name in sorted(LITERAL_FILES):
            if name not in names: print(f'! {name}: not in this launcher version, skipped'); continue
            src = files.get(name) or get(name)
            if name in VAR_FILES and name not in files: src = fixed_colours(src, P, variables=True)
            css = fixed_opacity(fixed_colours(src, P), P)
            if name not in THEME: css += extra_rules(name, P, logo)
            if css != src or name in files: files[name] = css
        files = {n: fixed_fonts(css, P['font']) + font_block(P['font']) for n, css in files.items() if n not in SHARED}
        # Any other copy of a launcher file (css, vars.json, geometry, wasm, svg)
        # only hides the newer one the launcher ships: remove it.
        stale = [p.name for p in out.iterdir()
                 if p.is_file() and p.name not in files and p.name in names]
        if o.share:
            prof = out / 'profiles' / o.profile.replace(':', '%3A')
            write_share(pathlib.Path(o.share), names, get, THEME, PRESETS, files,
                        prof if prof.is_dir() else None, P, logo)
            return

    if o.dry_run:
        print('would write:', ', '.join(sorted(files)))
        print('would write presets:', ', '.join(f'{m}-presets/custom.css' for m in PRESETS))
        print('would remove (stale copies):', ', '.join(sorted(stale)) or '-')
        if not o.no_characters: write_window_alpha(chars, True)
        return
    backup = out.with_name(f'overlay-backup-{time.strftime("%Y-%m-%d-%H%M%S")}')
    n = 1
    while backup.exists():  # two runs in the same second
        n += 1; backup = out.with_name(f'overlay-backup-{time.strftime("%Y-%m-%d-%H%M%S")}-{n}')
    shutil.copytree(out, backup)
    for name, css in files.items():
        (out / name).write_text(css, encoding='utf-8')
    for name in stale:
        (out / name).unlink()
    for mod, values in PRESETS.items():
        d = out / f'{mod}-presets'; d.mkdir(exist_ok=True)
        (d / 'custom.css').write_text(preset_css(values), encoding='utf-8')
    write_options(out / 'profiles' / o.profile.replace(':', '%3A'))
    print(f'backup: {backup}')
    print(f'wrote {len(files)} modules and {len(PRESETS)} presets, removed stale: {", ".join(stale) or "-"}')
    if not o.no_characters: write_window_alpha(chars, False)
    print('Shown at the next game start. Leave Design on "Eden - Dark", that is the default.')

if __name__ == '__main__':
    if not FROZEN: main()
    else:
        # Started with a double click: keep the window open until the result is read.
        try: main()
        except SystemExit as e:
            if e.code not in (None, 0): print(e.code if isinstance(e.code, str) else f'error {e.code}')
        except Exception as e: print(f'error: {e}')
        try: input('\nPress Enter to close.')
        except EOFError: pass  # no console input, e.g. in the release build
