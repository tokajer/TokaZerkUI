#!/usr/bin/env python3
"""Give the Eden launcher overlays the colours of the TokaZerk UI.

Reads the overlay files the launcher ships (resources/app.asar), writes the
colours below into the first :root block of each module and saves the result
in the launcher's overlay folder. Run it again after every launcher update:
an override that stays behind goes stale, because it replaces the newer file.

    python3 assets/overlay/build_overlay.py                 # Linux, AppImage
    python3 assets/overlay/build_overlay.py --asar PATH     # Windows or extracted

Explained in docs/OVERLAY.md, colours from docs/COLOURS.md.
"""
import argparse, base64, json, os, pathlib, re, shutil, struct, subprocess, sys, tempfile, time

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parent.parent

# ---- palette (docs/COLOURS.md) ---------------------------------------------
BG = 'rgba(21, 21, 21, 0.83)'      # window background #151515, alpha 212
BG_S = '#151515'                   # the same, opaque
TIP = 'rgba(12, 12, 12, 0.96)'     # tooltip #0C0C0C, alpha 245
RAISED = '#1c1c1c'                 # raised panel
WELL = 'rgba(10, 10, 10, 0.83)'    # input fields and lists #0A0A0A, alpha 213
WELL_S = '#0a0a0a'
EDGE = 'rgba(204, 205, 210, 0.35)'
EDGE_SOFT = 'rgba(204, 205, 210, 0.15)'
SILVER, LGREY, WHITE, GREY = '#cccdd2', '#e5e5e5', '#ffffff', '#808080'
TEAL, GOLD = '#38a59d', '#e2b862'
RED = '#c22f2f'                                   # warnings
HP, END, POW, BLUE, PET = '#721010', '#1c7507', '#f1d032', '#1f4169', '#93541c'
ALB, MID, HIB = '#c22f2f', '#3f6fd8', '#3c9a46'
MEZ, DISEASE, NEARSIGHT = '#00ffff', '#fd8f4d', '#d19dfb'
FONT = "'Toka', sans-serif"        # the launcher's 'Toka' is IBM Plex Sans, the UI font

def rgba(hex_, a):
    h = hex_.lstrip('#')
    return f'rgba({int(h[0:2],16)}, {int(h[2:4],16)}, {int(h[4:6],16)}, {a})'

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
    '--teal': TEAL, '--gold': GOLD, '--red': RED, '--alb': ALB, '--mid': MID, '--hib': HIB,
    '--dark-bg-1': BG, '--dark-surface-floor': BG_S, '--dark-surface-tint': BG_S,
    '--dark-sheen': WHITE, '--dark-ink': LGREY, '--dark-ink-dim': SILVER,
    '--dark-ink-faint': GREY, '--dark-cream': LGREY,
}

