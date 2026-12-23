# Draws every card of the profile README into src/: the hand-made cards (hero, buttons, terminal, workflow)
# and the live GitHub data cards (stats, followers/repos goals, heatmap, months).
# Run: GH_TOKEN=... python draw.py && python build.py
# A GitHub Action runs both every night so all numbers stay current.
import datetime as dt
import html
import json
import os
import re
import subprocess
import urllib.request
from collections import defaultdict

LOGIN = 'mdsagorhawlader888'
os.makedirs('src', exist_ok=True)

# Brand palette — matches sagor-portfolio.pages.dev (#455CE9 cobalt blue) on dark #0e0e11
BG = '#0e0e11'
SURFACE = '#14161f'
SURFACE_HOT = '#151a33'
BORDER = '#232635'
BORDER_SOFT = '#2a2e40'
DOT = '#1d2030'
TEXT = '#f1f2f6'
SUB = '#b4b8c8'
MUTED = '#80869b'
ACCENT = '#455CE9'
ACCENT_BRIGHT = '#6b82ff'
ACCENT_SUB = '#e4e9ff'

esc = lambda s: html.escape(str(s), quote=True)
fmt = lambda n: f'{n:,}'
mon = lambda d: d.strftime('%b')

HEAD = '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{a}">
<style>
/*FONTS*/
.s{{font-family:'SG',-apple-system,'Segoe UI',Helvetica,Arial,sans-serif}}
.m{{font-family:'JB',ui-monospace,SFMono-Regular,Menlo,monospace}}
.up{{animation:up .7s cubic-bezier(.2,.8,.2,1) both}}
@keyframes up{{from{{opacity:0;transform:translateY(12px)}}}}
{css}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}
</style>
'''

DOTS = (
    '<defs><pattern id="g" width="22" height="22" patternUnits="userSpaceOnUse">'
    f'<circle cx="2" cy="2" r="1.2" fill="{DOT}"/></pattern></defs>'
)


def card(w, h):
    return (
        f'<rect width="{w}" height="{h}" rx="22" fill="{BG}"/>'
        f'<rect width="{w}" height="{h}" rx="22" fill="url(#g)"/>'
        f'<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="21.5" fill="none" stroke="{BORDER}"/>'
    )


def write_svg(name, content):
    with open(f'src/{name}.svg', 'w', encoding='utf-8') as fh:
        fh.write(content)


# Original MS cobalt crest echoing the portfolio favicon
CREST = f'''<path d="M46 18 H154 V122 C154 152 130 170 100 182 C70 170 46 152 46 122 Z" fill="{SURFACE}" stroke="{TEXT}" stroke-width="8"/>
<clipPath id="crin"><path d="M56 28 H144 V119 C144 144 124 159 100 169 C76 159 56 144 56 119 Z"/></clipPath>
<g clip-path="url(#crin)">
  <rect x="56" y="28" width="88" height="16" fill="{ACCENT}"/>
  <rect x="56" y="44" width="88" height="2" fill="{ACCENT_BRIGHT}" opacity=".65"/>
  <text x="100" y="118" class="s" font-size="54" font-weight="800" letter-spacing="-2.5" fill="{TEXT}" text-anchor="middle">MS</text>
  <rect x="74" y="131" width="52" height="5" rx="2.5" fill="{ACCENT}"/>
</g>'''


# ---- 1. Hero card ----
chips = [('full-stack dev', True), ('ai automation', False), ('ai video', False)]
cx = 204
chip_els = []
for i, (label, hot) in enumerate(chips):
    cw = round(len(label) * 8.4 + 32)
    fill = SURFACE_HOT if hot else SURFACE
    stroke = ACCENT_BRIGHT if hot else BORDER_SOFT
    fg = TEXT if hot else SUB
    chip_els.append(
        f'<g class="up" style="animation-delay:{.45 + i * .08:.2f}s">'
        f'<rect x="{cx}" y="214" width="{cw}" height="36" rx="18" fill="{fill}" stroke="{stroke}"/>'
        f'<text x="{cx + cw / 2:.1f}" y="237" class="m" font-size="14" fill="{fg}" text-anchor="middle">{esc(label)}</text></g>'
    )
    cx += cw + 12

write_svg(
    'hero',
    HEAD.format(
        w=1200,
        h=300,
        a=esc("Hi, I'm Sagor. Full-stack developer & AI automation architect from Dhaka. I build products from idea to live."),
        css=(
            '.st{transform-box:fill-box;transform-origin:center;'
            'animation:st .6s cubic-bezier(.34,1.56,.64,1) .7s both}'
            '@keyframes st{from{opacity:0;transform:rotate(-12deg) scale(.6)}}'
        ),
    )
    + DOTS
    + card(1200, 300)
    + f'''
