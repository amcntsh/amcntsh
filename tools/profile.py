"""собирает картинки профиля: окно telecli с перепиской и кнопки-клавиши.
запуск: python tools/profile.py, svg ложатся в assets/"""
from __future__ import annotations

import base64
import json
import urllib.request
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"

W, H = 960, 600
SIDE = 340
FONT = "ui-monospace, SFMono-Regular, Menlo, Consolas, 'DejaVu Sans Mono', monospace"
CHAR = 8.6  # ширина символа моноширинного шрифта при 14px с запасом
T = 20.0  # длина цикла анимации, секунды

BG, PANEL, LINE = "#0f1115", "#171a20", "#262b33"
TEXT, MUTED, GOLD, ONLINE = "#e6e6e6", "#8b949e", "#f4de96", "#4fce5d"
IN_BUBBLE, OUT_BUBBLE = "#1f242c", "#2b3a55"

CHATS = [
    # имя, инициалы, цвет, превью, справа, бейдж
    ("Aleksei Macintosh", None, None, "typing…", "now", ""),
    ("LumenX", "LX", "#e1a95f", "ceo & lead dev", "today", ""),
    ("TeleCLI", "TC", "#65aadd", "telegram in the terminal", "today", "new"),
    ("SDM", "SD", "#a695e7", "steam drun mod", "mon", "★3"),
    ("telegram-always-online", "TA", "#7bc862", "keeps your account online", "sun", "★1"),
    ("steves-wallet", "SW", "#e17076", "fully vibecoded ton wallet", "sep", ""),
    ("macmini", "MM", "#6ec9cb", "home server, client sites", "always", ""),
]

# кто, когда появляется (сек), строки. кто: in / out / sticker
MESSAGES = [
    ("in", 0.8, ["hey, i'm aleksei"]),
    ("in", 2.2, ["i build telegram bots and websites"]),
    ("in", 3.6, ["ceo & lead dev at lumenx"]),
    ("in", 5.4, ["client sites run on a mac mini at home,", "with an edge cache in amsterdam,", "so they stay up when my wifi doesn't"]),
    ("sticker", 7.6, []),
    ("out", 10.0, ["nice. can i order a site?"]),
    ("in", 12.2, ["sure. alekseimacintosh.com", "or t.me/fragmet"]),
]
READ_AT = 10.9  # вторая галочка у исходящего
FADE = T - 1.2  # всё гаснет перед новым кругом


def pct(t: float) -> str:
    return f"{t / T * 100:.2f}%"


def appear(name: str, start: float, end: float = FADE) -> str:
    """keyframes: невидимо до start, видно до end. без поддержки анимаций элемент просто виден"""
    a, b = max(start - 0.01, 0), start + 0.25
    return (f"@keyframes {name}{{0%,{pct(a)}{{opacity:0;transform:translateY(6px)}}"
            f"{pct(b)},{pct(end)}{{opacity:1;transform:none}}"
            f"{pct(min(end + 0.3, T))},100%{{opacity:0}}}}"
            f".{name}{{animation:{name} {T}s infinite both}}")


def b64(path: Path, mime: str) -> str:
    return f"data:{mime};base64,{base64.b64encode(path.read_bytes()).decode()}"


def avatar_uri() -> str:
    user = json.load(urllib.request.urlopen("https://api.github.com/users/amcntsh"))
    png = urllib.request.urlopen(user["avatar_url"] + "&s=96").read()
    return "data:image/png;base64," + base64.b64encode(png).decode()


def text(x, y, s, size=14, fill=TEXT, weight=400, anchor="start", extra="") -> str:
    return (f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" font-weight="{weight}" '
            f'text-anchor="{anchor}" {extra}>{escape(s)}</text>')


