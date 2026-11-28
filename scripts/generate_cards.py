"""Generate the README cards (dark + light) as SVG:

  assets/{dark,light}_mode.svg  neofetch-style profile card (ASCII avatar + info)
  assets/ai_{dark,light}.svg    "AI engineering" text card + Vim quote

Edit `rows` / `AI_*` below, then run from the repo root:
    python3 scripts/generate_cards.py

GitHub cannot use custom fonts in Markdown or load external fonts inside images,
so JetBrains Mono Nerd Font is subset and embedded into each SVG. Needs
`pip install fonttools brotli` and the font installed in ~/Library/Fonts;
otherwise it falls back to the system monospace.
"""
import base64
import io
import textwrap
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = ROOT / 'assets'
ascii_lines = (OUT_DIR / 'avatar-ascii.txt').read_text().rstrip('\n').split('\n')

WIDTH = 56  # characters in the profile info column

# Profile info column. ('kv', key, value) is a dotted line; ('wrap', key, text)
# puts the key on its own line and wraps the text underneath.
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
    ('kv', 'Languages.Main', 'TypeScript'),
    ('kv', 'Languages.Config', 'Lua'),
    ('kv', 'Framework', 'Vue (TS)'),
    ('kv', 'Runtime', 'Node.js'),
    ('blank',),
    ('section', 'About'),
    ('kv', 'Age', '28'),
    ('kv', 'Level', 'Junior, frontend + full stack'),
    ('wrap', 'Education',
     "Self-taught developer. I learned programming on my own through online "
     "resources. I recently discovered that I'm obsessed with programming, and "
     "now I can't stop learning about the tech industry as a whole."),
    ('wrap', 'Learned.From',
     "Most of my learning comes from tons of courses on YouTube and Udemy, plus "
     "hundreds of solved problems on LeetCode and Codewars. I've also built my "
     "own projects, both with and without AI tools."),
    ('blank',),
    ('section', 'Contact'),
    ('kv', 'GitHub', 'github.com/danilalutsai'),
]

AI_TITLE = 'AI engineering, not vibe coding'
AI_INTRO = ('Vibe coding is prompting until something runs. AI engineering is treating the '
            'model as a powerful but fallible teammate and staying accountable for every '
            'line that ships:')
AI_POINTS = [
    ('Context over prompts', 'I give the agent the right files, conventions, and constraints '
                             'so it solves the actual problem, not a guessed one.'),
    ('Plan, then build', 'work gets broken into small, verifiable steps instead of one giant '
                         '"make it work" request.'),
    ('Review everything', 'I read the most important code myself, especially where a human '
                          'brain is 100% needed and decisions have to be made. When a decision '
                          'comes up, I solve it myself or together with the agent. AI writes '
                          'faster; I decide what is correct.'),
    ('Shape the tools', 'I customize my agent setup with instructions, skills, and hooks, '
                        'globally or per project, so it fits exactly how I work.'),
]
AI_RESULT = ('The result: I move faster and keep the code something I understand and '
             'can maintain.')
QUOTE = "Yes, I know how to exit Vim. I just don't want to."

THEMES = {
    'dark': dict(bg='#0d1117', border='#30363d', ascii='#8b949e', title='#c792ea',
                 key='#42b883', value='#e6edf3', dots='#3d444d', rule='#3d444d', muted='#8b949e'),
    'light': dict(bg='#ffffff', border='#d0d7de', ascii='#6e7781', title='#8250df',
                  key='#1a7f55', value='#1f2328', dots='#c8d1da', rule='#d0d7de', muted='#59636e'),
}

FONT_DIR = Path.home() / 'Library/Fonts'
FONT_FAMILY = 'JBMono'
FONT_FILES = {('normal', 400): 'JetBrainsMonoNLNerdFontMono-Regular.ttf',
              ('normal', 700): 'JetBrainsMonoNLNerdFontMono-Bold.ttf',
              ('italic', 400): 'JetBrainsMonoNLNerdFontMono-Italic.ttf'}
FONT_STACK = (f"{FONT_FAMILY}, ui-monospace, SFMono-Regular, Menlo, Consolas, "
              f"'Liberation Mono', monospace")


def font_face_css(text):
    """Return @font-face rules with the fonts subset to `text`, or '' if unavailable."""
    try:
        from fontTools import subset
        from fontTools.ttLib import TTFont
    except ImportError:
        print('fonttools not installed: using system monospace')
        return ''
    rules = []
    for (style, weight), name in FONT_FILES.items():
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
        rules.append(f"@font-face{{font-family:'{FONT_FAMILY}';font-style:{style};font-weight:{weight};"
                     f"src:url(data:font/woff2;base64,{data}) format('woff2')}}")
    return '\n'.join(rules)


def style_block(c, font_css):
    return ['<style>', font_css,
            f'.a{{fill:{c["ascii"]}}} .t{{fill:{c["title"]};font-weight:700}} '
            f'.k{{fill:{c["key"]};font-weight:700}} .v{{fill:{c["value"]}}} .d{{fill:{c["dots"]}}} '
            f'.r{{fill:{c["rule"]}}} .q{{fill:{c["muted"]};font-style:italic}}',
            'text{white-space:pre}', '</style>']


