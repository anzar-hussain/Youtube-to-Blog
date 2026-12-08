import traceback

import streamlit as st
from dotenv import load_dotenv

from agents import get_llm
from config import DEFAULT_EMBEDDING_MODEL, DEFAULT_MODEL, get_openrouter_key
from crew import run_crew
from tools import DEFAULT_MAX_VIDEOS

load_dotenv()

st.set_page_config(page_title="YouTube to Blog", page_icon="✍️", layout="centered")

st.markdown(
    """
    <style>
      .block-container { max-width: 780px; padding-top: 2.5rem; }
      h1 { letter-spacing: -0.02em; }
    </style>
    """,
    unsafe_allow_html=True,
)

# ---------- Sidebar: model settings ----------
with st.sidebar:
    st.header("Model settings")
    api_key = st.text_input(
        "OpenRouter API key",
        type="password",
        help="Leave blank to use OPENROUTER_API_KEY from your .env file.",
    )
    model = st.text_input(
        "Model",
        value=DEFAULT_MODEL,
        help="Format: openrouter/<provider>/<model>",
    )
    embedding_model = st.text_input(
        "Embedding model",
        value=DEFAULT_EMBEDDING_MODEL,
        help="Used to index channel transcripts. Runs through OpenRouter with the same key.",
    )
    max_videos = st.slider(
        "Videos to index", 5, 100, DEFAULT_MAX_VIDEOS, 5,
        help="Latest videos from the channel whose transcripts are searched. "
             "More videos means a slower start and more embedding cost.",
    )
    set_temp = st.checkbox("Set temperature", value=False,
                           help="Some reasoning models reject custom temperatures.")
    temperature = st.slider("Temperature", 0.0, 1.0, 0.7, 0.05) if set_temp else None
    memory = st.checkbox(
        "Enable crew memory",
        value=False,
        help="Stores context between tasks. Embeddings go through OpenRouter.",
    )

# ---------- Main: inputs ----------
st.title("YouTube to blog post")
st.write("Pick a channel and a topic. The agents search the channel's videos and write the post.")

channel = st.text_input("YouTube channel handle", placeholder="@channeltag",
                        help="Use the channel's @handle, not its display name.")
topic = st.text_input("Topic", placeholder="Topic of interest")

generate = st.button("Write blog post", type="primary", use_container_width=True)

# ---------- Run ----------
if generate:
    if not channel.strip() or not topic.strip():
        st.error("Enter both a channel handle and a topic.")
    else:
        try:
            key = get_openrouter_key(api_key)
            llm = get_llm(model=model.strip(), api_key=key, temperature=temperature)
            with st.status("Starting...", expanded=False) as status:
                post = run_crew(
                    channel.strip(), topic.strip(), api_key=key, llm=llm,
                    memory=memory, embedding_model=embedding_model,
                    max_videos=max_videos,
                    on_progress=lambda message: status.update(label=message),
                )
                status.update(label="Blog post ready", state="complete")
            st.session_state["post"] = post
            st.session_state["post_topic"] = topic.strip()
        except Exception as exc:
            st.error(f"The run failed: {exc}")
            with st.expander("Error details"):
                st.code(traceback.format_exc())

# ---------- Output ----------
if "post" in st.session_state:
    st.divider()
    st.markdown(st.session_state["post"])
    file_name = st.session_state["post_topic"].lower().replace(" ", "-") + ".md"
    st.download_button("Download as Markdown", st.session_state["post"],
                       file_name=file_name, mime="text/markdown")