<g class="up" transform="translate(32,68) scale(.84)">{CREST}</g>
<text x="204" y="122" class="s up" font-size="68" font-weight="800" letter-spacing="-2.4" fill="{TEXT}" style="animation-delay:.1s">Hi, I&apos;m</text>
<rect x="422" y="64" width="214" height="76" rx="14" fill="{ACCENT}" class="up" style="animation-delay:.2s"/>
<text x="529" y="122" class="s up" font-size="68" font-weight="800" letter-spacing="-2.4" fill="#ffffff" text-anchor="middle" style="animation-delay:.2s">Sagor</text>
<text x="206" y="178" class="s up" font-size="22" fill="{SUB}" style="animation-delay:.3s">Full-stack developer &amp; AI automation architect from Dhaka. Idea to live.</text>
{''.join(chip_els)}
<g class="st"><g transform="rotate(-3.5 1032 66)"><rect x="910" y="44" width="244" height="44" rx="10" fill="{ACCENT}"/><text x="1032" y="71" class="m" font-size="14" font-weight="700" fill="#ffffff" text-anchor="middle">sagor-portfolio.pages.dev</text></g></g>
</svg>''',
)


# ---- 2. Link buttons ----
buttons = [
    ('btn-site', 'sagor-portfolio.pages.dev', '', True),
    ('btn-x', 'X', '@mdsagorhaw', False),
    ('btn-ig', 'Instagram', '@mdsagorhawlader888', False),
    ('btn-email', 'Email', 'say hi', False),
]
for name, label, sub, hot in buttons:
    bw = int(len(label) * 10.2 + (len(sub) * 8.4 + 18 if sub else 0) + 46)
    fg, bg, bd = ('#ffffff', ACCENT, ACCENT_BRIGHT) if hot else (TEXT, SURFACE, BORDER_SOFT)
    sub_svg = (
        f'<tspan font-weight="400" fill="{MUTED}" font-size="14" dx="14">{esc(sub)}</tspan>'
        if sub else ''
    )
    write_svg(
        name,
        HEAD.format(w=bw, h=46, a=esc(f'{label} {sub}'.strip()), css='')
        + f'<rect x="1" y="1" width="{bw - 2}" height="44" rx="12" fill="{bg}" stroke="{bd}"/>'
        + f'<text x="23" y="29" class="m" font-size="17" font-weight="700" fill="{fg}">{esc(label)}{sub_svg}</text></svg>',
    )


# ---- 3. Terminal card ----
lines = [
    ('$', 'whoami', 'p'),
    ('', 'sagor  ·  full-stack dev  ·  ai automation', 'b'),
    ('', 'I build web apps, AI workflows, and end-to-end digital products.', 'o'),
    ('$', 'cat now.txt', 'p'),
    ('→', 'building full-stack web apps & automation systems from Dhaka', 'n'),
    ('→', 'working on SkyLink PC Controller & AI video pipelines', 'n'),
    ('→', 'exploring AI agents, APIs & fast edge deployments', 'n'),
    ('→', 'shipping clean, fast products — open for collaborations', 'n'),
]
ty = 112
t_els = []
for i, (prompt, text, kind) in enumerate(lines):
    if kind == 'p' and i:
        ty += 12
    delay = 0.4 + i * 0.35
    pc = ACCENT_BRIGHT if prompt == '$' else MUTED
    tc = {'p': TEXT, 'b': TEXT, 'o': SUB, 'n': '#d7dae6'}[kind]
    fw = '700' if kind in ('p', 'b') else '400'
    t_els.append(
        f'<g class="ty" style="animation-delay:{delay:.2f}s">'
        + (f'<text x="64" y="{ty}" class="m" font-size="18" font-weight="700" fill="{pc}">{esc(prompt)}</text>' if prompt else '')
        + f'<text x="{90 if prompt else 64}" y="{ty}" class="m" font-size="18" font-weight="{fw}" fill="{tc}">{esc(text)}</text></g>'
    )
    ty += 34
term_h = ty + 52
t_els.append(
    f'<g class="ty" style="animation-delay:{0.4 + len(lines) * 0.35:.2f}s">'
    f'<text x="64" y="{ty + 12}" class="m" font-size="18" font-weight="700" fill="{ACCENT_BRIGHT}">$</text>'
    f'<rect x="90" y="{ty - 3}" width="11" height="20" fill="{ACCENT_BRIGHT}" class="bl"/></g>'
)
write_svg(
    'terminal',
    HEAD.format(
        w=1200,
        h=term_h + 20,
        a=esc('whoami: Sagor, full-stack dev and AI automation architect from Dhaka.'),
        css=(
            '.ty{animation:ty .5s steps(18) both}@keyframes ty{from{clip-path:inset(0 100% 0 0)}}'
            '.bl{animation:bl 1.1s steps(1) infinite}@keyframes bl{50%{opacity:0}}'
        ),
    )
    + DOTS
    + card(1200, term_h + 20)
    + f'''