def svg_open(w, h, c, font_css):
    return [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
            f'viewBox="0 0 {w} {h}" font-family="{FONT_STACK}">',
            *style_block(c, font_css),
            f'<rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="12" '
            f'fill="{c["bg"]}" stroke="{c["border"]}"/>']


def text_block(lines, x, y, size, lh):
    """lines: list of [(css class, text), ...] spans per line."""
    out = [f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" xml:space="preserve">']
    for i, spans in enumerate(lines):
        body = ''.join(f'<tspan class="{cls}">{escape(t)}</tspan>' for cls, t in spans)
        out.append(f'<tspan x="{x:.1f}" dy="{0 if i == 0 else lh}">{body or " "}</tspan>')
    out.append('</text>')
    return out


def heading(label, width):
    return [('t', label), ('r', ' ' + '─' * (width - len(label) - 1))]


# ---------------------------------------------------------------- profile card

def info_lines(row):
    kind = row[0]
    if kind == 'blank':
        return [[]]
    if kind == 'title':
        return [heading(row[1], WIDTH)]
    if kind == 'section':
        return [heading('— ' + row[1], WIDTH)]
    if kind == 'wrap':
        body = textwrap.wrap(row[2], WIDTH - 2)
        return [[('k', row[1] + ':')]] + [[('v', '  ' + l)] for l in body]
    key, value = row[1] + ':', row[2]
    dots = WIDTH - len(key) - len(value) - 2
    assert dots >= 2, f'{key} {value} too long: use a "wrap" row'
    return [[('k', key), ('d', ' ' + '.' * dots + ' '), ('v', value)]]


info = [line for row in rows for line in info_lines(row)]
ASCII_FS, ASCII_LH = 10.5, 12.4
INFO_FS, INFO_LH = 14, 20
PAD = 30
ASCII_W = max(len(l) for l in ascii_lines) * ASCII_FS * 0.6
INFO_X = PAD + ASCII_W + 36
W = round(INFO_X + WIDTH * INFO_FS * 0.6 + PAD)
ascii_h, info_h = len(ascii_lines) * ASCII_LH, len(info) * INFO_LH
H = round(max(ascii_h, info_h) + 2 * PAD)
RAMP = '.:-=+*#%@'


def build_profile(theme, font_css):
    c = THEMES[theme]
    out = svg_open(W, H, c, font_css)
    lines = ascii_lines
    if theme == 'light':  # dark text on light bg: invert density so it is not a negative
        inv = {ch: RAMP[len(RAMP) - 1 - i] for i, ch in enumerate(RAMP)}
        lines = [''.join(inv.get(ch, ch) for ch in l) for l in lines]
    ay = (H - ascii_h) / 2 + ASCII_LH * 0.8
    out += text_block([[('a', l)] for l in lines], PAD, ay, ASCII_FS, ASCII_LH)
    iy = (H - info_h) / 2 + INFO_LH * 0.75
    out += text_block(info, INFO_X, iy, INFO_FS, INFO_LH)
    out.append('</svg>')
    return '\n'.join(out) + '\n'


# --------------------------------------------------------------------- AI card

AI_WIDTH = int((W - 2 * PAD) / (INFO_FS * 0.6))  # characters per line, same card width


def ai_lines():
    lines = [heading(AI_TITLE, AI_WIDTH), []]
    lines += [[('v', l)] for l in textwrap.wrap(AI_INTRO, AI_WIDTH)]
    lines.append([])
    for key, text in AI_POINTS:
        prefix = f'• {key}:'
        wrapped = textwrap.wrap(f'{prefix} {text}', AI_WIDTH, subsequent_indent='  ')
        lines.append([('k', prefix), ('v', wrapped[0][len(prefix):])])
        lines += [[('v', l)] for l in wrapped[1:]]
    lines.append([])
    lines += [[('v', l)] for l in textwrap.wrap(AI_RESULT, AI_WIDTH)]
    return lines


AI = ai_lines()
QUOTE_GAP = 2 * INFO_LH  # space between the text and the quote
AI_H = round(2 * PAD + len(AI) * INFO_LH + QUOTE_GAP + INFO_LH)


def build_ai(theme, font_css):
    c = THEMES[theme]
    out = svg_open(W, AI_H, c, font_css)
    y = PAD + INFO_LH * 0.75
    out += text_block(AI, PAD, y, INFO_FS, INFO_LH)
    qy = y + len(AI) * INFO_LH + QUOTE_GAP
    out.append(f'<text x="{W / 2}" y="{qy:.1f}" text-anchor="middle" font-size="{INFO_FS}" '
               f'class="q">{escape(QUOTE)}</text>')
    out.append('</svg>')
    return '\n'.join(out) + '\n'


all_text = ''.join(ascii_lines) + RAMP + ''.join(t for l in info + AI for _, t in l) + QUOTE
FONT_CSS = font_face_css(all_text)
for theme in THEMES:
    (OUT_DIR / f'{theme}_mode.svg').write_text(build_profile(theme, FONT_CSS))
    (OUT_DIR / f'ai_{theme}.svg').write_text(build_ai(theme, FONT_CSS))
print(f'wrote profile cards ({W}x{H}) and AI cards ({W}x{AI_H}) to {OUT_DIR}')
