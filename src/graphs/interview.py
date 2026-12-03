from langgraph.graph import StateGraph, START, END
# from IPython.display import Image, display

from src.schemas.interview import InterviewState
from src.nodes.interview import *
from src.config import memory, retry_with_backoff

interview_builder = StateGraph(InterviewState)

interview_builder.add_node(
    "generate_question", 
    generate_question,
    retry_policy=retry_with_backoff
)
interview_builder.add_node(
    "search_wikipedia", 
    search_wikipedia,
    retry_policy=retry_with_backoff
)
interview_builder.add_node(
    "search_web", 
    search_web,
    retry_policy=retry_with_backoff
)
interview_builder.add_node(
    "generate_answer", 
    generate_answer,
    retry_policy=retry_with_backoff
)
interview_builder.add_node(
    "answer_validation_check", 
    answer_validation_check,
    retry_policy=retry_with_backoff
)
interview_builder.add_node(
    "handle_validation_failure", 
    handle_validation_failure,
    retry_policy=retry_with_backoff
)
interview_builder.add_node("save_interview", save_interview)
interview_builder.add_node(
    "write_section", 
    write_section,
    retry_policy=retry_with_backoff
)

interview_builder.add_edge(START, "generate_question")
interview_builder.add_edge("generate_question", "search_wikipedia")
interview_builder.add_edge("generate_question", "search_web")
interview_builder.add_edge("search_wikipedia", "generate_answer")
interview_builder.add_edge("search_web", "generate_answer")
interview_builder.add_edge("generate_answer","answer_validation_check")
interview_builder.add_conditional_edges(
    "answer_validation_check", 
    generate_answer_or_check_continue_condition, 
    ["save_interview", "generate_question", "generate_answer", "handle_validation_failure"]
)
interview_builder.add_edge("save_interview", "write_section")
interview_builder.add_edge("write_section", END)
interview_builder.add_edge("handle_validation_failure", END)

interview_graph = interview_builder.compile(checkpointer=memory).with_config(run_name="Conduct Interviews")

# display(Image(interview_graph.get_graph().draw_mermaid_png()))