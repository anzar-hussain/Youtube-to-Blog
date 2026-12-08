# YouTube to Blog

A Streamlit app that turns research from a YouTube channel into a Markdown blog post. Enter a channel handle and a topic; a research agent searches the channel's recent video transcripts, then a writing agent drafts a structured post based on the research.

## How it works

1. The app lists up to the configured number of recent videos from the channel using `yt-dlp`.
2. It fetches available transcripts, preferring English transcripts when available.
3. It indexes transcript text for semantic search using embeddings routed through OpenRouter.
4. A CrewAI research agent gathers relevant information for the requested topic, and a writing agent produces the post.
5. The generated Markdown is displayed in the app and can be downloaded.

Videos without accessible transcripts are skipped. The run needs at least one readable transcript to continue.

## Requirements

- Python 3.10 or newer
- Your own OpenRouter API key (the project does not include one)
- Internet access to reach OpenRouter and YouTube

## Get your own API key

Each person running this project needs an OpenRouter account and their own API key. Create an account and generate a key from the [OpenRouter keys page](https://openrouter.ai/keys). OpenRouter usage may be billable; check your account's limits and provider pricing before running the app.

Never share your key or commit it to GitHub. Store it locally in a `.env` file, which Git ignores, or enter it in the app sidebar when prompted. If a key is accidentally published, revoke it and create a replacement.

## Setup

Create and activate a virtual environment, then install the dependencies:

```bash
python -m venv .venv
```

On Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

On macOS or Linux:

```bash
source .venv/bin/activate
```

Install packages:

```bash
python -m pip install -r requirements.txt
```

Provide an OpenRouter API key in either of these ways:

- Add `OPENROUTER_API_KEY=your_key` to a `.env` file in the project directory, or
- Enter the key in the app's sidebar when it runs.

Keep your API key private; do not publish or commit it.

## Run

From the project directory, run:

```bash
python main.py
```

This launches the Streamlit app in your browser. You can also start it directly with:

```bash
python -m streamlit run app.py
```

Enter a YouTube channel handle (such as `@channelname`) and a topic, then select **Write blog post**. A full YouTube channel URL containing the handle is also accepted.

## Settings

The sidebar lets you configure:

- **Model** — OpenRouter chat model identifier. The default is `openrouter/openai/gpt-6-luna`.
- **Embedding model** — OpenRouter embedding model identifier. The default is `openai/text-embedding-3-large`.
- **Videos to index** — Number of the channel's latest videos to inspect (5–100; default 100).
- **Temperature** — Optional model setting; some reasoning models do not support custom temperatures.
- **Crew memory** — Optional context retention between agent tasks. Enabling memory also uses embeddings.

Indexing many videos may take longer and incur additional embedding usage. OpenRouter model and embedding usage may incur charges according to your account and provider settings.

## Project files

- `app.py` — Streamlit user interface and generation flow.
- `main.py` — Launches the Streamlit app.
- `agents.py` — Configures the research and writing agents and their language model.
- `tasks.py` — Defines the research and blog-writing tasks.
- `crew.py` — Builds and runs the sequential CrewAI workflow.
- `tools.py` — Lists channel videos, fetches transcripts, and builds the semantic-search index.
- `config.py` — OpenRouter and embedding configuration.
- `requirements.txt` — Python dependencies.

