"""рисует assets/tg-chat.svg: окно телеги с перепиской, которая проигрывается по кругу.
при смене картинки меняй имя файла, иначе github долго показывает старую из кэша.
запуск: python tools/profile.py (нужен pillow, ширину текста меряем шрифтом segoe ui или arial)"""
from __future__ import annotations

import base64
import json
import urllib.request
from html import escape
from pathlib import Path

from PIL import ImageFont

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"

CW, INFO = 520, 310  # чат и правая панель «информация», вместе ровно ширина ридми на гитхабе
W, H = CW + INFO, 580
TOP, HEAD, INPUT = 32, 56, 56
FONT = "-apple-system, 'Segoe UI', Roboto, 'Open Sans', Arial, sans-serif"
SIZE = 15
T = 28.0  # длина круга, секунды
MAXW = 380  # шире пузырь не бывает, длинный текст переносится

# цвета ночной темы telegram desktop
BG, BAR, LINE = "#0e1621", "#17212b", "#101921"
TEXT, MUTED, BLUE, LINK = "#f5f5f5", "#6d7f8f", "#5eb5f7", "#6ab3f3"
IN, OUT, OUT_TIME = "#182533", "#2b5278", "#7da8d3"

# кто, во сколько появляется, текст. sticker это кот
CHAT = [
    ("out", 0.6, "hey"),
    ("in", 2.0, "yo"),
    ("in", 2.9, "what's up"),
    ("out", 4.6, "what do you do?"),
    ("in", 6.4, "python backend engineer"),
    ("in", 7.8, "currently building LumenX"),
    ("out", 9.8, "like what"),
    ("in", 12.0, "mostly async python, system design and backend architecture"),
    ("in", 14.2, "i'm really into designing how complex systems work under the hood"),
    ("in", 16.4, "how services communicate, how state is managed, what happens when things fail"),
    ("in", 18.2, "i do frontend as well"),
    ("in", 19.8, "always down to work on interesting products"),
    ("in", 21.6, "hmu on tg t.me/fragmet"),
    ("sticker", 23.4, ""),
]
FADE = T - 1.5

for path in (Path("C:/Windows/Fonts/segoeui.ttf"), Path("C:/Windows/Fonts/arial.ttf")):
    if path.exists():
        MEASURE = ImageFont.truetype(str(path), SIZE)
        break
else:
    MEASURE = ImageFont.load_default(SIZE)


def width(s: str, size: int = SIZE) -> float:
    # на маке шрифт шире segoe, берём с запасом
    return MEASURE.getlength(s) * size / SIZE * 1.12


def pct(t: float) -> str:
    return f"{min(max(t, 0), T) / T * 100:.2f}%"


def appear(name: str, start: float) -> str:
    """невидимо до start, потом видно до конца круга. где анимации не работают, просто видно"""
    return (f"@keyframes {name}{{0%,{pct(start - 0.01)}{{opacity:0;transform:translateY(8px)}}"
            f"{pct(start + 0.2)},{pct(FADE)}{{opacity:1;transform:none}}{pct(FADE + 0.4)},100%{{opacity:0}}}}"
            f".{name}{{animation:{name} {T}s infinite both}}")


def text(x, y, s, size=SIZE, fill=TEXT, weight=400, anchor="start", extra="") -> str:
    return (f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{fill}" font-weight="{weight}" '
            f'text-anchor="{anchor}" {extra}>{escape(s)}</text>')


def avatar_uri() -> str:
    user = json.load(urllib.request.urlopen("https://api.github.com/users/amcntsh"))
    png = urllib.request.urlopen(user["avatar_url"] + "&s=96").read()
    return "data:image/png;base64," + base64.b64encode(png).decode()


def message_text(s: str, x: float, y: float) -> str:
    """ссылки в тексте подсвечиваем как телега"""
    if "t.me/" not in s:
        return text(x, y, s)
    head, link = s.split("t.me/", 1)
    return (f'<text x="{x:.1f}" y="{y:.1f}" font-size="{SIZE}" fill="{TEXT}">{escape(head)}'
            f'<tspan fill="{LINK}">t.me/{escape(link)}</tspan></text>')


def wrap(s: str, limit: float) -> list[str]:
    """режем по словам, чтобы строка влезала в limit"""
    lines = [""]
    for word in s.split():
        line = f"{lines[-1]} {word}".strip()
        if lines[-1] and width(line) > limit:
            lines.append(word)
        else:
            lines[-1] = line
    return lines


