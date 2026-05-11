from fastmcp import FastMCP

from llm import client
from prompts import chapters_prompt, qa_prompt, short_summary_prompt
from youtube import (
    TranscriptsDisabled,
    NoTranscriptFound,
    extract_video_id,
    format_plain,
    format_with_timestamps,
    get_transcript,
)

mcp = FastMCP("youtube-mcp")


def _fetch(url: str, timestamped: bool = False) -> tuple[str, str | None]:
    try:
        video_id = extract_video_id(url)
        transcript = get_transcript(video_id)
        text = format_with_timestamps(transcript) if timestamped else format_plain(transcript)
        return text, None
    except ValueError as e:
        return "", f"Невірний URL / Invalid YouTube URL: {e}"
    except TranscriptsDisabled:
        return "", "Субтитри вимкнені для цього відео / Transcripts disabled for this video"
    except NoTranscriptFound:
        return "", "Транскрипт не знайдено / No transcript found for this video"
    except Exception as e:
        return "", f"Помилка отримання транскрипту / Transcript fetch error: {e}"


# ── Tools ──────────────────────────────────────────────────────────────────

@mcp.tool()
def get_short_summary(url: str, lang: str = "uk") -> str:
    """Generate a concise 3–5 sentence summary of a YouTube video.

    Args:
        url:  YouTube video URL or bare video ID.
        lang: Output language — 'uk' for Ukrainian (default), 'en' for English.
    """
    text, error = _fetch(url)
    if error:
        return error
    try:
        return client.generate(short_summary_prompt(text, lang))
    except Exception as e:
        return f"LLM API error: {e}"


@mcp.tool()
def generate_chapters(url: str, lang: str = "uk") -> str:
    """Generate YouTube-style chapter markers (00:00 Title) for a video.

    Args:
        url:  YouTube video URL or bare video ID.
        lang: Language for chapter titles — 'uk' for Ukrainian (default), 'en' for English.
    """
    text, error = _fetch(url, timestamped=True)
    if error:
        return error
    try:
        return client.generate(chapters_prompt(text, lang))
    except Exception as e:
        return f"LLM API error: {e}"


@mcp.tool()
def generate_qa(url: str, lang: str = "uk", count: int = 5) -> str:
    """Generate Q&A pairs as a study guide for a YouTube video.

    Args:
        url:   YouTube video URL or bare video ID.
        lang:  Output language — 'uk' for Ukrainian (default), 'en' for English.
        count: Number of Q&A pairs to generate (default 5).
    """
    text, error = _fetch(url)
    if error:
        return error
    try:
        return client.generate(qa_prompt(text, lang, count))
    except Exception as e:
        return f"LLM API error: {e}"


# ── Resources ─────────────────────────────────────────────────────────────

@mcp.resource("youtube://transcript/{video_id}")
def transcript_plain(video_id: str) -> str:
    """Raw transcript text for a YouTube video."""
    transcript = get_transcript(video_id)
    return format_plain(transcript)


@mcp.resource("youtube://transcript/{video_id}/timestamped")
def transcript_timestamped(video_id: str) -> str:
    """Transcript with [MM:SS] timestamp markers for a YouTube video."""
    transcript = get_transcript(video_id)
    return format_with_timestamps(transcript)


# ── Prompts ───────────────────────────────────────────────────────────────

@mcp.prompt()
def summarize_video(url: str, lang: str = "uk") -> str:
    """Prompt to summarize a YouTube video."""
    lang_name = "Ukrainian" if lang == "uk" else "English"
    return f"Summarize this YouTube video in {lang_name}. Use the get_short_summary tool with url='{url}' and lang='{lang}'."


@mcp.prompt()
def create_study_guide(url: str, lang: str = "uk", count: int = 5) -> str:
    """Prompt to create a Q&A study guide from a YouTube video."""
    lang_name = "Ukrainian" if lang == "uk" else "English"
    return (
        f"Create a study guide in {lang_name} from this YouTube video. "
        f"Use the generate_qa tool with url='{url}', lang='{lang}', count={count}."
    )


if __name__ == "__main__":
    mcp.run()
