"""Draws card/profile.svg from public GitHub data. Uses only the Python standard library."""
import datetime as dt, html, json, pathlib, re, urllib.request

USER = "timovibes"
ROLE = "Full Stack Dev"
LANGUAGES = "TypeScript, JavaScript, Python, Kotlin"
PROJECTS = [
    ("nothing", "Stripe-inspired payments demo"),
    ("final-wildlife-monitoring", "wildlife sightings app"),
    ("leavemanagement", "multi-role leave system"),
]
HERE = pathlib.Path(__file__).parent
COLS, CW, LH = 56, 7.8, 22.5          # right column: characters, char width, line height


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "profile-card"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode()


def activity():
    page = get(f"https://github.com/users/{USER}/contributions")
    ids = dict(re.findall(r'data-date="([\d-]+)" id="([^"]+)"', page))
    tips = {i: int(n.replace(",", "")) if n != "No" else 0 for i, n in
            re.findall(r'<tool-tip[^>]* for="([^"]+)"[^>]*>(No|[\d,]+) contribution', page)}
    days = [tips[i] for _, i in sorted(ids.items())]   # KeyError here = GitHub changed its page
    if len(days) < 360:
        raise SystemExit("could not read the contribution graph")
    best = run = 0
    for n in days:
        run = run + 1 if n else 0
        best = max(best, run)
    past = days if days[-1] else days[:-1]             # today may not have commits yet
    streak = next((k for k, n in enumerate(reversed(past)) if not n), len(past))
    return sum(days), sum(1 for n in days if n), streak, best


def uptime(created):
    a, b = dt.date.fromisoformat(created[:10]), dt.datetime.now(dt.timezone.utc).date()
    m = (b.year - a.year) * 12 + b.month - a.month - (b.day < a.day)
    return f"{m // 12} years, {m % 12} months on GitHub"


def main():
    u = json.loads(get(f"https://api.github.com/users/{USER}"))
    total, active, streak, best = activity()
    e, out, x0 = html.escape, [], 384
    y = [74.0]

    def text(x, s, cls, chars=None):
        n = chars or len(s)
        out.append(f'<text x="{x:.1f}" y="{y[0]:.1f}" class="{cls}" textLength="{n*CW:.1f}" xml:space="preserve">{e(s)}</text>')

    def row(label, value, x=x0, cols=COLS):
        dots = "." * (cols - len(label) - len(value) - 3)
        text(x, label + ":", "k")
        text(x + (len(label) + 2) * CW, dots, "d")
        text(x + (cols - len(value)) * CW, value, "v")

    def head(s):
        y[0] += 10
        text(x0, s, "h")
        out.append(f'<path d="M{x0+(len(s)+1)*CW:.1f} {y[0]-4:.1f}H{x0+COLS*CW:.1f}" class="l"/>')
        y[0] += LH

    head(f"{USER}@github")
    for k, v in [("Name", u["name"]), ("Role", ROLE), ("Uptime", uptime(u["created_at"])), ("Languages", LANGUAGES)]:
        row(k, v); y[0] += LH
    head("Projects")
    for k, v in PROJECTS:
        row(k, v); y[0] += LH
    head("GitHub stats")
    half = (COLS - 3) // 2
    x2 = x0 + (COLS - half) * CW
    for (a, b), (c, d) in [(("Contributions", f"{total:,}"), ("Active days", str(active))),
                           (("Streak", f"{streak}d"), ("Best streak", f"{best}d")),
                           (("Repos", str(u["public_repos"])), ("Followers", str(u["followers"])))]:
        row(a, b, x0, half); row(c, d, x2, half); y[0] += LH
    y[0] += 2
    for i, c in enumerate(["#f7768e", "#ff9e64", "#e0af68", "#9ece6a", "#73daca", "#7dcfff", "#7aa2f7", "#bb9af7"]):
        out.append(f'<rect x="{x0+i*30}" y="{y[0]:.1f}" width="30" height="14" fill="{c}"/>')
    portrait = (HERE / "portrait.svgpart").read_text(encoding="utf-8")
    photo = (HERE / "photo.svgpart").read_text(encoding="utf-8")
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="860" height="440" viewBox="0 0 860 440" role="img" aria-label="{e(u["name"])}, {ROLE}: {total:,} contributions in the last year, {streak} day streak">
<defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#16182b"/><stop offset=".55" stop-color="#1c1a38"/><stop offset="1" stop-color="#0d2b36"/></linearGradient></defs>
<style>text{{font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,"DejaVu Sans Mono","Liberation Mono",monospace;font-size:13px}}.k{{fill:#7dcfff;font-weight:600}}.d{{fill:#4a5078}}.v{{fill:#e6e9ff}}.h{{fill:#bb9af7;font-weight:700}}.l{{stroke:#4a5078}}.t{{fill:#9aa3ce;font-size:12px}}.p text{{font-size:6.6px;font-weight:700}}</style>
<rect x=".5" y=".5" width="859" height="439" rx="14" fill="url(#g)" stroke="#343a5e"/>
<circle cx="24" cy="22" r="6" fill="#f7768e"/><circle cx="44" cy="22" r="6" fill="#e0af68"/><circle cx="64" cy="22" r="6" fill="#9ece6a"/>
<text x="88" y="26" class="t">README.md</text><text x="836" y="26" class="t" text-anchor="end">~/{USER}</text>
<path d="M0 44H860" stroke="#343a5e"/>
<rect x="24" y="62" width="332" height="358" rx="10" fill="#0c0e1a" stroke="#343a5e"/>
<g class="p">{portrait}</g>
{photo}
{chr(10).join(out)}
</svg>
'''
    (HERE / "profile.svg").write_text(svg, encoding="utf-8")
    print(f"contributions={total} active={active} streak={streak} best={best} lines_end={y[0]:.0f} bytes={len(svg)}")


main()
