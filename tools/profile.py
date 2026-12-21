"""рисует assets/profile.svg: окно телеги с перепиской, которая проигрывается по кругу,
справа профиль как в unigram: ава, подарки вокруг неё, био, юзернейм, закреплённые подарки.
картинки профиля лежат в assets/tg (вырезаны со скринов телеги).
при смене картинки меняй имя файла, иначе github долго показывает старую из кэша.
запуск: python tools/profile.py (нужен pillow, ширину текста меряем шрифтом segoe ui или arial)"""
from __future__ import annotations

import base64
from html import escape
from pathlib import Path

from PIL import ImageFont

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
TG = ASSETS / "tg"
NAME = "ãm"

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


def uri(path: Path) -> str:
    mime = {".jpg": "jpeg", ".png": "png", ".gif": "gif"}[path.suffix]
    return f"data:image/{mime};base64," + base64.b64encode(path.read_bytes()).decode()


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
    av, status = uri(TG / "avatar.jpg"), uri(TG / "cut-flower.png")
    cat = uri(ASSETS / "cat.gif")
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
    out.append(f'<clipPath id="av"><circle cx="36" cy="{y0 + 28}" r="20"/></clipPath>'
               f'<image href="{av}" x="16" y="{y0 + 8}" width="40" height="40" clip-path="url(#av)"/>')
    out.append(text(68, y0 + 25, NAME, 15, TEXT, 600))
    out.append(f'<image href="{status}" x="{68 + width(NAME) / 1.12 + 5:.1f}" y="{y0 + 11}" width="18" height="18"/>')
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

    out.append(info_panel(av, status, css))

    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
            f'font-family="{FONT}"><style>{"".join(css)}</style>'
            f'<clipPath id="win"><rect width="{W}" height="{H}" rx="10"/></clipPath>'
            f'<g clip-path="url(#win)">{"".join(out)}</g></svg>')


# профиль в unigram: серая шапка, тёмные карточки
P_BG, P_CARD, P_TAB, P_TEXT, P_MUTED = "#1f2627", "#2c3335", "#3b4447", "#e9edf0", "#8a9599"
# подарки вокруг авы: файл, сдвиг от центра авы, размер, когда выскакивает.
# float-* вырезаны со скрина вместе с фоном шапки, края растворяются маской; cut-* уже без фона
FLOATS = [("float-santa", -108, -52, 32, 0.15), ("float-bath", -80, -10, 32, 0.3), ("float-parrot2", -96, 44, 32, 0.45),
          ("cut-flower", 84, 0, 30, 0.6), ("float-parrot", 124, -36, 32, 0.75), ("cut-icicle", 28, 56, 26, 0.9)]
PINNED = ["flower", "gladiator", "icicle"]


def once(css: list[str], key: str, name: str, delay: float, seconds: float) -> str:
    """анимация подарка проигрывается один раз при открытии, потом он просто стоит"""
    css.append(f".{key}{{transform-box:fill-box;transform-origin:center;animation:{name} {seconds}s ease-out {delay}s both}}")
    return f'class="{key}"'