<rect x="24" y="24" width="1152" height="{term_h - 28}" rx="14" fill="#11131b" stroke="{BORDER}"/>
<circle cx="50" cy="52" r="6" fill="#ff5f57"/><circle cx="70" cy="52" r="6" fill="#3a3d4d"/><circle cx="90" cy="52" r="6" fill="{ACCENT_BRIGHT}"/>
<text x="600" y="57" class="m" font-size="14" fill="{MUTED}" text-anchor="middle">sagor@github: ~</text>
<line x1="24" y1="76" x2="1176" y2="76" stroke="{BORDER}"/>
{''.join(t_els)}
</svg>''',
)


# ---- 4. How I build card (animated 6-step process) ----
steps = [
    ('01', 'Scope', 'define goals'),
    ('02', 'Design', 'UI & flows'),
    ('03', 'Build', 'web & APIs'),
    ('04', 'Automate', 'AI workflows'),
    ('05', 'Test', 'speed & bugs'),
    ('06', 'Ship', 'deploy live'),
]
step_els = []
for i, (num, title, desc) in enumerate(steps):
    sx = 48 + i * 186
    step_els.append(
        f'<g class="up" style="animation-delay:{0.6 + i * 0.08:.2f}s">'
        f'<rect x="{sx}" y="292" width="170" height="78" rx="12" fill="{SURFACE}" stroke="{BORDER}"/>'
        f'<rect x="{sx}" y="292" width="170" height="78" rx="12" fill="none" stroke="{ACCENT_BRIGHT}" stroke-width="2" class="hl" style="animation-delay:{1.4 + i:.1f}s"/>'
        f'<text x="{sx + 16}" y="323" class="m" font-size="12" fill="{MUTED}">{num}</text>'
        f'<text x="{sx + 44}" y="323" class="m" font-size="16" font-weight="700" fill="{TEXT}">{esc(title)}</text>'
        f'<text x="{sx + 16}" y="352" class="m" font-size="12" fill="{SUB}">{esc(desc)}</text></g>'
    )

write_svg(
    'work',
    HEAD.format(
        w=1200,
        h=440,
        a=esc('How I build: Full Stack & AI Automation. Scope, Design, Build, Automate, Test, Ship.'),
        css=(
            '.hl{opacity:0;animation:hl 6s linear infinite both}'
            '@keyframes hl{0%{opacity:0}3%,15%{opacity:1}19%,100%{opacity:0}}'
        ),
    )
    + DOTS
    + card(1200, 440)
    + f'''
