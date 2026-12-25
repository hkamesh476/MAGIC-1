"""Song trick server: serves the phone page and turns spoken words into a song."""
import re
from functools import lru_cache
from itertools import chain, zip_longest

from flask import Flask, jsonify, request
from ytmusicapi import YTMusic

START_AT = 60  # seconds into the song, so it seems to have been playing all along

# Vercel serves public/ itself; Flask serves it when run on a PC.
app = Flask(__name__, static_folder="public", static_url_path="")


@lru_cache(maxsize=1)
def music():
    return YTMusic()


# "um, my favorite song is Yellow by Coldplay" -> "Yellow by Coldplay"
LEAD_IN = re.compile(
    r"^.*\b(?:favou?rite song(?: of all time| ever)?(?: is|'s| would be| has to be)"
    r"|(?:the|my) song(?: is|'s| was)|i (?:wrote|picked|chose)(?: down)?)\s+",
    re.I,
)
FILLER = re.compile(r"^(?:(?:um+|uh+|er+)[\s,]+)+", re.I)


def clean(text):
    text = text.strip()
    short = FILLER.sub("", LEAD_IN.sub("", text)).strip(" .,!?")
    return short or text


def start_time(seconds):
    if seconds and seconds < START_AT + 60:
        return seconds // 3
    return START_AT


@app.get("/")
def index():
    return app.send_static_file("index.html")


@app.get("/api/find")
def find():
    query = clean(request.args.get("q", "")[:200])
    if not query:
        return jsonify(error="Nothing heard"), 400
    try:
        yt = music()
        songs = yt.search(query, filter="songs", limit=5)[:4]
        videos = yt.search(query, filter="videos", limit=5)[:4]
    except Exception:
        app.logger.exception("YouTube Music search failed")
        return jsonify(error="Search failed"), 502
    # Alternate the two lists: some audio tracks refuse to play inside other
    # sites, and the matching music video is then the best next try.
    matches, seen = [], set()
    for r in chain.from_iterable(zip_longest(songs, videos)):
        if not r or not r.get("videoId") or r["videoId"] in seen:
            continue
        seen.add(r["videoId"])
        matches.append(
            {
                "id": r["videoId"],
                "title": r["title"],
                "artist": ", ".join(a["name"] for a in r.get("artists") or []),
                "start": start_time(r.get("duration_seconds")),
            }
        )
    return jsonify(query=query, matches=matches)


@app.post("/api/log")
def log():
    print("PAGE:", ascii(request.get_data(as_text=True)[:200]), flush=True)
    return "", 204


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=8790, threaded=True)