def info_panel(av: str, status: str, css: list[str]) -> str:
    """правая колонка как мой профиль в unigram: подарки вокруг авы, музыка, баланс, био, юзернейм, подарки"""
    x0, cx = CW, CW + INFO / 2
    icon = f'fill="none" stroke="{P_MUTED}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"'
    hb = 258
    out = [f'<rect x="{x0}" y="{TOP}" width="{INFO}" height="{H - TOP}" fill="{P_BG}"/>',
           f'<linearGradient id="hdr" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#43505e"/>'
           f'<stop offset=".45" stop-color="#56636f"/><stop offset="1" stop-color="#53606e"/></linearGradient>',
           f'<rect x="{x0}" y="{TOP}" width="{INFO}" height="{hb}" fill="url(#hdr)"/>',
           f'<line x1="{x0}" y1="{TOP}" x2="{x0}" y2="{H}" stroke="{LINE}"/>',
           # стрелка назад и кнопка edit, как на скрине
           f'<path d="M{x0 + 22} {TOP + 16}l-7 7 7 7" fill="none" stroke="#fff" stroke-width="2" '
           f'stroke-linecap="round" stroke-linejoin="round"/>',
           f'<rect x="{W - 50}" y="{TOP + 10}" width="40" height="26" rx="5" fill="#ffffff" fill-opacity=".12"/>',
           text(W - 30, TOP + 27.5, "Edit", 13, "#ffffff", anchor="middle")]

    # подарки вокруг авы выскакивают по очереди с отскоком, один раз
    ay = TOP + 98
    out.append('<radialGradient id="fadeg"><stop offset=".5" stop-color="#fff"/><stop offset="1" stop-color="#000"/>'
               '</radialGradient><mask id="fade" maskContentUnits="objectBoundingBox">'
               '<rect width="1" height="1" fill="url(#fadeg)"/></mask>')
    css.append("@keyframes pop{0%{opacity:0;transform:scale(0) rotate(-25deg)}55%{opacity:1;transform:scale(1.3) rotate(8deg)}"
               "75%{transform:scale(.92) rotate(-3deg)}100%{opacity:1;transform:none}}")
    for i, (name, dx, dy, size, delay) in enumerate(FLOATS):
        mask = ' mask="url(#fade)"' if name.startswith("float") else ""
        out.append(f'<image href="{uri(TG / f"{name}.png")}" x="{cx + dx - size / 2:.1f}" y="{ay + dy - size / 2:.1f}" '
                   f'width="{size}" height="{size}" preserveAspectRatio="xMidYMid meet"{mask} '
                   f'{once(css, f"fl{i}", "pop", delay, 0.8)}/>')
    out.append(f'<clipPath id="av2"><circle cx="{cx}" cy="{ay}" r="54"/></clipPath>'
               f'<image href="{av}" x="{cx - 54}" y="{ay - 54}" width="108" height="108" clip-path="url(#av2)"/>')

    # имя со статусом, под ним рейтинг и online
    nw = width(NAME, 20) / 1.12
    nx = cx - (nw + 22) / 2
    out.append(text(nx, ay + 86, NAME, 20, "#ffffff", 600))
    out.append(f'<image href="{status}" x="{nx + nw + 4:.1f}" y="{ay + 68}" width="20" height="20" '
               f'{once(css, "st", "pop", 1.1, 0.8)}/>')
    out.append(f'<rect x="{cx - 36}" y="{ay + 96}" width="17" height="17" rx="4" fill="#e9edf0"/>'
               + text(cx - 27.5, ay + 108.5, "13", 10, "#53606e", 700, "middle"))
    out.append(text(cx - 13, ay + 109, "online", 14, "#c9d0d6", extra='class="online"'))
    out.append(text(cx - 13, ay + 109, "typing...", 14, "#c9d0d6", extra='class="typing"'))

    # плашки: что играет и баланс
    py = ay + 124
    song, artist = "paris hilton", " - Nettspend"
    mw = 22 + width(song, 12) + width(artist, 12) + 14
    bw = width("Balance:", 12) + width("1.30", 12) + 34
    px = cx - (mw + bw + 8) / 2
    pill = 'rx="13" fill="#ffffff" fill-opacity=".14"'
    out.append(f'<rect x="{px:.1f}" y="{py}" width="{mw:.1f}" height="26" {pill}/>'
               f'<path d="M{px + 11:.1f} {py + 17}v-9l7-2v9" fill="none" stroke="#fff" stroke-width="1.6"/>'
               f'<circle cx="{px + 9.5:.1f}" cy="{py + 17}" r="2.2" fill="#fff"/><circle cx="{px + 16.5:.1f}" cy="{py + 15}" '
               f'r="2.2" fill="#fff"/>'
               f'<text x="{px + 24:.1f}" y="{py + 17.5}" font-size="12" fill="#fff" font-weight="700">{escape(song)}'
               f'<tspan font-weight="400">{escape(artist)}</tspan></text>'
               f'<path d="M{px + mw - 12:.1f} {py + 9}l4 4-4 4" fill="none" stroke="#fff" stroke-width="1.6" '
               f'stroke-linecap="round"/>')
    bx = px + mw + 8
    out.append(f'<rect x="{bx:.1f}" y="{py}" width="{bw:.1f}" height="26" {pill}/>'
               + text(bx + 11, py + 17.5, "Balance:", 12, "#fff")
               + f'<path d="M{bx + 15 + width("Balance:", 12):.1f} {py + 8}h9l-4.5 10z" fill="#fff"/>'
               + text(bx + 28 + width("Balance:", 12), py + 17.5, "1.30", 12, "#fff", 700))

    # карточка био: время, сайт, каналы
    y = TOP + hb + 8
    out.append(f'<rect x="{x0 + 10}" y="{y}" width="{INFO - 20}" height="84" rx="10" fill="{P_CARD}"/>')
    out.append(f'<circle cx="{x0 + 34}" cy="{y + 24}" r="9" {icon}/><path d="M{x0 + 34} {y + 23}v6M{x0 + 34} {y + 19}v.5" {icon}/>')
    out.append(f'<text x="{x0 + 60}" y="{y + 27}" font-size="14" fill="{P_TEXT}">17:11 | '
               f'<tspan fill="{LINK}" text-decoration="underline">https://noir.rip</tspan> |</text>')
    out.append(f'<text x="{x0 + 60}" y="{y + 47}" font-size="14" fill="{P_TEXT}"><tspan fill="{LINK}">@mgsbackstage'
               f'</tspan> | <tspan fill="{LINK}">@LumenXApp</tspan></text>')
    out.append(text(x0 + 60, y + 68, "Bio", 12, P_MUTED))

    # карточка юзернейма с qr
    y += 92
    out.append(f'<rect x="{x0 + 10}" y="{y}" width="{INFO - 20}" height="58" rx="10" fill="{P_CARD}"/>')
    out.append(text(x0 + 34, y + 30, "@", 19, P_MUTED, 600, "middle"))
    out.append(text(x0 + 60, y + 25, "fragmet", 15, P_TEXT))
    out.append(text(x0 + 60, y + 44, "also @spieling", 12, P_MUTED))
    qx, qy = W - 42, y + 21
    out.append(f'<path d="M{qx} {qy}h6v6h-6zM{qx + 10} {qy}h6v6h-6zM{qx} {qy + 10}h6v6h-6zM{qx + 10} {qy + 10}h2v2h-2z'
               f'M{qx + 14} {qy + 14}h2v2h-2z" fill="none" stroke="{BLUE}" stroke-width="1.5"/>')

    # вкладки и закреплённые подарки
    y += 70
    tabs = [("Posts", False), ("Gifts", True), ("Archived Stories", False)]
    tws = [width(t, 13) + 22 for t, _ in tabs]
    tws[1] += 46  # за «Gifts» три маленьких подарка
    tx = cx - (sum(tws) + 8) / 2
    out.append(f'<rect x="{tx:.1f}" y="{y}" width="{sum(tws) + 8:.1f}" height="28" rx="14" fill="{P_CARD}"/>')
    tx += 4
    for (label, active), tw in zip(tabs, tws):
        if active:
            out.append(f'<rect x="{tx:.1f}" y="{y + 3}" width="{tw:.1f}" height="22" rx="11" fill="{P_TAB}"/>')
            lx = tx + 11
            out.append(text(lx, y + 18.5, label, 13, P_TEXT, 600))
            ix = lx + width(label, 13) / 1.12 + 4
            for name, mask in (("cut-flower", ""), ("float-bath", ' mask="url(#fade)"'), ("cut-icicle", "")):
                out.append(f'<image href="{uri(TG / f"{name}.png")}" x="{ix:.1f}" y="{y + 6}" width="16" height="16"{mask}/>')
                ix += 15
        else:
            out.append(text(tx + tw / 2, y + 18.5, label, 13, P_MUTED, 400, "middle"))
        tx += tw
    y += 38
    gw = (INFO - 20 - 12) / 3
    gh = gw * 108 / 141
    # закреплённые подарки: выпрыгивают и по ним один раз проходит блик
    css.append("@keyframes tile{0%{opacity:0;transform:translateY(14px) scale(.85)}60%{opacity:1;transform:scale(1.05)}"
               "100%{opacity:1;transform:none}}")
    css.append(f"@keyframes shine{{0%{{transform:translateX(-{gw * 1.6:.0f}px)}}100%{{transform:translateX({gw * 1.6:.0f}px)}}}}")
    out.append('<linearGradient id="shineg" x1="0" y1="0" x2="1" y2=".5"><stop offset=".3" stop-color="#fff" stop-opacity="0"/>'
               '<stop offset=".5" stop-color="#fff" stop-opacity=".55"/><stop offset=".7" stop-color="#fff" stop-opacity="0"/>'
               '</linearGradient>')
    for i, name in enumerate(PINNED):
        gx = x0 + 10 + i * (gw + 6)
        out.append(f'<clipPath id="gift{i}"><rect x="{gx:.1f}" y="{y}" width="{gw:.1f}" height="{gh:.1f}" rx="8"/></clipPath>'
                   f'<g {once(css, f"tl{i}", "tile", 1.3 + i * 0.2, 0.6)}><g clip-path="url(#gift{i})">'
                   f'<image href="{uri(TG / f"gift-{name}.png")}" x="{gx:.1f}" y="{y}" width="{gw:.1f}" height="{gh:.1f}" '
                   f'preserveAspectRatio="none"/>'
                   f'<rect x="{gx:.1f}" y="{y}" width="{gw:.1f}" height="{gh:.1f}" fill="url(#shineg)" '
                   f'{once(css, f"sh{i}", "shine", 2.0 + i * 0.25, 1.0)}/></g></g>')
    return "".join(out)


def main() -> None:
    (ASSETS / "profile.svg").write_text(telegram(), encoding="utf-8")


if __name__ == "__main__":
    main()