<text x="48" y="68" class="m up" font-size="15" font-weight="600" fill="{ACCENT_BRIGHT}" letter-spacing=".5">HOW I BUILD · DHAKA, BANGLADESH</text>
<text x="46" y="132" class="s up" font-size="50" font-weight="800" letter-spacing="-1.5" fill="{TEXT}" style="animation-delay:.1s">Full Stack &amp; AI Automation</text>
<g class="s up" font-size="20" fill="{SUB}" style="animation-delay:.2s">
  <text x="48" y="182">From rough idea to live product — I combine full-stack web engineering,</text>
  <text x="48" y="212">AI workflow automation, and creative video production into one clean pipeline.</text>
</g>
<text x="48" y="268" class="m up" font-size="14" fill="{MUTED}" style="animation-delay:.5s">every project, from first prompt to production</text>
{''.join(step_els)}
<text x="1152" y="410" class="m up" font-size="15" font-weight="600" fill="{ACCENT_BRIGHT}" text-anchor="end" style="animation-delay:1s">sagor-portfolio.pages.dev →</text>
</svg>''',
)


# ---- 5. Live GitHub data ----
def fetch_github_data():
    token = os.environ.get('GH_TOKEN', '').strip()
    if not token:
        try:
            token = subprocess.run(
                ['gh', 'auth', 'token'], capture_output=True, text=True, check=False
            ).stdout.strip()
        except FileNotFoundError:
            token = ''

    if token:
        query = '''
        query($login: String!) {
          user(login: $login) {
            followers { totalCount }
            repositories(privacy: PUBLIC, isFork: false, first: 100) {
              totalCount
              nodes { stargazerCount }
            }
            contributionsCollection {
              contributionCalendar {
                totalContributions
                weeks {
                  contributionDays {
                    date
                    contributionCount
                  }
                }
              }
            }
          }
        }
        '''
        req = urllib.request.Request(
            'https://api.github.com/graphql',
            json.dumps({'query': query, 'variables': {'login': LOGIN}}).encode('utf-8'),
            {
                'Authorization': f'bearer {token}',
                'User-Agent': 'profile-readme',
                'Content-Type': 'application/json',
            },
        )
        payload = json.load(urllib.request.urlopen(req))
        if payload.get('errors'):
            raise RuntimeError(f"GraphQL errors: {payload['errors']}")
        user = payload['data']['user']
        cal = user['contributionsCollection']['contributionCalendar']
        weeks = [
            [(dt.date.fromisoformat(d['date']), int(d['contributionCount'])) for d in w['contributionDays']]
            for w in cal['weeks']
        ]
        stars = sum(int(n['stargazerCount']) for n in user['repositories']['nodes'])
        return (
            int(cal['totalContributions']),
            weeks,
            int(user['followers']['totalCount']),
            int(user['repositories']['totalCount']),
            stars,
        )

    # Unauthenticated fallback for local previews
    headers = {'User-Agent': 'profile-readme'}
    user = json.load(urllib.request.urlopen(urllib.request.Request(f'https://api.github.com/users/{LOGIN}', headers=headers)))
    repos = json.load(urllib.request.urlopen(urllib.request.Request(f'https://api.github.com/users/{LOGIN}/repos?per_page=100', headers=headers)))
    non_forks = [r for r in repos if not r.get('fork')]
    stars = sum(int(r.get('stargazers_count', 0)) for r in non_forks)

    contrib_html = urllib.request.urlopen(
        urllib.request.Request(f'https://github.com/users/{LOGIN}/contributions', headers=headers)
    ).read().decode('utf-8', errors='replace')
    id_to_date = {
        m.group(2): m.group(1)
        for m in re.finditer(r'<td[^>]*data-date="(\d{4}-\d{2}-\d{2})"[^>]*id="([^"]+)"[^>]*>', contrib_html)
    }
    counts = {}
    for m in re.finditer(r'<tool-tip[^>]*for="([^"]+)"[^>]*>([^<]+)</tool-tip>', contrib_html):
        d_str = id_to_date.get(m.group(1))
        if not d_str:
            continue
        num = re.match(r'^(\d+)\s+contribution', m.group(2).strip())
        counts[dt.date.fromisoformat(d_str)] = int(num.group(1)) if num else 0

    days_sorted = sorted(counts.items())
    weeks_map = defaultdict(list)
    for d, n in days_sorted:
        # Sunday-start week index matching GitHub contribution graph
        sun = d - dt.timedelta(days=(d.weekday() + 1) % 7)
        weeks_map[sun].append((d, n))
    weeks = [sorted(weeks_map[k]) for k in sorted(weeks_map)]
    total = sum(n for _, n in days_sorted)
    return total, weeks, int(user.get('followers', 0)), len(non_forks), stars


total_year, weeks, gh_followers, public_repos, total_stars = fetch_github_data()
days = [d for w in weeks for d in w]
today = days[-1][0]

months = defaultdict(int)
for d, n in days:
    months[(d.year, d.month)] += n

cur_month = (today.year, today.month)
best_month = max(months, key=lambda k: (months[k], k))
best_month_n = months[best_month]
best_month_label = dt.date(best_month[0], best_month[1], 1).strftime('%B %Y')
if best_month == cur_month:
    best_month_label += ' (so far)'

yr = [(d, n) for d, n in days if d > today - dt.timedelta(days=365)]
bd_day, bd_n = max(yr, key=lambda x: (x[1], x[0]))
stamp = f'redrawn every night · {today.day} {today.strftime("%b %Y")}'


# ---- 6. Stats card (3 tiles) ----
tiles = [
    (fmt(total_year), ['contributions in', 'the last year'], True),
    (fmt(best_month_n), ['my most productive month,', best_month_label], False),
    (fmt(bd_n), ['my record for a single day,', f'{bd_day.day} {bd_day.strftime("%b %Y")}'], False),
]
t_svg = []
for i, (big, small, hot) in enumerate(tiles):
    tx = 48 + i * 376
    if hot:
        fg, sub_fg, bg, bd = '#ffffff', ACCENT_SUB, ACCENT, ACCENT_BRIGHT
    else:
        fg, sub_fg, bg, bd = TEXT, SUB, SURFACE, BORDER
    t_svg.append(
        f'<g class="up" style="animation-delay:{.15 + i * .1:.2f}s">'
        f'<rect x="{tx}" y="108" width="352" height="168" rx="16" fill="{bg}" stroke="{bd}"/>'
        f'<text x="{tx + 24}" y="182" class="s" font-size="66" font-weight="800" letter-spacing="-2.4" fill="{fg}">{esc(big)}</text>'
        f'<text x="{tx + 24}" y="220" class="m" font-size="14" fill="{sub_fg}">{esc(small[0])}</text>'
        f'<text x="{tx + 24}" y="242" class="m" font-size="14" fill="{sub_fg}">{esc(small[1])}</text></g>'
    )

write_svg(
    'stats',
    HEAD.format(
        w=1200,
        h=316,
        a=esc(f'On GitHub: {tiles[0][0]} contributions in the last year, {tiles[1][0]} in most productive month, {tiles[2][0]} single-day record.'),
        css='',
    )
    + DOTS
    + card(1200, 316)
    + f'''
