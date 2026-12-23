"""Which TikToks have captions, in which language, and whether TikTok hands their files over to this machine.

    pip install "yt-dlp[default,curl-cffi]" && python tests/measure.py [videos per account]

Reads the newest videos of the public accounts in accounts.txt with yt-dlp and prints one line a video. Only the captions
TikTok itself has are read: no video is downloaded and no account is needed."""

import json
import os
import sys
import time
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import yt_dlp
from yt_dlp.extractor.tiktok import TikTokIE as Theirs

QUIET = {"quiet": True, "no_warnings": True, "logger": None, "socket_timeout": 20}


class Silent:
    debug = info = warning = error = staticmethod(lambda _message: None)


class TikTokIE(Theirs):
    """yt-dlp's TikTok reader leaves out where a caption track came from. This one keeps it: ASR (TikTok heard it), LC (the
    creator wrote it) or MT (TikTok translated it)."""

    def _get_subtitles(self, aweme_detail, aweme_id, user_name):
        tracks = {}
        for track in ((aweme_detail or {}).get("video") or {}).get("subtitleInfos") or []:
            if track.get("Url"):
                tracks.setdefault(track.get("LanguageCodeName") or "?", []).append({
                    "url": track["Url"], "ext": "json" if track.get("Format") == "creator_caption" else "vtt",
                    "source": track.get("Source")})
        return tracks


def newest(account, videos):
    try:
        with yt_dlp.YoutubeDL({**QUIET, "logger": Silent(), "extract_flat": "in_playlist", "playlistend": videos}) as ydl:
            return [entry["url"] for entry in ydl.extract_info(f"https://www.tiktok.com/@{account}", download=False)["entries"]]
    except Exception:
        return []


def read(url):
    started = time.time()
    said = {"url": url, "seconds": None, "duration": None, "tracks": [], "words": 0, "error": None}
    try:
        with yt_dlp.YoutubeDL({**QUIET, "logger": Silent(), "writesubtitles": True}) as ydl:
            ydl.add_info_extractor(TikTokIE())
            video = ydl.extract_info(url, download=False, process=False)
            tracks = [(code, f) for code, files in (video.get("subtitles") or {}).items() for f in files]
            said.update(duration=video.get("duration"), tracks=[[code, f["source"]] for code, f in tracks])
            spoken = next((f for _, f in tracks if f["source"] == "ASR"), None) or next((f for _, f in tracks), None)
            if spoken:
                said["words"] = len(ydl.urlopen(spoken["url"]).read().decode("utf-8", "replace").split())
    except Exception as error:
        said["error"] = str(error).replace("\n", " ")[:120]
    said["seconds"] = round(time.time() - started, 1)
    return said


def main():
    videos = int(sys.argv[1]) if len(sys.argv) > 1 else 3
    lines = Path(__file__).with_name("accounts.txt").read_text().splitlines()
    accounts = [name for line in lines if not line.startswith("#") for name in line.split()]
    with ProcessPoolExecutor(int(os.environ.get("AT_ONCE", "8"))) as pool:
        links = [link for found in pool.map(newest, accounts, [videos] * len(accounts)) for link in found]
        results = list(pool.map(read, links))
    for r in results:
        print(r["url"], r["duration"], ",".join(f"{code}:{source}" for code, source in r["tracks"]) or "-", r["words"], r["error"] or "")
    came = [r for r in results if not r["error"]]
    captioned = [r for r in results if r["tracks"]]
    print(json.dumps({
        "accounts": len({r["url"].split("/")[3] for r in results}), "videos": len(results), "details_came": len([r for r in results if r["duration"] is not None]),
        "with_captions": len(captioned), "files_came": len([r for r in captioned if r["words"]]),
        "translation_listed_first": len([r for r in captioned if r["tracks"][0][1] == "MT" and any(s != "MT" for _, s in r["tracks"])]),
        "only_a_translation": len([r for r in captioned if all(s == "MT" for _, s in r["tracks"])]),
        "written_by_the_creator": len([r for r in captioned if any(s == "LC" for _, s in r["tracks"])]),
        "languages": Counter(code for r in captioned for code, source in r["tracks"] if source != "MT"),
        "median_seconds": sorted(r["seconds"] for r in results)[len(results) // 2] if results else None,
        "errors": Counter((r["error"] or "")[:60] for r in results if r["error"]),
    }, ensure_ascii=False))
    out = Path("results.json")
    out.write_text(json.dumps(results, ensure_ascii=False, indent=1))
    return 0 if came else 1


if __name__ == "__main__":
    sys.exit(main())
