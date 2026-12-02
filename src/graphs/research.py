from langgraph.graph import StateGraph, START, END
# from IPython.display import Image, display
from langgraph.types import RetryPolicy
from groq import RateLimitError

from src.schemas.research import ResearchGraphState
from src.graphs.analysts import create_analysts_graph
from src.graphs.interview import interview_graph
from src.nodes.research import write_report, write_introduction, write_conclusion, finalize_report, initiate_parallel_interviews
from src.config import memory

builder = StateGraph(ResearchGraphState)

# interview_graph = interview_builder.compile(checkpointer=memory)

# builder.add_node("create_analysts", create_analysts)
# builder.add_node("human_feedback", human_analyst_feedback)
builder.add_node("create_analysts", create_analysts_graph)
builder.add_node("interview_graph", interview_graph)
builder.add_node(
    "write_report", 
    write_report,
    retry_policy=RetryPolicy(
        initial_interval=5,
        backoff_factor=2,
        max_interval=60,
        max_attempts=5,
        jitter=True,
        retry_on=(RateLimitError,)
    )
)
builder.add_node("write_introduction", write_introduction)
builder.add_node("write_conclusion", write_conclusion)
builder.add_node("finalize_report", finalize_report)

# builder.add_edge(START, "create_analysts")
# builder.add_edge("create_analysts", "human_feedback")
builder.add_edge(START, "create_analysts")
# builder.add_conditional_edges("human_feedback", initiate_parallel_interviews, ["create_analysts", "interview_graph"])
builder.add_conditional_edges("create_analysts", initiate_parallel_interviews, ["create_analysts", "interview_graph"])
builder.add_edge("interview_graph", "write_report")
builder.add_edge("interview_graph", "write_introduction")
builder.add_edge("interview_graph", "write_conclusion")
builder.add_edge("write_report", "finalize_report")
builder.add_edge("write_introduction", "finalize_report")
builder.add_edge("write_conclusion", "finalize_report")
builder.add_edge("finalize_report", END)

research_graph = builder.compile(
    checkpointer=memory
    # ,interrupt_before=['human_feedback']
)
# display(Image(research_graph.get_graph(xray=1).draw_mermaid_png()))