<text x="48" y="72" class="s up" font-size="34" font-weight="800" letter-spacing="-1" fill="{TEXT}">On GitHub</text>
<text x="1152" y="70" class="m up" font-size="14" fill="{MUTED}" text-anchor="end">{esc(stamp)}</text>
{''.join(t_svg)}
</svg>''',
)


# ---- 7. Heatmap card (last 26 weeks / 6 months) ----
last = weeks[-26:]
vals = sorted(n for w_ in last for _, n in w_ if n)
if len(vals) >= 4:
    cut = [vals[int(len(vals) * f)] for f in (0.25, 0.5, 0.75)]
elif vals:
    mx = vals[-1]
    cut = [max(1, int(mx * f)) for f in (0.25, 0.5, 0.75)]
else:
    cut = [1, 2, 3]


def shade(n):
    if not n:
        return '#161822', '#3a3f54'
    lv = sum(n > c for c in cut)
    return [
        ('#1b2554', '#b7c6ff'),
        ('#263a8f', '#edf1ff'),
        ('#3450cb', '#ffffff'),
        ('#4d66ff', '#ffffff'),
    ][lv]


cells, labels, seen = [], [], set()
last_label_x = -999.0
for ci, w_ in enumerate(last):
    hx = 48 + ci * 42.4
    if ci == 0 and w_:
        lm = w_[-1][0]
        seen.add((lm.year, lm.month))
        last_label_x = hx
        labels.append(f'<text x="{hx:.1f}" y="112" class="m" font-size="14" fill="{SUB}">{mon(lm)}</text>')
    for d, n in w_:
        ym = (d.year, d.month)
        if ym not in seen and d.day <= 7 and hx - last_label_x >= 80:
            seen.add(ym)
            last_label_x = hx
            labels.append(f'<text x="{hx:.1f}" y="112" class="m" font-size="14" fill="{SUB}">{mon(d)}</text>')
        hy = 128 + ((d.weekday() + 1) % 7) * 42.4
        c_bg, c_fg = shade(n)
        num_svg = (
            f'<text x="{hx + 19:.1f}" y="{hy + 24:.1f}" class="m" '
            f'font-size="{12 if n < 100 else 11}" font-weight="600" fill="{c_fg}" text-anchor="middle">{n}</text>'
            if n else ''
        )
        cells.append(
            f'<g class="pop" style="animation-delay:{ci * .025:.3f}s">'
            f'<rect x="{hx:.1f}" y="{hy:.1f}" width="38" height="38" rx="7" fill="{c_bg}"/>'
            f'{num_svg}</g>'
        )

six = sum(n for w_ in last for _, n in w_)
legend = ''.join(
    f'<rect x="{1000 + k * 22}" y="453" width="16" height="16" rx="4" fill="{c}"/>'
    for k, c in enumerate(['#161822', '#1b2554', '#263a8f', '#3450cb', '#4d66ff'])
)
write_svg(
    'heatmap',
    HEAD.format(
        w=1200,
        h=490,
        a=esc(f'{fmt(six)} contributions in the last 6 months, shown per day.'),
        css='.pop{transform-box:fill-box;transform-origin:center;animation:pop .45s cubic-bezier(.34,1.56,.64,1) both}@keyframes pop{from{opacity:0;transform:scale(.4)}}',
    )
    + DOTS
    + card(1200, 490)
    + f'''
