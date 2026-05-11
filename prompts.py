LANG_NAMES = {
    "uk": "Ukrainian",
    "en": "English",
}


def _lang_name(lang: str) -> str:
    return LANG_NAMES.get(lang.lower(), lang)


def short_summary_prompt(text: str, lang: str) -> str:
    language = _lang_name(lang)
    return (
        f"Write a concise 3–5 sentence summary of the following YouTube video transcript. "
        f"Output in {language} only.\n\n"
        f"TRANSCRIPT:\n{text}"
    )


def chapters_prompt(text: str, lang: str) -> str:
    language = _lang_name(lang)
    return (
        f"Generate YouTube-style chapter markers for the following transcript. "
        f"Format: one chapter per line as '00:00 Title', starting from 00:00. "
        f"Chapter titles in {language} only. Output the chapter list only.\n\n"
        f"TRANSCRIPT:\n{text}"
    )


def qa_prompt(text: str, lang: str, count: int) -> str:
    language = _lang_name(lang)
    return (
        f"Generate exactly {count} question-and-answer pairs from the following YouTube video transcript. "
        f"Format:\n1. Q: ...\n   A: ...\n"
        f"Output in {language} only.\n\n"
        f"TRANSCRIPT:\n{text}"
    )
