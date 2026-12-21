"""рисует assets/steam-profile.svg: профиль в стиле steam, проекты вместо игр, ачивки всплывают по кругу.
цифры (коммиты, звёзды, репы) берёт из github через gh, поэтому приватные репы тоже считаются.
при смене картинки меняй имя файла, иначе github долго показывает старую из кэша.
запуск: python tools/profile.py (нужны pillow и залогиненный gh)"""
from __future__ import annotations

import base64
import json
import subprocess
import urllib.request
from datetime import datetime, timedelta, timezone
from html import escape
from pathlib import Path

from PIL import ImageFont

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
LOGIN = "amcntsh"

W, H = 830, 640  # ширина ридми на гитхабе
NAV, HEADER = 40, 196
FONT = "'Motiva Sans', -apple-system, 'Segoe UI', Roboto, Arial, sans-serif"
MONO = "Consolas, 'SF Mono', Menlo, 'Courier New', monospace"
T = 16.0  # круг всплывашек, секунды

# цвета steam
BG, NAVBG, PANEL = "#1b2838", "#171a21", "#0e1621"
WHITE, TEXT, MUTED, DIM = "#ffffff", "#acb2b8", "#8f98a0", "#626366"
BLUE, GREEN = "#66c0f4", "#90ba3c"

# проекты вместо игр: репа, название, обложка, строчка описания
GAMES = [
    ("LumenX", "LumenX", "lumenx", "telegram bot + mini app: nft gifts, stars, crypto, steam"),
    ("SDM", "Steam Drun Mod", "sdm", "steam client mod: друнья instead of friends, custom playtime"),
    ("TeleCLI", "TeleCLI", "telecli", "telegram in the terminal: photos, voice, stickers, mouse"),
    ("telegram-always-online", "telegram-always-online", "online", "keeps a telegram account online on a schedule"),
]
PLAYING = "LumenX"

# всплывашки: значок, заголовок, подпись, цвета значка
ACHIEVEMENTS = [
    ("🚀", "Friday Night Deploy", "pushed to prod at 23:58", ("#3b1d8f", "#0e4bd8")),
    ("👥", "Друнья", "renamed every friend on steam", ("#2a475e", "#66c0f4")),
    ("🟢", "Never Logged Off", "telegram says: online", ("#1c7cc0", "#2aabee")),
    ("💎", "Vibecoded a Wallet", "ton wallet, zero lines by hand", ("#0088cc", "#7fd3ff")),
]

# значки языков: короткое имя
LANG_SHORT = {"Python": "Py", "TypeScript": "TS", "JavaScript": "JS", "C#": "C#", "Objective-C": "ObjC",
              "HTML": "HTML", "C": "C"}

for path in (Path("C:/Windows/Fonts/segoeui.ttf"), Path("C:/Windows/Fonts/arial.ttf")):
    if path.exists():
        MEASURE = ImageFont.truetype(str(path), 16)
        break
else:
    MEASURE = ImageFont.load_default(16)


def width(s: str, size: float) -> float:
    # на маке шрифт шире segoe, берём с запасом
    return MEASURE.getlength(s) * size / 16 * 1.1


def text(x, y, s, size=14, fill=TEXT, weight=400, anchor="start", extra="") -> str:
    return (f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{fill}" font-weight="{weight}" '
            f'text-anchor="{anchor}" {extra}>{escape(s)}</text>')


def stats() -> dict:
    """профиль, все свои репы и по каждой: коммиты всего, за две недели, последний пуш"""
    since = (datetime.now(timezone.utc) - timedelta(days=14)).strftime("%Y-%m-%dT%H:%M:%SZ")
    query = """query($login: String!, $since: GitTimestamp!) { user(login: $login) {
      avatarUrl(size: 192) createdAt
      repositories(ownerAffiliations: OWNER, first: 100) { totalCount nodes {
        name isPrivate stargazerCount pushedAt primaryLanguage { name color }
        defaultBranchRef { target { ... on Commit {
          all: history { totalCount } recent: history(since: $since) { totalCount } } } } } } } }"""
    raw = subprocess.run(["gh", "api", "graphql", "-f", f"query={query}", "-F", f"login={LOGIN}",
                          "-F", f"since={since}"], capture_output=True, check=True, text=True).stdout
    return json.loads(raw)["data"]["user"]


def commits(repo: dict, key: str) -> int:
    ref = repo["defaultBranchRef"]
    return ref["target"][key]["totalCount"] if ref else 0


