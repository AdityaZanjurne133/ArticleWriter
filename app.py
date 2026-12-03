
import streamlit as st
import re

# Import your research assistant backend
from launch import launch_research_graph
from src.utils import format_final_markdown

st.set_page_config(
    page_title="Research Assistant",
    page_icon="🔬",
    layout="wide",
    initial_sidebar_state="expanded"
)

# -------------------------
# Page styling
# -------------------------

st.markdown("""
<style>
    .block-container {
        max-width: 1000px;
        padding-top: 2rem;
    }

    [data-testid="stChatMessage"] {
        padding: 1rem;
        border-radius: 12px;
    }

    .article-container {
        line-height: 1.8;
    }
</style>
""", unsafe_allow_html=True)


# -------------------------
# Session state
# -------------------------

if "messages" not in st.session_state:
    st.session_state.messages = [
        {
            "role": "assistant",
            "content": (
                "Hello! What topic would you like me to research? "
                "I'll explore relevant web sources and synthesize "
                "the findings into a detailed article."
            )
        }
    ]


# -------------------------
# Sidebar
# -------------------------

with st.sidebar:
    st.title("🔬 Research Assistant")

    st.caption("AI-powered research and article generation")

    if st.button("＋ New Research", use_container_width=True):
        st.session_state.messages = [
            {
                "role": "assistant",
                "content": "What topic would you like me to research?"
            }
        ]
        st.rerun()

    st.divider()

    st.markdown("### About")
    st.caption(
        "Enter a research topic and the assistant will "
        "research web sources and generate a comprehensive article."
    )


# -------------------------
# Main chat interface
# -------------------------

st.title("Research Assistant")
st.caption("Explore topics. Discover insights. Generate articles.")

# Display conversation history
for message in st.session_state.messages:

    with st.chat_message(message["role"]):

        st.markdown(message["content"])

        # Display sources if available
        if message.get("sources"):
            with st.expander("View research sources"):
                for source in message["sources"]:
                    st.markdown(
                        f"- [{source['title']}]({source['url']})"
                    )


# -------------------------
# Research execution
# -------------------------

def run_research(topic: str):
    """
    Execute your research assistant backend.

    Replace this function with your LangGraph invocation.
    """

    article = launch_research_graph(topic)

    return article

    raise NotImplementedError(
        "Connect your research assistant backend here."
    )

# -------------------------
# Render article with list of sources
# -------------------------
import streamlit as st
import re

def render_article(article: str):
    mapped_pieces, mapped_sources = format_final_markdown(article=article)
    for i, piece in mapped_pieces.items():
        st.markdown(mapped_pieces[i])

        if mapped_sources.get(i, None) is not None:
            with st.expander(label="View paragraph sources"):
                st.markdown("\n".join(f"- {url}" for url in mapped_sources[i].split('\n') if len(url) > 0))

# -------------------------
# User input
# -------------------------

if prompt := st.chat_input("Enter a research topic..."):

    # Display user message
    st.session_state.messages.append({
        "role": "user",
        "content": prompt
    })

    with st.chat_message("user"):
        st.markdown(prompt)

    # Generate research article
    with st.chat_message("assistant"):

        try:
            with st.status(
                "Researching your topic...",
                expanded=True
            ) as status:

                st.write("🔎 Searching relevant web sources...")

                result = run_research(prompt)

                status.update(
                    label="Research completed!",
                    state="complete",
                    expanded=False
                )

            # with open("input.md", "r", encoding="utf-8") as f:
            #     result = f.read()

            if result is None:
                error_message = "Something went wrong during article generation.\nPlease try after sometime."
                st.error(error_message)
                st.session_state.messages.append({
                    "role": "assistant",
                    "content": error_message
                })
            else:
                article = result

                render_article(article=article)

                # Save assistant response
                st.session_state.messages.append({
                    "role": "assistant",
                    "content": article,
                    # "sources": sources
                })

        except Exception as e:

            error_message = f"An error occurred: {str(e)}"

            st.error(error_message)

            st.session_state.messages.append({
                "role": "assistant",
                "content": error_message
            })
