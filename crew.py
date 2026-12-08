from crewai import Crew, Process

from agents import get_blog_researcher, get_blog_writer, get_llm
from config import get_embedder_config, get_openrouter_key
from tasks import get_research_task, get_write_task
from tools import DEFAULT_MAX_VIDEOS, get_yt_tool


def build_crew(channel_handle: str, api_key: str | None = None, llm=None,
               memory: bool = False, embedding_model: str | None = None,
               max_videos: int = DEFAULT_MAX_VIDEOS, on_progress=None) -> Crew:
    """Assemble the tech blog writing crew for one YouTube channel.

    Every model call (chat and embeddings) goes through OpenRouter.
    """
    api_key = get_openrouter_key(api_key)
    llm = llm or get_llm(api_key=api_key)
    embedder = get_embedder_config(api_key, embedding_model)

    yt_tool = get_yt_tool(channel_handle, api_key, embedding_model,
                          max_videos=max_videos, on_progress=on_progress)

    researcher = get_blog_researcher(llm, yt_tool, memory=memory, embedder=embedder)
    writer = get_blog_writer(llm, yt_tool, memory=memory, embedder=embedder)

    research_task = get_research_task(researcher, yt_tool)
    write_task = get_write_task(writer, yt_tool, research_task)

    crew_kwargs = {"embedder": embedder} if memory else {}

    return Crew(
        agents=[researcher, writer],
        tasks=[research_task, write_task],
        process=Process.sequential,
        memory=memory,
        cache=True,
        max_rpm=100,
        share_crew=True,
        **crew_kwargs,
    )


def run_crew(channel_handle: str, topic: str, api_key: str | None = None, llm=None,
             memory: bool = False, embedding_model: str | None = None,
             max_videos: int = DEFAULT_MAX_VIDEOS, on_progress=None) -> str:
    """Run the crew and return the blog post as markdown text."""
    crew = build_crew(channel_handle, api_key=api_key, llm=llm, memory=memory,
                      embedding_model=embedding_model, max_videos=max_videos,
                      on_progress=on_progress)
    if on_progress:
        on_progress("Agents are researching and writing...")
    result = crew.kickoff(inputs={"topic": topic})
    return result.raw