THEME = {
    'base.css': {'--font-title': FONT, '--font-body': FONT},
    'buffwindow.css': {'--bw-debuff': RED, '--bw-immunity': SILVER, '--bw-low': POW,
                       '--bw-pulse': TEAL, '--bw-resist': '#b300b3', '--bw-coexist': RED},
    'debuffwindow.css': {'--bw-debuff': RED, '--bw-immunity': SILVER, '--bw-low': POW, '--bw-pulse': TEAL},
    'concwindow.css': {'--cw-pool': BLUE, '--cw-pool-high': POW, '--cw-pool-full': RED,
                       '--cw-mine': POW, '--cw-charge': PET},
    'pulsewindow.css': {'--pw-bar': BLUE, '--pw-tick': WHITE, '--pw-num': WHITE, '--pw-warn': RED},
    'storm.css': {'--storm-fill': '#800080', '--bg-darker': BG},
    'links.css': {'--link-guard': END, '--link-protect': BLUE, '--link-intercept': POW, '--link-engage': HP},
    'hidder.css': {'--color-text': TEAL},
    'cooldown.css': {'--bg-icon': RAISED, '--border-icon': EDGE, '--color-name': LGREY, '--color-timer': WHITE},
    'group-pets.css': {
        '--gp-cc-mez': MEZ, '--gp-cc-stun': BLUE, '--gp-cc-root': POW, '--gp-cc-disease': DISEASE,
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
        '--c-dark-wp': POW, '--c-dark-rally': WHITE},
    'maps.css': {
        '--maps-dark-bg': BG, '--maps-dark-surface': BG, '--maps-dark-surface-2': WELL,
        '--maps-dark-map-frame': WELL_S, '--maps-dark-edge': EDGE, '--maps-dark-edge-soft': EDGE_SOFT,
        '--maps-dark-title': WHITE, '--maps-dark-text': LGREY, '--maps-dark-muted': SILVER,
        '--maps-dark-faint': GREY, '--maps-dark-accent': TEAL, '--maps-dark-accent-bright': WHITE,
        '--maps-dark-accent-dim': TEAL, '--maps-dark-on-accent': BG_S, '--maps-dark-scrim': TIP,
        '--maps-dark-panel-floor': BG_S, '--maps-dark-panel-tint': BG_S, '--maps-dark-card': RAISED,
        '--maps-dark-card-well': WELL_S, '--maps-dark-ink-on-dim': BG_S, '--maps-dark-feed': GOLD,
        '--maps-dark-sheen': WHITE},
    'crafting.css': {
        '--teal': TEAL, '--gold': GOLD, '--gold-edge': rgba(GOLD, 0.42), '--gold-glow': rgba(GOLD, 0.16),
        '--serif': FONT, '--sans': FONT,
        '--dark-bg-0': BG_S, '--dark-bg-1': BG, '--dark-well': WELL,
        '--dark-edge': rgba(SILVER, 0.55), '--dark-edge-hi': SILVER,
        '--dark-surface-floor': BG_S, '--dark-surface-tint': BG_S, '--dark-surface-well': WELL_S,
        '--dark-surface-well-soft': '#0f0f0f', '--dark-surface-deep': WELL_S, '--dark-surface-tile': RAISED,
        '--dark-surface-track': '#000000', '--dark-surface-scrim': '#0c0c0c',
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
        '--sh-dark-teal': TEAL, '--sh-dark-teal-soft': TEAL, '--sh-dark-gold': GOLD,
        '--sh-red': RED},
    'item-card.css': {
        '--ic-d-surface': '#0c0c0c', '--ic-d-tile': RAISED, '--ic-d-edge': EDGE, '--ic-d-title': WHITE,
        '--ic-d-text': LGREY, '--ic-d-muted': SILVER, '--ic-d-faint': GREY, '--ic-d-teal': TEAL,
        '--ic-d-teal-soft': TEAL, '--ic-d-gold': GOLD},
    # No design switch: the base names.
    'groupbuilder.css': {
        '--bg-0': BG_S, '--bg-1': BG, '--well': WELL, '--edge': EDGE, '--edge-hi': rgba(SILVER, 0.6),
        '--ink': LGREY, '--ink-dim': SILVER, '--ink-faint': GREY, '--teal': TEAL, '--gold': GOLD,
        '--gold-edge': rgba(GOLD, 0.42), '--gold-glow': rgba(GOLD, 0.18), '--cream': LGREY, '--red': RED},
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
        '--font-family-numbers': FONT, '--color-message-0': '#6d5e41', '--color-message-1': '#88bbff',
        '--color-message-2': '#c0c0c0', '--color-pet': '#22d3ee', '--color-healing-in': '#00d6c7',
        '--color-healing-out': '#005dd6', '--color-healing-out-crit': '#00a0d6', '--color-evade-in': '#4ade80',
        '--color-parry-in': '#c084fc', '--color-block-in': '#60a5fa', '--color-damage-out-crit': '#b300b3',
        '--color-miss': '#c0c0c0'},
    'action': {
        '--text': WHITE, '--text-mute': LGREY, '--bg-1': BG, '--bg-2': BG,
        '--cast-fill': BLUE, '--ramp-flash': BLUE, '--ramp-tick': '#000000',
        '--cast-uninterruptable': 'rgba(255, 255, 255, 0.75)', '--pet-fill': '#22d3ee',
        '--style-fill': '#ffa500', '--style-tick': TEAL, '--style-fail': RED, '--style-grace': RED,
        '--glow-quickcast': '#ffa500', '--glow-moc': '#c89bff',
        '--interrupted-bg': '#800080', '--interrupted-stroke': '#b300b3', '--interrupted-text': WHITE,
        '--classic-bg-1': BG, '--classic-bg-2': BG, '--classic-bg-darker': WELL_S, '--classic-text': LGREY,
        '--classic-teal': TEAL, '--classic-interrupted-stroke': RED, '--classic-interrupted-text': WHITE},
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
        '--color-dmg-done': '#ffa500', '--color-dmg-taken': '#ff0000', '--color-heal-done': '#005dd6',
        '--color-heal-recv': '#00d6c7', '--color-cc': POW},
}

