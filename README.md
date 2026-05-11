# YouTube MCP Server

MCP server that fetches YouTube transcripts and generates summaries, chapters, and study guides using free LLMs via OpenRouter.

Built with [FastMCP](https://github.com/prefecthq/fastmcp) · Python 3.11+

---

## Tools

| Tool | Description | Parameters |
|------|-------------|------------|
| `get_short_summary` | 3–5 sentence summary of a video | `url`, `lang="uk"` |
| `generate_chapters` | YouTube-style chapter markers (`00:00 Title`) | `url`, `lang="uk"` |
| `generate_qa` | Q&A study guide from video content | `url`, `lang="uk"`, `count=5` |

All tools accept any YouTube URL format (`youtube.com/watch`, `youtu.be`, `/shorts`, bare video ID) and default to **Ukrainian** output (`lang="uk"`). Pass `lang="en"` for English.

## Resources

| URI | Description |
|-----|-------------|
| `youtube://transcript/{video_id}` | Plain transcript text |
| `youtube://transcript/{video_id}/timestamped` | Transcript with `[MM:SS]` markers |

Resources appear under **Resource Templates** in the MCP Inspector.

## Prompts

| Prompt | Description |
|--------|-------------|
| `summarize_video` | Pre-filled prompt to summarize a video |
| `create_study_guide` | Pre-filled prompt to generate a Q&A guide |

---

## Setup

**1. Clone and install dependencies**
```bash
git clone <repo-url>
cd Youtube-MCP-VR
uv sync
```

**2. Get a free API key**

Sign up at [openrouter.ai](https://openrouter.ai) → Keys → Create key.
Free models require no billing.

**3. Configure environment**
```bash
cp .env.example .env
# edit .env and add your key
```

`.env`:
```
OPENROUTER_API_KEY=your_key_here
OPENROUTER_MODELS=google/gemma-4-31b-it:free,meta-llama/llama-3.3-70b-instruct:free,mistralai/mistral-7b-instruct:free
```

Models are tried in order — if the first fails, the next is used automatically. Browse free models at [openrouter.ai/models?q=free](https://openrouter.ai/models?q=free).

---

## Running

**Development (MCP Inspector):**
```bash
uv run fastmcp dev inspector server.py
```

**Standalone:**
```bash
uv run python server.py
```

**Claude Desktop** — add to `~/Library/Application Support/Claude/claude_desktop_config.json`:
```json
{
  "mcpServers": {
    "youtube-mcp": {
      "command": "uv",
      "args": ["run", "python", "/absolute/path/to/server.py"]
    }
  }
}
```

---

## Project Structure

```
server.py       MCP app — tools, resources, prompts
youtube.py      URL parsing, transcript fetching and formatting
llm.py          OpenRouter client with model fallback
prompts.py      Prompt templates (Ukrainian / English)
```
