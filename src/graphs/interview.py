from langgraph.graph import StateGraph, START, END
# from IPython.display import Image, display
from langgraph.types import RetryPolicy
from groq import RateLimitError

from src.schemas.interview import InterviewState
from src.nodes.interview import generate_question, search_wikipedia, search_web, generate_answer, save_interview, write_section, continue_interview
from src.config import memory

interview_builder = StateGraph(InterviewState)

interview_builder.add_node("generate_question", generate_question)
interview_builder.add_node("search_wikipedia", search_wikipedia)
interview_builder.add_node("search_web", search_web)
interview_builder.add_node(
    "generate_answer", 
    generate_answer,
    retry_policy=RetryPolicy(
        initial_interval=5,
        backoff_factor=2,
        max_interval=60,
        max_attempts=5,
        jitter=True,
        retry_on=(RateLimitError,)
    )
)
interview_builder.add_node("save_interview", save_interview)
interview_builder.add_node(
    "write_section", 
    write_section,
    retry_policy=RetryPolicy(
        initial_interval=5,
        backoff_factor=2,
        max_interval=60,
        max_attempts=5,
        jitter=True,
        retry_on=(RateLimitError,)
    )
)

interview_builder.add_edge(START, "generate_question")
interview_builder.add_edge("generate_question", "search_wikipedia")
interview_builder.add_edge("generate_question", "search_web")
interview_builder.add_edge("search_wikipedia", "generate_answer")
interview_builder.add_edge("search_web", "generate_answer")
interview_builder.add_conditional_edges("generate_answer", continue_interview, ["save_interview", "generate_question"])
interview_builder.add_edge("save_interview", "write_section")
interview_builder.add_edge("write_section", END)

interview_graph = interview_builder.compile(checkpointer=memory).with_config(run_name="Conduct Interviews")

# display(Image(interview_graph.get_graph().draw_mermaid_png()))