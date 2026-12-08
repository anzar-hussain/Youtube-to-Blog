from crewai import Agent, LLM

from config import DEFAULT_MODEL, OPENROUTER_BASE_URL, get_openrouter_key


def get_llm(model: str = DEFAULT_MODEL, api_key: str | None = None,
            temperature: float | None = None) -> LLM:
    """Return an LLM routed through OpenRouter."""
    kwargs = {"temperature": temperature} if temperature is not None else {}
    return LLM(
        model=model,
        base_url=OPENROUTER_BASE_URL,
        api_key=get_openrouter_key(api_key),
        **kwargs,
    )


def get_blog_researcher(llm: LLM, yt_tool, memory: bool = False,
                        embedder: dict | None = None) -> Agent:
    """Content researcher agent."""
    return Agent(
        role="Blog researcher who does the content research from youtube videos",
        goal="Get the relevant video transcription for the topic {topic} from the provided youtube channel",
        verbose=True,
        memory=memory,
        embedder=embedder if memory else None,
        backstory=(
            "Expert in understanding videos in AI, Data Science, Machine Learning "
            "and GenAI. Also capable of adding value and giving suggestions."
        ),
        tools=[yt_tool],
        allow_delegation=True,
        llm=llm,
    )


def get_blog_writer(llm: LLM, yt_tool, memory: bool = False,
                    embedder: dict | None = None) -> Agent:
    """Blog writer agent."""
    return Agent(
        role="Blog Writer",
        goal="Narrate compelling and engaging Tech stories about the video {topic} from YouTube Videos",
        verbose=True,
        memory=memory,
        embedder=embedder if memory else None,
        backstory=(
            "With a flair for simplifying complex topics you craft "
            "engaging narratives that captivate and educate, bringing new "
            "discoveries to light in an accessible manner."
        ),
        tools=[yt_tool],
        allow_delegation=False,
        llm=llm,
    )