def bubble(who: str, s: str, y: float, clock: str, tail: bool, read_at: float | None, css: list[str], key: str) -> tuple[str, float]:
    out = who == "out"
    meta = width(clock, 12) + (20 if out else 0)
    lines = wrap(s, MAXW - 24)
    last = width(lines[-1]) + meta + 30
    own = last > MAXW  # время не влезает в последнюю строку, уходит на свою, как в телеге
    w = max(max(width(line) for line in lines) + 24, meta + 24 if own else last)
    h = 34 + (len(lines) - 1) * 20 + (16 if own else 0)
    x = CW - 12 - w if out else 12
    fill = OUT if out else IN
    parts = [f'<rect x="{x:.1f}" y="{y}" width="{w:.1f}" height="{h}" rx="15" fill="{fill}"/>']
    if tail:
        # хвостик у последнего сообщения подряд, как в телеге
        if out:
            parts.append(f'<path d="M{x + w - 12:.1f} {y + h - 14} L{x + w + 7:.1f} {y + h} L{x + w - 16:.1f} {y + h} Z" fill="{fill}"/>')
        else:
            parts.append(f'<path d="M{x + 12:.1f} {y + h - 14} L{x - 7:.1f} {y + h} L{x + 16:.1f} {y + h} Z" fill="{fill}"/>')
    for i, line in enumerate(lines):
        parts.append(message_text(line, x + 12, y + 22 + i * 20))
    tx = x + w - 10 - (20 if out else 0)
    parts.append(text(tx, y + h - 9, clock, 12, OUT_TIME if out else MUTED, anchor="end"))
    if out:
        tick = f'fill="none" stroke="{OUT_TIME}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"'
        parts.append(f'<path d="M{x + w - 25:.1f} {y + h - 14}l3 3l6-7" {tick}/>')
        if read_at is not None:
            css.append(appear(f"{key}r", read_at))
            parts.append(f'<path d="M{x + w - 19:.1f} {y + h - 11}l6-7" {tick} class="{key}r"/>')
    return "".join(parts), h


