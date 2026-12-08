from typing import Callable

from crewai_tools import RagTool
from crewai_tools.rag.data_types import DataType

from config import get_embedder_config

DEFAULT_MAX_VIDEOS = 100


def normalize_handle(channel_handle: str) -> str:
    """Accept '@name', 'name' or a full youtube.com/@name URL; return '@name'."""
    handle = channel_handle.strip().rstrip("/")
    if "youtube.com/" in handle:
        handle = handle.split("youtube.com/")[-1].split("/")[0]
    return handle if handle.startswith("@") else f"@{handle}"


def list_channel_videos(handle: str, max_videos: int) -> list[dict]:
    """List the channel's most recent videos (id + title) using yt-dlp."""
    from yt_dlp import YoutubeDL

    options = {
        "extract_flat": True,       # list only, don't resolve every video
        "playlistend": max_videos,
        "quiet": True,
        "no_warnings": True,
        "skip_download": True,
    }
    url = f"https://www.youtube.com/{handle}/videos"
    with YoutubeDL(options) as ydl:
        info = ydl.extract_info(url, download=False)

    def flatten(entries):
        for entry in entries or []:
            if not entry:
                continue
            if entry.get("entries"):
                yield from flatten(entry["entries"])
            elif entry.get("id"):
                yield entry

    videos = list(flatten(info.get("entries")))[:max_videos]
    return [
        {
            "id": v["id"],
            "title": v.get("title") or v["id"],
            "url": f"https://www.youtube.com/watch?v={v['id']}",
        }
        for v in videos
    ]


def fetch_transcript(video_id: str) -> str | None:
    """Return the full transcript text (English preferred), or None if unavailable."""
    from youtube_transcript_api import YouTubeTranscriptApi

    try:
        transcripts = YouTubeTranscriptApi().list(video_id)
        try:
            transcript = transcripts.find_transcript(["en","en-US","en-GB"])
        except Exception:
            try:
                transcript = transcripts.find_generated_transcript(["en"])
            except Exception:
                transcript = next(iter(transcripts))
        text = " ".join(s.text.strip() for s in transcript.fetch() if s.text.strip())
        return text or None
    except Exception:
        return None


def get_yt_tool(channel_handle: str, api_key: str | None = None,
                embedding_model: str | None = None,
                max_videos: int = DEFAULT_MAX_VIDEOS,
                on_progress: Callable[[str], None] | None = None):
    """Build a semantic-search tool over a YouTube channel's video transcripts.

    Videos are listed with yt-dlp, transcripts are fetched in full, and the
    text is embedded through OpenRouter with your OpenRouter key.
    """
    say = on_progress or (lambda message: None)
    handle = normalize_handle(channel_handle)

    say(f"Listing the latest {max_videos} videos from {handle}...")
    try:
        videos = list_channel_videos(handle, max_videos)
    except Exception as exc:
        raise ValueError(f"Could not list videos for {handle}: {exc}") from exc
    if not videos:
        raise ValueError(f"No videos found for {handle}. Check the channel handle.")

    tool = RagTool(
        name="Search YouTube channel videos",
        description=(
            f"Semantic search over the video transcripts of the YouTube channel "
            f"{handle}. Input a search query about the topic you need."
        ),
        config={"embedding_model": get_embedder_config(api_key, embedding_model)},
    )

    indexed = 0
    for i, video in enumerate(videos, 1):
        say(f"Reading transcript {i}/{len(videos)}: {video['title'][:60]}")
        transcript = fetch_transcript(video["id"])
        if not transcript:
            continue
        tool.add(
            f"YouTube video: {video['title']}\nURL: {video['url']}\n\n{transcript}",
            data_type=DataType.TEXT,
        )
        indexed += 1

    if indexed == 0:
        raise ValueError(
            f"Found {len(videos)} videos on {handle} but none had a readable transcript."
        )
    say(f"Indexed {indexed} video transcripts.")
    return tool