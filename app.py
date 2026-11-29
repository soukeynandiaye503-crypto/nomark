import re
import tempfile
import time
from collections import defaultdict, deque
from pathlib import Path
from urllib.parse import urlparse

from flask import Flask, Response, jsonify, request, send_from_directory
from yt_dlp import YoutubeDL
from yt_dlp.utils import DownloadError

app = Flask(__name__, static_folder="static")
ALLOWED = re.compile(r"(^|\.)tiktok\.com$")

LIMIT, WINDOW = 10, 3600  # 10 téléchargements par heure et par visiteur
hits = defaultdict(deque)


def rate_limited() -> bool:
    ip = (request.headers.get("X-Forwarded-For") or request.remote_addr or "").split(",")[0].strip()
    now = time.time()
    q = hits[ip]
    while q and now - q[0] > WINDOW:
        q.popleft()
    if len(q) >= LIMIT:
        return True
    q.append(now)
    return False


def is_tiktok(url: str) -> bool:
    try:
        p = urlparse(url)
        return p.scheme in ("http", "https") and bool(ALLOWED.search(p.hostname or ""))
    except ValueError:
        return False


@app.get("/")
def index():
    return send_from_directory("static", "index.html")


@app.get("/sw.js")
def service_worker():
    resp = send_from_directory("static", "sw.js", mimetype="application/javascript")
    resp.headers["Cache-Control"] = "no-cache"
    return resp


@app.post("/api/download")
def download():
    if rate_limited():
        return jsonify(error="Trop de téléchargements. Réessayez dans une heure."), 429
    url = ((request.get_json(silent=True) or {}).get("url") or "").strip()
    if not is_tiktok(url):
        return jsonify(error="Ce lien n'est pas un lien TikTok valide."), 400

    with tempfile.TemporaryDirectory() as tmp:
        opts = {
            "outtmpl": f"{tmp}/video.%(ext)s",
            "format": "best[ext=mp4]/best",  # yt-dlp ranks the watermarked copy last
            "quiet": True,
            "noplaylist": True,
            "max_filesize": 200 * 1024 * 1024,
        }
        try:
            with YoutubeDL(opts) as ydl:
                ydl.extract_info(url, download=True)
            file = next(Path(tmp).glob("video.*"))
            data = file.read_bytes()
        except (DownloadError, StopIteration):
            return jsonify(error="Impossible de récupérer cette vidéo. Vérifiez que le lien est public."), 422

    return Response(
        data,
        mimetype="video/mp4",
        headers={"Content-Disposition": 'attachment; filename="tiktok.mp4"'},
    )


if __name__ == "__main__":
    app.run(debug=True, port=5000)