def capsule(kind: str, x: float, y: float, w: float, h: float) -> str:
    """обложка проекта 184:69, как капсула игры в стиме"""
    cx, cy = x + w / 2, y + h / 2
    clip = f'clip-path="url(#cap-{kind})"'
    out = [f'<clipPath id="cap-{kind}"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="2"/></clipPath>']
    if kind == "lumenx":
        out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="url(#g-lumenx)" {clip}/>')
        out.append(f'<circle cx="{x + w - 22}" cy="{y + 14}" r="34" fill="#ffffff" opacity=".07" {clip}/>')
        out.append(f'<path d="M{x + 22} {cy - 9}l2.5 6.5 6.5 2.5-6.5 2.5-2.5 6.5-2.5-6.5-6.5-2.5 6.5-2.5z" fill="#ffe8a3"/>')
        out.append(text(cx + 8, cy + 9, "LUMENX", 25, WHITE, 800, "middle", 'letter-spacing="3"'))
    elif kind == "sdm":
        out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="url(#g-sdm)" {clip}/>')
        for i in range(5):
            out.append(f'<circle cx="{x + w - 14}" cy="{y + 12 + i * 10}" r="{1.5 + i * 0.4}" fill="{BLUE}" opacity=".35"/>')
        out.append(text(cx, cy - 8, "STEAM", 10, BLUE, 700, "middle", 'letter-spacing="5"'))
        out.append(text(cx, cy + 16, "DRUN MOD", 22, WHITE, 800, "middle", 'letter-spacing="1"'))
    elif kind == "telecli":
        out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#0b0f0c" {clip}/>')
        for i in range(3):
            out.append(f'<circle cx="{x + 10 + i * 9}" cy="{y + 9}" r="2.5" fill="{("#ff5f57", "#febc2e", "#28c840")[i]}"/>')
        out.append(f'<text x="{x + 16}" y="{cy + 12}" font-size="20" fill="#4af626" font-family="{MONO}">'
                   f'&gt; telecli</text>')
        out.append(f'<rect x="{x + 16 + 108}" y="{cy - 4}" width="10" height="18" fill="#4af626" class="caret"/>')
    else:
        out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="url(#g-online)" {clip}/>')
        out.append(f'<path d="M{x + 18} {cy}l26-11-5 24-7-6-4 5v-7l11-9-14 8z" fill="#ffffff" opacity=".9"/>')
        out.append(text(x + 58, cy - 2, "ALWAYS", 15, WHITE, 800, extra='letter-spacing="2"'))
        out.append(text(x + 58, cy + 16, "ONLINE", 15, WHITE, 800, extra='letter-spacing="2"'))
        out.append(f'<circle cx="{x + w - 16}" cy="{cy + 10}" r="5" fill="#4ae36b" class="pulse"/>')
    out.append(f'<rect x="{x + .5}" y="{y + .5}" width="{w - 1}" height="{h - 1}" rx="2" fill="none" stroke="#000" opacity=".4"/>')
    return "".join(out)


def badge(cx: float, cy: float, label: str, color: str) -> str:
    """шестиугольный значок с цветом языка"""
    r = 18
    pts = " ".join(f"{cx + r * dx:.1f},{cy + r * dy:.1f}" for dx, dy in
                   ((0, -1), (.87, -.5), (.87, .5), (0, 1), (-.87, .5), (-.87, -.5)))
    size = 12 if len(label) <= 2 else 9
    return (f'<polygon points="{pts}" fill="{color}" stroke="#ffffff" stroke-opacity=".35" stroke-width="1.5"/>'
            f'<polygon points="{pts}" fill="url(#g-shine)"/>'
            + text(cx, cy + size * .36, label, size, WHITE, 800, "middle", 'stroke="#000" stroke-opacity=".35" '
                                                                          'stroke-width="2" paint-order="stroke"'))


def toast(i: int, emoji: str, title: str, sub: str, colors: tuple[str, str], css: list[str]) -> str:
    """всплывашка «ачивка получена» в правом нижнем углу, как в стиме"""
    w, h = 234, 66
    x, y = W - w - 12, H - h - 12
    slot = T / len(ACHIEVEMENTS)
    a, b = i * slot, (i + 1) * slot

    def p(t: float) -> str:
        return f"{t / T * 100:.2f}%"

    hidden, shown = "opacity:0;transform:translateY(90px)", "opacity:1;transform:none"
    steps = [f"0%{{{hidden if i else shown}}}"]
    if i:
        steps.append(f"{p(a)}{{{hidden}}}")
    steps += [f"{p(a + 0.35)},{p(b - 0.6)}{{{shown}}}", f"{p(b - 0.2)},100%{{{hidden}}}"]
    css.append(f"@keyframes t{i}{{{''.join(steps)}}}.t{i}{{animation:t{i} {T}s infinite both}}")
    return (f'<g class="t{i}"{" opacity=\"0\"" if i else ""}>'
            f'<linearGradient id="ti{i}" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{colors[0]}"/>'
            f'<stop offset="1" stop-color="{colors[1]}"/></linearGradient>'
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="3" fill="url(#g-toast)" stroke="#000" stroke-opacity=".5"/>'
            f'<rect x="{x + 9}" y="{y + 9}" width="48" height="48" rx="2" fill="url(#ti{i})"/>'
            + text(x + 33, y + 41, emoji, 24, WHITE, anchor="middle")
            + text(x + 68, y + 21, "Achievement Unlocked", 11, MUTED)
            + text(x + 68, y + 39, title, 14, WHITE, 700)
            + text(x + 68, y + 55, sub, 12, MUTED) + "</g>")


