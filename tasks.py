from crewai import Agent, Task


def get_research_task(agent: Agent, yt_tool) -> Task:
    return Task(
        description=(
            "Identify the video about {topic} on the channel. "
            "Search the channel's content for it and collect the key points, "
            "explanations, examples and conclusions the video covers."
        ),
        expected_output=(
            "A detailed research report on the {topic} video: main ideas, "
            "supporting details, examples and notable takeaways."
        ),
        tools=[yt_tool],
        agent=agent,
    )


def get_write_task(agent: Agent, yt_tool, research_task: Task) -> Task:
    return Task(
        description=(
            "Write an engaging blog post about {topic}, based on the research "
            "from the channel's video. Explain complex ideas simply and keep a "
            "clear structure with a title, introduction, body sections and conclusion."
        ),
        expected_output=(
            "A well-structured blog post on {topic} in markdown format, "
            "ready to publish."
        ),
        tools=[yt_tool],
        agent=agent,
        context=[research_task],
        async_execution=False,
    )