def chat_window() -> str:
    av = avatar_uri()
    css, out = [], []

    # окно и верхняя строка
    out.append(f'<rect width="{W}" height="{H}" rx="12" fill="{BG}" stroke="{LINE}"/>')
    out.append(f'<rect width="{W}" height="34" rx="12" fill="{PANEL}"/><rect y="22" width="{W}" height="12" fill="{PANEL}"/>')
    for i, c in enumerate(("#ff5f57", "#febc2e", "#28c840")):
        out.append(f'<circle cx="{20 + i * 20}" cy="17" r="6" fill="{c}"/>')
    out.append(text(W / 2, 22, "telecli", 13, MUTED, anchor="middle"))
    out.append(text(16, 56, "TeleCLI", 13, GOLD, 700) + text(80, 56, "by @amcntsh", 13, MUTED))
    out.append(text(W - 16, 56, "you", 13, TEXT, 700, "end"))

    # слева: поиск, вкладки, чаты
    out.append(f'<rect x="12" y="70" width="{SIDE - 24}" height="30" rx="4" fill="{PANEL}" stroke="{LINE}"/>')
    out.append(text(24, 90, "search", 13, MUTED))
    x = 16
    for i, tab in enumerate(("all", "projects", "work", "archive")):
        out.append(text(x, 124, tab, 13, TEXT if i == 0 else MUTED, 700 if i == 0 else 400))
        if i == 0:
            out.append(f'<rect x="{x}" y="130" width="{len(tab) * CHAR}" height="2" fill="{GOLD}"/>')
        x += len(tab) * CHAR + 18
    out.append(f'<line x1="{SIDE}" y1="66" x2="{SIDE}" y2="{H - 28}" stroke="{LINE}"/>')
    y = 142
    for i, (name, ini, color, preview, when, badge) in enumerate(CHATS):
        if i == 0:
            out.append(f'<rect x="0" y="{y}" width="{SIDE}" height="58" fill="#1d2633"/>')
            out.append(f'<clipPath id="av0"><rect x="14" y="{y + 9}" width="40" height="40" rx="4"/></clipPath>')
            out.append(f'<image href="{av}" x="14" y="{y + 9}" width="40" height="40" clip-path="url(#av0)" '
                       f'style="image-rendering:pixelated"/>')
            out.append(f'<circle cx="52" cy="{y + 47}" r="5" fill="{ONLINE}" stroke="#1d2633" stroke-width="2"/>')
        else:
            out.append(f'<rect x="14" y="{y + 9}" width="40" height="40" rx="4" fill="{color}"/>')
            out.append(text(34, y + 34, ini, 13, "#ffffff", 700, "middle"))
        out.append(text(66, y + 25, name, 14, TEXT, 700))
        out.append(text(SIDE - 14, y + 25, when, 12, MUTED, anchor="end"))
        if i == 0:
            # в списке «печатает» мигает, как будто он правда пишет
            out.append(text(66, y + 45, preview, 13, GOLD, extra='font-style="italic" class="blink"'))
        else:
            out.append(text(66, y + 45, preview[:30], 13, MUTED))
        if badge:
            bw = len(badge) * CHAR + 10
            out.append(f'<rect x="{SIDE - 14 - bw}" y="{y + 32}" width="{bw}" height="18" rx="9" fill="{GOLD}"/>')
            out.append(text(SIDE - 14 - bw / 2, y + 45, badge, 12, "#141414", 700, "middle"))
        y += 58

    # справа: шапка чата
    rx = SIDE
    out.append(f'<rect x="{rx}" y="66" width="{W - rx}" height="50" fill="{PANEL}"/>')
    out.append(f'<clipPath id="av1"><rect x="{rx + 16}" y="74" width="34" height="34" rx="4"/></clipPath>')
    out.append(f'<image href="{av}" x="{rx + 16}" y="74" width="34" height="34" clip-path="url(#av1)" '
               f'style="image-rendering:pixelated"/>')
    out.append(text(rx + 62, 89, "Aleksei Macintosh", 14, TEXT, 700))
    out.append(text(rx + 62, 107, "online", 13, ONLINE, extra='class="st-online"'))
    out.append(text(rx + 62, 107, "typing…", 13, GOLD, extra='font-style="italic" class="st-typing"'))

    # статус: «печатает» перед каждым входящим, иначе «в сети»
    typing = [(t - 0.9, t) for who, t, _ in MESSAGES if who in ("in", "sticker")]

    def frames(during: int) -> str:
        steps = [f"0%{{opacity:{1 - during}}}"]
        for a, b in typing:
            steps += [f"{pct(a)}{{opacity:{during}}}", f"{pct(b)}{{opacity:{1 - during}}}"]
        return "".join(steps)

    css.append(f"@keyframes typing{{{frames(1)}}}.st-typing{{animation:typing {T}s infinite step-end}}")
    css.append(f"@keyframes online{{{frames(0)}}}.st-online{{animation:online {T}s infinite step-end}}")
    css.append("@keyframes blink{0%,100%{opacity:1}50%{opacity:.35}}.blink{animation:blink 1.4s infinite}")

    # сообщения. лента прокручивается вверх, когда новое не влезает над полем ввода
    cat = b64(ASSETS / "cat.gif", "image/gif")
    iy = H - 82
    bubbles: list[str] = []
    shifts: list[tuple[float, float]] = []
    y = 136
    for i, (who, t, lines) in enumerate(MESSAGES):
        name = f"m{i}"
        css.append(appear(name, t))
        if who == "sticker":
            bubbles.append(f'<g class="{name}"><clipPath id="st"><rect x="{rx + 20}" y="{y}" width="110" '
                           f'height="110" rx="10"/></clipPath><image href="{cat}" x="{rx + 20}" y="{y}" width="110" '
                           f'height="110" clip-path="url(#st)"/></g>')
            y += 122
            shifts.append((t, max(0, y - (iy - 4))))
            continue
        width = max(len(s) for s in lines) * CHAR + 24 + (46 if who == "out" else 40)
        height = 22 * len(lines) + 14
        bx = W - 20 - width if who == "out" else rx + 20
        fill = OUT_BUBBLE if who == "out" else IN_BUBBLE
        parts = [f'<rect x="{bx}" y="{y}" width="{width}" height="{height}" rx="8" fill="{fill}"/>']
        for j, line in enumerate(lines):
            parts.append(text(bx + 12, y + 22 + j * 22, line, 14))
        clock = f"21:{37 + i:02d}"
        if who == "out":
            parts.append(text(bx + width - 30, y + height - 8, clock, 11, MUTED, anchor="end"))
            parts.append(text(bx + width - 10, y + height - 8, "✓", 11, MUTED, anchor="end"))
            css.append(appear("read", READ_AT, FADE))
            parts.append(text(bx + width - 16, y + height - 8, "✓", 11, MUTED, anchor="end", extra='class="read"'))
        else:
            parts.append(text(bx + width - 10, y + height - 8, clock, 11, MUTED, anchor="end"))
        bubbles.append(f'<g class="{name}">{"".join(parts)}</g>')
        y += height + 10
        shifts.append((t, max(0, y - (iy - 4))))

    scroll = ["0%{transform:none}"]
    last = 0.0
    for t, shift in shifts:
        if shift != last:
            scroll += [f"{pct(t)}{{transform:translateY({-last}px)}}",
                       f"{pct(t + 0.3)}{{transform:translateY({-shift}px)}}"]
            last = shift
    scroll += [f"{pct(FADE + 0.4)}{{transform:translateY({-last}px)}}", f"{pct(FADE + 0.5)},100%{{transform:none}}"]
    css.append(f"@keyframes scroll{{{''.join(scroll)}}}.scroll{{animation:scroll {T}s infinite both}}")
    out.append(f'<clipPath id="feed"><rect x="{rx}" y="116" width="{W - rx}" height="{iy - 116}"/></clipPath>'
               f'<g clip-path="url(#feed)"><g class="scroll">{"".join(bubbles)}</g></g>')

    # поле ввода и подсказки клавиш
    out.append(f'<rect x="{rx}" y="{iy}" width="{W - rx}" height="54" fill="{PANEL}"/>')
    out.append(f'<rect x="{rx + 12}" y="{iy + 10}" width="30" height="34" rx="4" fill="{LINE}"/>')
    out.append(text(rx + 27, iy + 32, "+", 16, TEXT, 700, "middle"))
    out.append(f'<rect x="{rx + 50}" y="{iy + 10}" width="{W - rx - 210}" height="34" rx="4" fill="{BG}" stroke="{LINE}"/>')
    out.append(f'<rect x="{rx + 62}" y="{iy + 18}" width="2" height="18" fill="{GOLD}" class="caret"/>')
    out.append(text(rx + 70, iy + 32, "message", 14, MUTED))
    out.append(text(W - 132, iy + 32, "voice", 13, TEXT, 700, "middle"))
    out.append(f'<rect x="{W - 100}" y="{iy + 10}" width="88" height="34" rx="4" fill="{GOLD}"/>')
    out.append(text(W - 56, iy + 32, "send", 13, "#141414", 700, "middle"))
    css.append("@keyframes caret{0%,49%{opacity:1}50%,100%{opacity:0}}.caret{animation:caret 1s infinite}")

    out.append(f'<rect y="{H - 28}" width="{W}" height="28" rx="0" fill="{PANEL}"/>')
    x = 16
    for key, label in (("^q", "quit"), ("^f", "search"), ("←→", "panes"), ("r", "reply"), ("^v", "paste")):
        out.append(text(x, H - 9, key, 12, GOLD, 700) + text(x + len(key) * 7.5 + 6, H - 9, label, 12, MUTED))
        x += (len(key) + len(label)) * 7.5 + 30

    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
            f'font-family="{FONT}"><style>{"".join(css)}</style>'
            f'<clipPath id="win"><rect width="{W}" height="{H}" rx="12"/></clipPath>'
            f'<g clip-path="url(#win)">{"".join(out)}</g></svg>')


def key_button(key: str, label: str) -> str:
    w = 150
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="30" viewBox="0 0 {w} 30" '
            f'font-family="{FONT}"><rect width="{w}" height="30" rx="6" fill="{PANEL}" stroke="{LINE}"/>'
            f'<rect x="5" y="5" width="{len(key) * 9 + 12}" height="20" rx="4" fill="{GOLD}"/>'
            + text(11, 20, key, 13, "#141414", 700)
            + text(len(key) * 9 + 25, 20, label, 13, TEXT) + "</svg>")


def main() -> None:
    (ASSETS / "telecli.svg").write_text(chat_window(), encoding="utf-8")
    for name, key, label in (("site", "w", "website"), ("works", "p", "portfolio"),
                             ("telegram", "t", "telegram"), ("forgejo", "g", "forgejo")):
        (ASSETS / f"key-{name}.svg").write_text(key_button(key, label), encoding="utf-8")


if __name__ == "__main__":
    main()
