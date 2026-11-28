"""Generate neofetch-style profile cards (dark + light) for the GitHub README.

Edit the `rows` list below, then run from the repo root:
    python3 scripts/generate_cards.py

JetBrains Mono Nerd Font is subset and embedded into the SVG (GitHub cannot load
external fonts inside images). Needs `pip install fonttools brotli` and the font
installed in ~/Library/Fonts; otherwise it falls back to the system monospace.
"""
import base64
import io
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent.parent
ascii_path, out_dir = ROOT / 'assets/avatar-ascii.txt', ROOT / 'assets'
ascii_lines = open(ascii_path).read().rstrip('\n').split('\n')

WIDTH = 56  # characters in the info column

# (kind, ...) rows for the info column
rows = [
    ('title', 'danila@lutsai'),
    ('blank',),
    ('kv', 'OS', 'macOS'),
    ('kv', 'Host', 'Tallinn, Estonia'),
    ('kv', 'Kernel', 'Frontend-focused Software Engineer'),
    ('kv', 'Uptime', 'shipping code since June 2026'),
    ('kv', 'Editor', 'Neovim (btw)'),
    ('kv', 'Terminal', 'Ghostty'),
    ('kv', 'Copilot', 'Claude Code'),
    ('blank',),
    ('kv', 'Languages.Main', 'TypeScript, JavaScript'),
    ('kv', 'Languages.Config', 'Lua, Bash'),
    ('kv', 'Framework', 'Vue'),
    ('kv', 'Runtime', 'Node.js'),
    ('blank',),
    ('section', 'About'),
    ('kv', 'Age', '28'),
    ('kv', 'Level', 'Junior, frontend + full stack'),
    ('kv', 'Education', 'self-taught, no CS diploma'),
    ('kv', 'Learned.From', 'courses, docs, practice'),
    ('blank',),
    ('section', 'Contact'),
    ('kv', 'GitHub', 'github.com/danilalutsai'),
]

THEMES = {
    'dark': dict(bg='#0d1117', border='#30363d', ascii='#8b949e', title='#c792ea',
                 key='#42b883', value='#e6edf3', dots='#3d444d', rule='#3d444d'),
    'light': dict(bg='#ffffff', border='#d0d7de', ascii='#6e7781', title='#8250df',
                  key='#1a7f55', value='#1f2328', dots='#c8d1da', rule='#d0d7de'),
}

FONT_DIR = Path.home() / 'Library/Fonts'
FONT_FAMILY = 'JBMono'
FONT_FILES = {400: 'JetBrainsMonoNLNerdFontMono-Regular.ttf',
              700: 'JetBrainsMonoNLNerdFontMono-Bold.ttf'}


def font_face_css(text):
    """Return @font-face rules with the fonts subset to `text`, or '' if unavailable."""
    try:
        from fontTools import subset
        from fontTools.ttLib import TTFont
    except ImportError:
        print('fonttools not installed: using system monospace')
        return ''
    rules = []
    for weight, name in FONT_FILES.items():
        path = FONT_DIR / name
        if not path.exists():
            print(f'{path} missing: using system monospace')
            return ''
        font = TTFont(path)
        opts = subset.Options()
        opts.flavor = 'woff2'
        opts.layout_features = []
        sub = subset.Subsetter(opts)
        sub.populate(text=text)
        sub.subset(font)
        buf = io.BytesIO()
        font.flavor = 'woff2'
        font.save(buf)
        data = base64.b64encode(buf.getvalue()).decode()
        rules.append(f"@font-face{{font-family:'{FONT_FAMILY}';font-weight:{weight};"
                     f"src:url(data:font/woff2;base64,{data}) format('woff2')}}")
    return '\n'.join(rules)


ASCII_FS, ASCII_LH = 10.5, 12.4
INFO_FS, INFO_LH = 14, 20
PAD = 30
ASCII_W = max(len(l) for l in ascii_lines) * ASCII_FS * 0.6
INFO_X = PAD + ASCII_W + 36
INFO_W = WIDTH * INFO_FS * 0.6
W = round(INFO_X + INFO_W + PAD)
ascii_h = len(ascii_lines) * ASCII_LH
info_h = len(rows) * INFO_LH
H = round(max(ascii_h, info_h) + 2 * PAD)


def info_line(row):
    """Return list of (css class, text) spans that together are WIDTH chars."""
    kind = row[0]
    if kind == 'blank':
        return []
    if kind in ('title', 'section'):
        label = row[1] if kind == 'title' else '— ' + row[1]
        rule = ' ' + '─' * (WIDTH - len(label) - 1)
        return [('t', label), ('r', rule)]
    key, value = row[1] + ':', row[2]
    dots = WIDTH - len(key) - len(value) - 2
    assert dots >= 2, f'{key} {value} too long'
    return [('k', key), ('d', ' ' + '.' * dots + ' '), ('v', value)]


ramp = '.:-=+*#%@'
all_text = ''.join(ascii_lines) + ramp + ''.join(t for r in rows for _, t in info_line(r))
FONT_CSS = font_face_css(all_text)


def build(theme):
    c = THEMES[theme]
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
           f'font-family="{FONT_FAMILY}, ui-monospace, SFMono-Regular, Menlo, Consolas, \'Liberation Mono\', monospace">',
           '<style>',
           FONT_CSS,
           '.t,.k{font-weight:700}',
           f'.a{{fill:{c["ascii"]}}} .t{{fill:{c["title"]}}} .k{{fill:{c["key"]}}} '
           f'.v{{fill:{c["value"]}}} .d{{fill:{c["dots"]}}} .r{{fill:{c["rule"]}}}',
           'text{white-space:pre}',
           '</style>',
           f'<rect x="0.5" y="0.5" width="{W-1}" height="{H-1}" rx="12" fill="{c["bg"]}" stroke="{c["border"]}"/>']
    ay = (H - ascii_h) / 2 + ASCII_LH * 0.8
    out.append(f'<text class="a" x="{PAD}" y="{ay:.1f}" font-size="{ASCII_FS}" xml:space="preserve">')
    lines = ascii_lines
    if theme == 'light':  # dark text on light bg: invert density so it is not a negative
        inv = {ch: ramp[len(ramp) - 1 - i] for i, ch in enumerate(ramp)}
        lines = [''.join(inv.get(ch, ch) for ch in l) for l in lines]
    for i, line in enumerate(lines):
        out.append(f'<tspan x="{PAD}" dy="{0 if i == 0 else ASCII_LH}">{escape(line) or " "}</tspan>')
    out.append('</text>')
    iy = (H - info_h) / 2 + INFO_LH * 0.75
    out.append(f'<text x="{INFO_X:.1f}" y="{iy:.1f}" font-size="{INFO_FS}" xml:space="preserve">')
    for i, row in enumerate(rows):
        spans = ''.join(f'<tspan class="{cls}">{escape(t)}</tspan>' for cls, t in info_line(row))
        out.append(f'<tspan x="{INFO_X:.1f}" dy="{0 if i == 0 else INFO_LH}">{spans or " "}</tspan>')
    out.append('</text></svg>')
    return '\n'.join(out) + '\n'


for theme in THEMES:
    with open(f'{out_dir}/{theme}_mode.svg', 'w') as f:
        f.write(build(theme))
print(f'wrote {out_dir}/dark_mode.svg and light_mode.svg ({W}x{H})')