# Extra rules, appended to the module: the UI compass look (compass.xml).
COMPASS_RULES = '''
/* ---- TokaZerk (Eden - Dark) ------------------------------------------------
   Look of the TokaZerk UI compass, round dial only. The pointer becomes the
   UI's ring at 12 o'clock, behind the letters and sized from the cardinal
   size. Its centre: radius 64 - 8 * cardscale (label arm 60px, span 4px past
   it, line-height 1). Written by build_overlay.py in the TokaZerk UI. */
.cm-root.design-dark .cm-label span,
.cm-root.design-dark .cm-out { text-shadow: 0 1px 2px rgba(0, 0, 0, 0.85); }
.cm-root.design-dark.style-round .cm-dial { border-width: 1.5px; box-shadow: 0 1px 6px rgba(0, 0, 0, 0.45); }
.cm-root.design-dark.style-round .cm-ring { z-index: 2; }
.cm-root.design-dark.style-round .cm-char { z-index: 3; }
.cm-root.design-dark.style-round .cm-ptr {
  z-index: 1; box-sizing: border-box;
  top: calc(16px + 8px * var(--c-cardscale, 1)); transform: translate(-50%, -50%);
  width: calc(26px * var(--c-cardscale, 1)); height: calc(26px * var(--c-cardscale, 1));
  border: 1.5px solid var(--c-acc); border-radius: 50%;
  background: rgba(10, 10, 10, 0.92); filter: none;
}
.cm-root.design-dark.style-round .cm-dial::after {
  content: ''; position: absolute; left: 50%; top: 50%; z-index: 0;
  width: 46px; height: 41px; transform: translate(-50%, -50%);
  background: #cccdd2; pointer-events: none;
  -webkit-mask: url("data:image/png;base64,LOGO") center / contain no-repeat;
          mask: url("data:image/png;base64,LOGO") center / contain no-repeat;
}
.cm-root.design-dark.style-round:not(.no-deg) .cm-dial::after { visibility: hidden; }
'''
def extra_rules(name):
    if name == 'compass.css':
        logo = base64.b64encode((REPO / 'assets/psd-files/tokazerk/daoc_logo.png').read_bytes()).decode()
        return COMPASS_RULES.replace('LOGO', logo)
    return ''

# ---- fixed colours in the rules ---------------------------------------------
# Some windows paint with fixed values instead of variables: the launcher's
# bright teal for active tabs, toggles and "ready" marks, and bluish slate for
# their surfaces. In these files every such value outside a custom property is
# rewritten: a teal accent becomes Eden teal, dark or pale teal and slate become
# the neutral grey of the same brightness, so layers keep their contrast.
# Not touched: other hues (realms, item quality, compare arrows, warnings) and
# files whose fixed colours are meaning or art (fct, compass skins, item-compare).
LITERAL_FILES = {
    'base.css', 'window-skin.css', 'shop.css', 'maps.css', 'action.css', 'logistics.css',
    'groupbuilder.css', 'quest-dialog.css', 'siege.css', 'search-shelf.css', 'currency.css',
    'appearance-picker.css', 'item-preview.css', 'item-panel.css', 'item-card.css',
    'item-viewport.css', 'twitch.css', 'twitch-poster.css', 'timed-missions.css', 'explorer.css',
    'item-chat-wheel.css', 'market-results.css', 'market.css', 'merchant.css', 'prism.css',
    'player-merchant.css', 'auction.css', 'slot-list.css', 'crafting.css', 'tasks.css',
}
_TEAL = (0x38, 0xa5, 0x9d)
_COLOUR = re.compile(r'#[0-9a-fA-F]{3,8}\b|rgba?\(\s*\d+(?:\s*,\s*|\s+)\d+(?:\s*,\s*|\s+)\d+[^)]*\)')

def _neutral(rgb):
    y = round(0.2126 * rgb[0] + 0.7152 * rgb[1] + 0.0722 * rgb[2])
    return (y, y, y)

def recolour(rgb):
    """New (r, g, b) for an Eden teal or slate, or None to keep it."""
    import colorsys
    r, g, b = (x / 255 for x in rgb)
    h, l, s = colorsys.rgb_to_hls(r, g, b); h *= 360
    if max(rgb) - min(rgb) < 6: return None                        # already neutral
    if 150 <= h <= 195:                                            # teal / cyan
        return _TEAL if (0.25 <= l <= 0.8 and s >= 0.4) else _neutral(rgb)
    if 195 < h <= 230 and l < 0.25: return _neutral(rgb)           # dark slate
    return None

