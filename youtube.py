import re
from urllib.parse import urlparse, parse_qs

from youtube_transcript_api import YouTubeTranscriptApi
from youtube_transcript_api._errors import TranscriptsDisabled, NoTranscriptFound


def extract_video_id(url: str) -> str:
    url = url.strip()

    # youtu.be/<id>
    short = re.match(r"(?:https?://)?youtu\.be/([A-Za-z0-9_-]{11})", url)
    if short:
        return short.group(1)

    # youtube.com/watch?v=<id> or /shorts/<id> or /embed/<id> or /v/<id>
    parsed = urlparse(url if "://" in url else "https://" + url)
    if "youtube.com" in parsed.netloc:
        if parsed.path.startswith(("/shorts/", "/embed/", "/v/")):
            vid = parsed.path.split("/")[2]
            if re.match(r"^[A-Za-z0-9_-]{11}$", vid):
                return vid
        qs = parse_qs(parsed.query)
        if "v" in qs:
            return qs["v"][0]

    # bare 11-char video ID
    if re.match(r"^[A-Za-z0-9_-]{11}$", url):
        return url

    raise ValueError(f"Невірний YouTube URL: {url}")


def get_transcript(video_id: str) -> list[dict]:
    api = YouTubeTranscriptApi()
    try:
        # prefer Ukrainian, then English, then whatever is available
        transcript_list = api.list(video_id)
        for lang in ("uk", "en"):
            try:
                return transcript_list.find_transcript([lang]).fetch()
            except NoTranscriptFound:
                continue
        # fallback: first available (including auto-generated)
        return transcript_list.find_generated_transcript(
            [t.language_code for t in transcript_list]
        ).fetch()
    except TranscriptsDisabled:
        raise TranscriptsDisabled(video_id)


def format_plain(transcript: list[dict]) -> str:
    return " ".join(entry.text for entry in transcript)



def format_with_timestamps(transcript: list[dict]) -> str:
    lines = []
    for entry in transcript:
        total_seconds = int(entry.start)
        minutes, seconds = divmod(total_seconds, 60)
        lines.append(f"[{minutes:02d}:{seconds:02d}] {entry.text}")
    return "\n".join(lines)