def telegram() -> str:
    av = avatar_uri()
    cat = "data:image/gif;base64," + base64.b64encode((ASSETS / "cat.gif").read_bytes()).decode()
    css, out = [], []

    out.append(f'<rect width="{W}" height="{H}" fill="{BG}"/>')

    # заголовок окна как у telegram desktop на винде
    out.append(f'<rect width="{W}" height="{TOP}" fill="{BAR}"/>')
    out.append(text(14, 21, "Telegram", 12, MUTED))
    out.append(f'<path d="M{W - 118} 16h10" stroke="{MUTED}"/>')
    out.append(f'<rect x="{W - 73}" y="11" width="10" height="10" fill="none" stroke="{MUTED}"/>')
    out.append(f'<path d="M{W - 27} 11l10 10M{W - 17} 11l-10 10" stroke="{MUTED}"/>')

    # шапка чата
    y0 = TOP
    out.append(f'<rect y="{y0}" width="{CW}" height="{HEAD}" fill="{BAR}"/>'
               f'<line x1="0" y1="{y0 + HEAD}" x2="{CW}" y2="{y0 + HEAD}" stroke="{LINE}"/>')
    out.append(f'<circle cx="36" cy="{y0 + 28}" r="20" fill="#e8e8e8"/>'
               f'<clipPath id="av"><circle cx="36" cy="{y0 + 28}" r="20"/></clipPath>'
               f'<image href="{av}" x="16" y="{y0 + 8}" width="40" height="40" clip-path="url(#av)" '
               f'style="image-rendering:pixelated"/>')
    out.append(text(68, y0 + 25, "Aleksei Macintosh", 15, TEXT, 600))
    out.append(text(68, y0 + 44, "online", 13, BLUE, extra='class="online"'))
    out.append(text(68, y0 + 44, "typing...", 13, BLUE, extra='class="typing"'))
    # лупа, трубка, три точки
    ix = CW - 112
    out.append(f'<circle cx="{ix}" cy="{y0 + 26}" r="7" fill="none" stroke="{MUTED}" stroke-width="2"/>'
               f'<path d="M{ix + 5} {y0 + 31}l6 6" stroke="{MUTED}" stroke-width="2" stroke-linecap="round"/>')
    out.append(f'<path d="M{CW - 74} {y0 + 19}c0 9 6 15 15 15l2-4-4-3-2 2c-3-1-5-3-6-6l2-2-3-4z" '
               f'fill="none" stroke="{MUTED}" stroke-width="2" stroke-linejoin="round"/>')
    for i in range(3):
        out.append(f'<circle cx="{CW - 26}" cy="{y0 + 19 + i * 7}" r="2" fill="{MUTED}"/>')

    # «печатает» в шапке перед каждым его сообщением
    typing = [(t - 1.0, t) for who, t, _ in CHAT if who != "out"]

    def frames(during: int) -> str:
        steps = [f"0%{{opacity:{1 - during}}}"]
        for a, b in typing:
            steps += [f"{pct(a)}{{opacity:{during}}}", f"{pct(b)}{{opacity:{1 - during}}}"]
        return "".join(steps)

    css.append(f"@keyframes typing{{{frames(1)}}}.typing{{animation:typing {T}s infinite step-end}}")
    css.append(f"@keyframes online{{{frames(0)}}}.online{{animation:online {T}s infinite step-end}}")

    # переписка прижата к полю ввода, как в телеге: новое сообщение снизу, старые уезжают вверх
    feed_top, feed_bottom = y0 + HEAD, H - INPUT
    bubbles, shifts = [], []
    y = feed_top + 14
    minute = 41
    for i, (who, t, s) in enumerate(CHAT):
        key = f"m{i}"
        css.append(appear(key, t))
        nxt = CHAT[i + 1][0] if i + 1 < len(CHAT) else None
        if i and CHAT[i - 1][0] != who:
            y += 6
        if who == "sticker":
            bubbles.append(f'<g class="{key}"><clipPath id="st"><rect x="12" y="{y}" width="140" height="140" rx="12"/>'
                           f'</clipPath><image href="{cat}" x="12" y="{y}" width="140" height="140" clip-path="url(#st)"/>'
                           f'<rect x="96" y="{y + 114}" width="48" height="20" rx="10" fill="#000" opacity=".45"/>'
                           + text(120, y + 128, f"18:{minute:02d}", 12, TEXT, anchor="middle") + "</g>")
            y += 148
        else:
            read = next((tt for ww, tt, _ in CHAT[i + 1:] if ww != "out"), None) if who == "out" else None
            body, h = bubble(who, s, y, f"18:{minute:02d}", nxt != who, read, css, key)
            bubbles.append(f'<g class="{key}">{body}</g>')
            y += h + 4
        if t > 9:
            minute = 42
        shifts.append((t, y + 10 - feed_bottom))

    first = shifts[0][1]
    scroll, last = [f"0%{{transform:translateY({-first}px)}}"], first
    for t, shift in shifts[1:]:
        scroll += [f"{pct(t)}{{transform:translateY({-last}px)}}", f"{pct(t + 0.25)}{{transform:translateY({-shift}px)}}"]
        last = shift
    scroll += [f"{pct(FADE + 0.4)}{{transform:translateY({-last}px)}}",
               f"{pct(FADE + 0.5)},100%{{transform:translateY({-first}px)}}"]
    css.append(f"@keyframes scroll{{{''.join(scroll)}}}.scroll{{animation:scroll {T}s infinite both}}")
    out.append(f'<clipPath id="feed"><rect y="{feed_top}" width="{CW}" height="{feed_bottom - feed_top}"/></clipPath>'
               f'<g clip-path="url(#feed)"><g class="scroll">{"".join(bubbles)}</g></g>')

    # поле ввода: скрепка, текст, смайлик, микрофон
    iy = H - INPUT
    out.append(f'<rect y="{iy}" width="{CW}" height="{INPUT}" fill="{BAR}"/>')
    out.append(f'<path d="M30 {iy + 30}l9-9a4 4 0 0 1 6 6l-11 11a7 7 0 0 1-10-10l10-10" fill="none" stroke="{MUTED}" '
               f'stroke-width="2" stroke-linecap="round"/>')
    out.append(text(62, iy + 33, "Write a message...", 15, MUTED))
    out.append(f'<rect x="61" y="{iy + 18}" width="1.5" height="20" fill="{BLUE}" class="caret"/>')
    css.append("@keyframes caret{0%,49%{opacity:1}50%,100%{opacity:0}}.caret{animation:caret 1.1s infinite}")
    ex = CW - 76
    out.append(f'<circle cx="{ex}" cy="{iy + 28}" r="10" fill="none" stroke="{MUTED}" stroke-width="2"/>'
               f'<circle cx="{ex - 4}" cy="{iy + 25}" r="1.5" fill="{MUTED}"/><circle cx="{ex + 4}" cy="{iy + 25}" r="1.5" '
               f'fill="{MUTED}"/><path d="M{ex - 5} {iy + 31}q5 5 10 0" fill="none" stroke="{MUTED}" stroke-width="2" '
               f'stroke-linecap="round"/>')
    mx = CW - 32
    out.append(f'<rect x="{mx - 5}" y="{iy + 15}" width="10" height="17" rx="5" fill="none" stroke="{MUTED}" stroke-width="2"/>'
               f'<path d="M{mx - 9} {iy + 26}a9 9 0 0 0 18 0M{mx} {iy + 35}v5" fill="none" stroke="{MUTED}" stroke-width="2" '
               f'stroke-linecap="round"/>')

    out.append(info_panel(av))

    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
            f'font-family="{FONT}"><style>{"".join(css)}</style>'
            f'<clipPath id="win"><rect width="{W}" height="{H}" rx="10"/></clipPath>'
            f'<g clip-path="url(#win)">{"".join(out)}</g></svg>')