def _swap(m):
    t = m.group(0)
    if t.startswith('#'):
        h = t[1:]
        if len(h) in (3, 4): h = ''.join(c * 2 for c in h)
        if len(h) not in (6, 8): return t
        new = recolour(tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)))
        return t if new is None else '#' + ''.join(f'{x:02x}' for x in new) + h[6:]
    nums = re.match(r'(rgba?\(\s*)(\d+)((?:\s*,\s*|\s+))(\d+)((?:\s*,\s*|\s+))(\d+)(.*)', t, re.S)
    new = recolour(tuple(int(nums.group(i)) for i in (2, 4, 6)))
    if new is None: return t
    return f'{nums.group(1)}{new[0]}{nums.group(3)}{new[1]}{nums.group(5)}{new[2]}{nums.group(7)}'

def _decl(m):
    prop, sep, val = m.group(1), m.group(2), m.group(3)
    if prop.startswith('--'): return m.group(0)
    parts = re.split(r'(url\([^)]*\))', val)
    return prop + sep + ''.join(p if p.startswith('url(') else _COLOUR.sub(_swap, p) for p in parts)

def fixed_colours(css):
    """Rewrite the fixed colours in all declarations except custom properties and url()."""
    return re.sub(r'([\w-]+)(\s*:\s*)([^;{}]+)', _decl, css)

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

def themed(name, css, values):
    a, b = first_root(css)
    body = css[a:b]
    unknown = sorted(set(values) - declared(body))
    block = '\n  ' + MARK + '\n' + ''.join(f'  {k}: {v};\n' for k, v in values.items())
    return css[:a] + body.rstrip() + block + css[b:] + extra_rules(name), unknown

def preset_css(values):
    return ':root {\n' + ''.join(f'  {k}: {v};\n' for k, v in values.items()) + '}\n'

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--appimage', default=os.path.expanduser('~/AppImages/eden_launcher.appimage'))
    ap.add_argument('--asar', help='resources/app.asar of the launcher (instead of the AppImage)')
    ap.add_argument('--overlay', help='overlay folder of the launcher settings')
    ap.add_argument('--dry-run', action='store_true', help='only report, write nothing')
    o = ap.parse_args()
    if o.overlay: out = pathlib.Path(o.overlay)
    elif os.name == 'nt': out = pathlib.Path(os.environ['APPDATA']) / 'eden-launcher/overlay'
    else: out = pathlib.Path.home() / '.config/eden-launcher/overlay'
    if not out.is_dir(): sys.exit(f'overlay folder not found: {out}')

    with tempfile.TemporaryDirectory() as tmp:
        asar = pathlib.Path(o.asar) if o.asar else asar_from_appimage(o.appimage, tmp)
        names, get = read_asar(asar)
        files = {}
        for name, values in THEME.items():
            if name not in names:
                print(f'! {name}: not in this launcher version, skipped'); continue
            css, unknown = themed(name, get(name), values)
            if unknown: print(f'! {name}: no longer declares {", ".join(unknown)}')
            files[name] = css
        for name in sorted(LITERAL_FILES):
            if name not in names: print(f'! {name}: not in this launcher version, skipped'); continue
            src = files.get(name) or get(name)
            css = fixed_colours(src)
            if css != src or name in files: files[name] = css
        # Any other copy of a launcher file (css, vars.json, geometry, wasm, svg)
        # only hides the newer one the launcher ships: remove it.
        stale = [p.name for p in out.iterdir()
                 if p.is_file() and p.name not in files and p.name in names]

    if o.dry_run:
        print('would write:', ', '.join(sorted(files)))
        print('would remove (stale copies):', ', '.join(sorted(stale)) or '-')
        return
    backup = out.with_name(f'overlay-backup-{time.strftime("%Y-%m-%d-%H%M%S")}')
    shutil.copytree(out, backup)
    for name, css in files.items():
        (out / name).write_text(css, encoding='utf-8')
    for name in stale:
        (out / name).unlink()
    for mod, values in PRESETS.items():
        d = out / f'{mod}-presets'; d.mkdir(exist_ok=True)
        (d / 'custom.css').write_text(preset_css(values), encoding='utf-8')
    print(f'backup: {backup}')
    print(f'wrote {len(files)} modules and {len(PRESETS)} presets, removed stale: {", ".join(stale) or "-"}')
    print('Set the presets of FCT, Action, Perf and Fight to "custom" and Design to "Eden - Dark".')

if __name__ == '__main__':
    main()