def profile() -> str:
    user = stats()
    repos = {r["name"]: r for r in user["repositories"]["nodes"]}
    av = "data:image/png;base64," + base64.b64encode(urllib.request.urlopen(user["avatarUrl"]).read()).decode()
    css, out = [], []

    defs = (
        '<defs>'
        f'<radialGradient id="g-bg" cx=".2" cy="0" r="1"><stop offset="0" stop-color="#2a475e"/>'
        f'<stop offset=".55" stop-color="{BG}"/><stop offset="1" stop-color="#121a24"/></radialGradient>'
        '<linearGradient id="g-ingame" x1="0" y1="0" x2="0" y2="1"><stop offset=".05" stop-color="#6a9b22"/>'
        '<stop offset=".95" stop-color="#4c6b22"/></linearGradient>'
        '<linearGradient id="g-lumenx" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#1e0b3d"/>'
        '<stop offset=".55" stop-color="#3b1d8f"/><stop offset="1" stop-color="#0e4bd8"/></linearGradient>'
        '<linearGradient id="g-sdm" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#0f1922"/>'
        '<stop offset="1" stop-color="#2a475e"/></linearGradient>'
        '<linearGradient id="g-online" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#2aabee"/>'
        '<stop offset="1" stop-color="#1667a8"/></linearGradient>'
        '<linearGradient id="g-btn" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#75b022"/>'
        '<stop offset="1" stop-color="#588a1b"/></linearGradient>'
        '<linearGradient id="g-toast" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#2a3546"/>'
        '<stop offset="1" stop-color="#1b2433"/></linearGradient>'
        '<linearGradient id="g-shine" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity=".35"/>'
        '<stop offset=".5" stop-color="#fff" stop-opacity="0"/></linearGradient>'
        '</defs>')

    out.append(f'<rect width="{W}" height="{H}" fill="url(#g-bg)"/>')

    # верхнее меню клиента
    out.append(f'<rect width="{W}" height="{NAV}" fill="{NAVBG}"/>')
    x = 24
    for item in ("STORE", "LIBRARY", "COMMUNITY", LOGIN.upper()):
        active = item == LOGIN.upper()
        out.append(text(x, 26, item, 14, "#1a9fff" if active else "#dcdedf", 700, extra='letter-spacing=".5"'))
        if active:
            out.append(f'<rect x="{x}" y="{NAV - 3}" width="{width(item, 14) / 1.1 + 2:.1f}" height="3" fill="#1a9fff"/>')
        x += width(item, 14) / 1.1 + 2 + 26

    # шапка профиля
    y0 = NAV
    out.append(f'<rect y="{y0}" width="{W}" height="{HEADER}" fill="#000" opacity=".28"/>')
    out.append(f'<rect x="22" y="{y0 + 22}" width="152" height="152" fill="url(#g-ingame)"/>'
               f'<image href="{av}" x="25" y="{y0 + 25}" width="146" height="146"/>')
    out.append(text(196, y0 + 48, "Aleksei Macintosh", 24, WHITE, 300))
    fy = y0 + 64
    out.append(f'<rect x="196" y="{fy}" width="18" height="4" fill="#fff"/><rect x="196" y="{fy + 4}" width="18" height="4" '
               f'fill="#0039a6"/><rect x="196" y="{fy + 8}" width="18" height="4" fill="#d52b1e"/>')
    out.append(text(222, fy + 11, "Aleksei · Moscow, Russian Federation", 13, DIM))
    out.append(text(196, y0 + 110, "frontend & backend dev · ceo & lead dev LumenX", 14, TEXT))
    out.append(text(196, y0 + 130, "telegram bots and mini apps, steam mods, ton stuff", 14, TEXT))
    out.append(f'<text x="196" y="{y0 + 162}" font-size="13" fill="{BLUE}">alekseimacintosh.com'
               f'<tspan fill="{DIM}">  ·  </tspan>t.me/fragmet</text>')

    # уровень, стаж, кнопка
    rx = W - 214
    years = datetime.now(timezone.utc).year - int(user["createdAt"][:4])
    out.append(text(rx, y0 + 48, "Level", 22, WHITE, 300))
    out.append(f'<circle cx="{rx + 92}" cy="{y0 + 40}" r="16" fill="none" stroke="#9b9b9b" stroke-width="2"/>'
               + text(rx + 92, y0 + 46, str(years), 16, WHITE, 400, "middle"))
    out.append(f'<rect x="{rx}" y="{y0 + 72}" width="192" height="52" fill="#000" opacity=".25"/>'
               + badge(rx + 26, y0 + 98, str(years), "#b8862e")
               + text(rx + 54, y0 + 94, "Years of Service", 13, WHITE)
               + text(rx + 54, y0 + 112, f"member since {user['createdAt'][:4]}", 12, MUTED))
    out.append(f'<rect x="{rx}" y="{y0 + 140}" width="192" height="32" rx="2" fill="url(#g-btn)"/>'
               + text(rx + 96, y0 + 161, "+  Add Friend", 14, "#d2efa9", 400, "middle"))

    # недавняя активность
    lx, lw = 24, 548
    y = y0 + HEADER + 16
    nodes = user["repositories"]["nodes"]
    recent = sum(commits(r, "recent") for r in nodes)
    out.append(f'<rect x="{lx}" y="{y}" width="{lw}" height="34" fill="#000" opacity=".3"/>'
               + text(lx + 12, y + 23, "Recent Activity", 15, WHITE)
               + text(lx + lw - 12, y + 23, f"{recent} commits past 2 weeks", 13, WHITE, anchor="end"))
    y += 42
    for repo, name, kind, desc in GAMES:
        r = repos[repo]
        pushed = datetime.fromisoformat(r["pushedAt"].replace("Z", "+00:00"))
        out.append(f'<rect x="{lx}" y="{y}" width="{lw}" height="74" fill="#000" opacity=".22"/>')
        out.append(capsule(kind, lx + 8, y + 5.5, 168, 63))
        out.append(text(lx + 190, y + 25, name, 16, WHITE))
        out.append(text(lx + lw - 12, y + 20, f"{commits(r, 'all'):,} commits on record", 13, MUTED, anchor="end"))
        out.append(text(lx + lw - 12, y + 38, f"last pushed on {pushed.day} {pushed:%b}", 13, MUTED, anchor="end"))
        out.append(text(lx + 190, y + 60, desc, 13, TEXT))
        y += 82

    # правая колонка: во что играет, значки, счётчики
    rx, y = 592, y0 + HEADER + 30
    out.append(text(rx, y, "Currently In-Game", 16, GREEN))
    out.append(text(rx, y + 22, PLAYING, 16, GREEN, 700))
    y += 58
    langs: dict[str, tuple[int, str]] = {}
    for r in nodes:
        if r["primaryLanguage"]:
            n, _ = langs.get(r["primaryLanguage"]["name"], (0, ""))
            langs[r["primaryLanguage"]["name"]] = (n + 1, r["primaryLanguage"]["color"])
    out.append(f'<text x="{rx}" y="{y}" font-size="16" fill="{WHITE}">Badges <tspan fill="{MUTED}">{len(langs)}</tspan></text>')
    top = sorted(langs.items(), key=lambda kv: -kv[1][0])[:5]
    for i, (lang, (_, color)) in enumerate(top):
        out.append(badge(rx + 20 + i * 42, y + 34, LANG_SHORT.get(lang, lang[:2]), color))
    y += 92
    public = sum(not r["isPrivate"] for r in nodes)
    stars = sum(r["stargazerCount"] for r in nodes)
    for label, value in (("Repositories", user["repositories"]["totalCount"]), ("Public", public), ("Stars", stars)):
        out.append(f'<text x="{rx}" y="{y}" font-size="15" fill="{WHITE}">{label} <tspan fill="{MUTED}">{value}</tspan></text>')
        y += 28

    css.append("@keyframes caret{0%,49%{opacity:1}50%,100%{opacity:0}}.caret{animation:caret 1.1s infinite}")
    css.append("@keyframes pulse{0%,100%{opacity:1}50%{opacity:.35}}.pulse{animation:pulse 2s infinite}")
    out.append(f'<clipPath id="toasts"><rect width="{W}" height="{H}"/></clipPath><g clip-path="url(#toasts)">'
               + "".join(toast(i, *a, css) for i, a in enumerate(ACHIEVEMENTS)) + "</g>")

    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
            f'font-family="{FONT}"><style>{"".join(css)}</style>{defs}'
            f'<clipPath id="win"><rect width="{W}" height="{H}" rx="10"/></clipPath>'
            f'<g clip-path="url(#win)">{"".join(out)}</g></svg>')


def main() -> None:
    ASSETS.mkdir(exist_ok=True)
    (ASSETS / "steam-profile.svg").write_text(profile(), encoding="utf-8")


if __name__ == "__main__":
    main()