<text x="48" y="72" class="s up" font-size="34" font-weight="800" letter-spacing="-1" fill="{ACCENT_BRIGHT}">{fmt(six)}<tspan fill="{TEXT}" font-size="22" font-weight="600" letter-spacing="0" dx="10">contributions in the last 6 months</tspan></text>
{''.join(labels)}{''.join(cells)}
<text x="48" y="466" class="m" font-size="14" fill="{MUTED}">contributions per day</text>
<text x="990" y="466" class="m" font-size="14" fill="{MUTED}" text-anchor="end">less</text>{legend}<text x="1112" y="466" class="m" font-size="14" fill="{MUTED}">more</text>
</svg>''',
)


# ---- 8. Monthly bar chart (last 12 months) ----
keys = sorted(months)[-12:]
top = max(months[k] for k in keys) or 1
bars = []
for i, k in enumerate(keys):
    n = months[k]
    bh = max(4, 190 * n / top) if n else 4
    bx = 48 + i * 92.5
    by = 300 - bh
    hot = k == best_month
    fill = ACCENT if hot else ('#2b3044' if n else '#1b1e2b')
    stroke = f' stroke="{ACCENT_BRIGHT}" stroke-width="1"' if hot else ''
    bars.append(
        f'<rect x="{bx + 12:.1f}" y="{by:.1f}" width="66" height="{bh:.1f}" rx="6" fill="{fill}"{stroke} class="bar" style="animation-delay:{.1 + i * .06:.2f}s"/>'
        f'<text x="{bx + 45:.1f}" y="{by - 10:.1f}" class="m up" font-size="14" font-weight="600" fill="{ACCENT_BRIGHT if hot else (TEXT if n else MUTED)}" text-anchor="middle" style="animation-delay:{.5 + i * .06:.2f}s">{fmt(n)}</text>'
        f'<text x="{bx + 45:.1f}" y="326" class="m" font-size="14" fill="{SUB}" text-anchor="middle">{dt.date(k[0], k[1], 1).strftime("%b")}</text>'
        + (f'<text x="{bx + 45:.1f}" y="346" class="m" font-size="12" fill="{MUTED}" text-anchor="middle">so far</text>' if k == cur_month else '')
    )

nonzero_months = [months[k] for k in keys if months[k]]
if len(nonzero_months) >= 3 and nonzero_months[0] < best_month_n:
    months_title = f'From {fmt(nonzero_months[0])} to <tspan fill="{ACCENT_BRIGHT}">{fmt(best_month_n)}</tspan> a month'
else:
    months_title = f'Up to <tspan fill="{ACCENT_BRIGHT}">{fmt(best_month_n)}</tspan> contributions a month'

write_svg(
    'months',
    HEAD.format(
        w=1200,
        h=370,
        a=esc(f'Contributions per month over the last 12 months, peaking at {fmt(best_month_n)}.'),
        css='.bar{transform-box:fill-box;transform-origin:bottom;animation:gr .9s cubic-bezier(.2,.8,.2,1) both}@keyframes gr{from{transform:scaleY(0)}}',
    )
    + DOTS
    + card(1200, 370)
    + f'''
