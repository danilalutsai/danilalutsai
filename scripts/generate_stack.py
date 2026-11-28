"""Generate assets/stack.svg: tech icon grid in the skillicons.dev dark style.

Icons skillicons.dev has are downloaded from it; the rest are drawn from
simple-icons logos on the same dark tile. Run from the repo root:
    python3 scripts/generate_stack.py
"""
import re
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / 'assets/stack.svg'
PER_LINE = 9
TILE, GAP = 256, 44
TILE_BG = '#242938'

# skillicons id, or ('custom', simple-icons slug, color, label or None, alt)
ICONS = [
    'js', 'ts', 'vue',
    ('custom', 'vuedotjs', '#4FC08D', 'Router', 'Vue Router'),
    'html', 'css', 'tailwind', 'nodejs', 'bun',
    ('custom', 'zod', '#3E67B1', None, 'Zod'),
    ('custom', 'gsap', '#0AE448', None, 'GSAP'),
    'git', 'github', 'linux', 'bash', 'neovim', 'lua',
    ('custom', 'claude', '#D97757', None, 'Claude Code'),
]


def fetch(url):
    req = urllib.request.Request(url, headers={'User-Agent': 'generate-stack'})
    with urllib.request.urlopen(req) as r:
        return r.read().decode()


def skillicon(name):
    svg = fetch(f'https://skillicons.dev/icons?i={name}&theme=dark')
    m = re.search(r'<g transform="translate\(0, 0\)">(.*)</g>\s*</svg>\s*$', svg, re.S)
    assert m, f'skillicons has no icon "{name}"'
    return m.group(1).strip()


def custom(slug, color, label):
    svg = fetch(f'https://cdn.jsdelivr.net/npm/simple-icons@latest/icons/{slug}.svg')
    path = re.search(r'<path d="([^"]+)"', svg).group(1)
    size = 120 if label else 150
    x = (TILE - size) / 2
    y = 46 if label else (TILE - size) / 2
    s = size / 24
    parts = [f'<rect width="{TILE}" height="{TILE}" rx="60" fill="{TILE_BG}"/>',
             f'<path transform="translate({x} {y}) scale({s})" fill="{color}" d="{path}"/>']
    if label:
        parts.append(f'<text x="128" y="216" text-anchor="middle" fill="{color}" font-size="44" '
                     f'font-weight="700" font-family="Segoe UI, Helvetica, Arial, sans-serif">{label}</text>')
    return '\n'.join(parts)


rows = [ICONS[i:i + PER_LINE] for i in range(0, len(ICONS), PER_LINE)]
pitch = TILE + GAP
W = PER_LINE * pitch - GAP
H = len(rows) * pitch - GAP
out = [f'<svg width="{W / 256 * 48:.0f}" height="{H / 256 * 48:.0f}" viewBox="0 0 {W} {H}" fill="none" '
       f'xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink">']
alts = []
for r, row in enumerate(rows):
    offset = (W - (len(row) * pitch - GAP)) / 2  # center short last row
    for c, icon in enumerate(row):
        if isinstance(icon, tuple):
            _, slug, color, label, alt = icon
            body = custom(slug, color, label)
        else:
            body, alt = skillicon(icon), icon
        alts.append(alt)
        out.append(f'<g transform="translate({offset + c * pitch:g}, {r * pitch})">\n{body}\n</g>')
out.append('</svg>')
OUT.write_text('\n'.join(out) + '\n')
print(f'wrote {OUT} ({len(ICONS)} icons)')