def info_panel(av: str) -> str:
    """правая колонка как в telegram desktop: аватарка, имя, о себе, юзернейм, уведомления"""
    x0, cx = CW, CW + INFO / 2
    icon = f'fill="none" stroke="{MUTED}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"'
    out = [f'<rect x="{x0}" y="{TOP}" width="{INFO}" height="{H - TOP}" fill="{BAR}"/>',
           f'<line x1="{x0}" y1="{TOP}" x2="{x0}" y2="{H}" stroke="{LINE}"/>',
           text(x0 + 20, TOP + 34, "User Info", 15, TEXT, 600),
           f'<path d="M{W - 34} {TOP + 22}l10 10M{W - 24} {TOP + 22}l-10 10" {icon}/>']
    ay = TOP + HEAD + 62
    out.append(f'<circle cx="{cx}" cy="{ay}" r="48" fill="#e8e8e8"/>'
               f'<clipPath id="av2"><circle cx="{cx}" cy="{ay}" r="48"/></clipPath>'
               f'<image href="{av}" x="{cx - 48}" y="{ay - 48}" width="96" height="96" clip-path="url(#av2)" '
               f'style="image-rendering:pixelated"/>')
    out.append(text(cx, ay + 80, "Aleksei Macintosh", 17, TEXT, 600, "middle"))
    out.append(text(cx, ay + 101, "online", 13, BLUE, anchor="middle", extra='class="online"'))
    out.append(text(cx, ay + 101, "typing...", 13, BLUE, anchor="middle", extra='class="typing"'))

    y = ay + 128
    out.append(f'<rect x="{x0}" y="{y}" width="{INFO}" height="8" fill="{LINE}"/>')
    # о себе
    y += 30
    out.append(f'<circle cx="{x0 + 32}" cy="{y + 2}" r="9" {icon}/><path d="M{x0 + 32} {y + 1}v6M{x0 + 32} {y - 3}v.5" {icon}/>')
    out.append(text(x0 + 64, y + 7, "python backend engineer", 15))
    out.append(f'<text x="{x0 + 64}" y="{y + 28}" font-size="15" fill="{LINK}">alekseimacintosh.com</text>')
    out.append(text(x0 + 64, y + 47, "Bio", 13, MUTED))
    # юзернейм
    y += 76
    out.append(text(x0 + 32, y + 8, "@", 19, MUTED, 600, "middle"))
    out.append(f'<text x="{x0 + 64}" y="{y + 7}" font-size="15" fill="{LINK}">fragmet</text>')
    out.append(text(x0 + 64, y + 26, "Username", 13, MUTED))
    # уведомления с включённым переключателем
    y += 56
    out.append(f'<path d="M{x0 + 25} {y + 6}c0-9 3-13 7-13s7 4 7 13l2 3h-18zM{x0 + 29} {y + 12}a3 3 0 0 0 6 0" {icon}/>')
    out.append(text(x0 + 64, y + 8, "Notifications", 15))
    out.append(f'<rect x="{W - 58}" y="{y - 4}" width="34" height="16" rx="8" fill="{BLUE}"/>'
               f'<circle cx="{W - 32}" cy="{y + 4}" r="6" fill="#ffffff"/>')
    return "".join(out)


def main() -> None:
    (ASSETS / "tg-chat.svg").write_text(telegram(), encoding="utf-8")


if __name__ == "__main__":
    main()