<text x="48" y="72" class="s up" font-size="34" font-weight="800" letter-spacing="-1" fill="{TEXT}">{months_title}</text>
<line x1="48" y1="300.5" x2="1152" y2="300.5" stroke="{BORDER}"/>
{''.join(bars)}
</svg>''',
)


# ---- 9. Side-by-side GitHub goal cards ----
goal_cards = [
    ('follow-gh', 'GITHUB FOLLOWERS', gh_followers, 'followers', 50, 'follow →'),
    ('follow-repos', 'PUBLIC REPOS', public_repos, 'shipped', 15, 'explore →'),
]
for key, heading, n, unit, goal, cta in goal_cards:
    pct = (n / goal) if goal else 0
    bw = 0 if n == 0 else max(10, 484 * min(pct, 1))
    extra = f' · {total_stars} star{"s" if total_stars != 1 else ""}' if key == 'follow-repos' else ''
    bar_fill = (
        f'<rect x="48" y="152" width="{bw:.1f}" height="10" rx="5" fill="{ACCENT}" class="bar"/>'
        if bw > 0 else ''
    )
    write_svg(
        key,
        HEAD.format(
            w=580,
            h=230,
            a=esc(f'{n} {unit} on {heading}, goal {goal:,} by the end of 2027.'),
            css='.bar{transform-box:fill-box;transform-origin:left;animation:gr 1.2s cubic-bezier(.2,.8,.2,1) .4s both}@keyframes gr{from{transform:scaleX(0)}}',
        )
        + DOTS
        + card(580, 230)
        + f'''
<text x="48" y="60" class="m up" font-size="14" font-weight="600" fill="{SUB}" letter-spacing=".5">{esc(heading)}</text>
<text x="46" y="128" class="s up" font-size="64" font-weight="800" letter-spacing="-2.4" fill="{TEXT}" style="animation-delay:.1s">{fmt(n)}<tspan class="m" font-size="18" font-weight="400" letter-spacing="0" fill="{SUB}" dx="14">{esc(unit)}</tspan></text>
<rect x="48" y="152" width="484" height="10" rx="5" fill="#1b1e2b"/>{bar_fill}
<text x="48" y="194" class="m" font-size="14" fill="{MUTED}">{pct:.0%} of {goal:,} by the end of 2027{esc(extra)}</text>
<g class="up" style="animation-delay:.5s"><rect x="412" y="40" width="120" height="36" rx="10" fill="{ACCENT}"/><text x="472" y="63" class="m" font-size="14" font-weight="700" fill="#ffffff" text-anchor="middle">{esc(cta)}</text></g>
</svg>''',
    )

print(
    f'drawn {today} | last year: {total_year} | best month: {best_month_n} ({best_month_label}) '
    f'| followers: {gh_followers} | repos: {public_repos} | stars: {total_stars}'
)
