"""отдаёт картинку профиля для ридми с текущим московским временем в био и в сообщениях чата.
время стоит в <tspan class="ago-N">ЧЧ:ММ</tspan>, сюда подставляется «сейчас минус N минут».
картинку берёт из репы (assets/profile.svg на main) и перечитывает раз в 5 минут.
github показывает её через свой прокси camo; заголовки запрещают кэш, поэтому время свежее на каждом открытии.

стоит на vps 194.87.243.185: /opt/gh-profile/serve.py, юнит tools/gh-profile.service,
в nginx (sites-enabled/default) location = /gh/profile.svg проксирует сюда."""
import re
import threading
import time
import urllib.request
from datetime import datetime, timedelta, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

REPO = "amcntsh/amcntsh"
FILE = "assets/profile.svg"
PATH = "/gh/profile.svg"
MSK = timezone(timedelta(hours=3))
CLOCK = re.compile(rb'(<tspan class="ago-(\d+)">)\d\d:\d\d(</tspan>)')

svg = b""
sha = ""


def refresh() -> None:
    """raw.githubusercontent по ветке main отдаёт старую версию из кэша, поэтому
    узнаём последний коммит и качаем файл по нему; скачиваем, только если коммит новый"""
    global svg, sha
    try:
        req = urllib.request.Request(f"https://api.github.com/repos/{REPO}/commits/main",
                                     headers={"Accept": "application/vnd.github.sha"})
        head = urllib.request.urlopen(req, timeout=20).read().decode().strip()
        if head != sha:
            svg = urllib.request.urlopen(f"https://raw.githubusercontent.com/{REPO}/{head}/{FILE}", timeout=20).read()
            sha = head
    except OSError as e:
        print(f"fetch failed, keeping the old copy: {e}", flush=True)


def keep_fresh() -> None:
    while True:
        time.sleep(300)
        refresh()


class Handler(BaseHTTPRequestHandler):
    def do_GET(self) -> None:
        self.reply(body=True)

    def do_HEAD(self) -> None:
        self.reply(body=False)

    def reply(self, body: bool) -> None:
        if self.path.split("?")[0] != PATH or not svg:
            self.send_error(404 if svg else 503)
            return
        now = datetime.now(MSK)

        def stamp(m: re.Match) -> bytes:
            t = now - timedelta(minutes=int(m[2]))
            return m[1] + t.strftime("%H:%M").encode() + m[3]

        data = CLOCK.sub(stamp, svg)
        self.send_response(200)
        self.send_header("Content-Type", "image/svg+xml; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "max-age=0, no-cache, no-store, must-revalidate")
        self.end_headers()
        if body:
            self.wfile.write(data)

    def log_message(self, *args) -> None:
        pass


if __name__ == "__main__":
    refresh()
    threading.Thread(target=keep_fresh, daemon=True).start()
    ThreadingHTTPServer(("127.0.0.1", 8765), Handler).serve_forever()
