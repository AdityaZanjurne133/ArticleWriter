from langgraph.graph import StateGraph, START, END
# from IPython.display import Image, display

from src.schemas.analysts import GenerateAnalystsState
from src.nodes.analysts import create_analysts, human_analyst_feedback, should_continue_to_create
from src.config import memory

builder = StateGraph(GenerateAnalystsState)

builder.add_node("create_analysts", create_analysts)
builder.add_node("human_feedback", human_analyst_feedback)

builder.add_edge(START, "create_analysts")
builder.add_edge("create_analysts", "human_feedback")
builder.add_conditional_edges("human_feedback", should_continue_to_create, ["create_analysts", END])

create_analysts_graph = builder.compile(
    checkpointer=memory
    # , interrupt_before=["human_feedback"]
)

# display(Image(create_analysts_graph.get_graph(xray=1).draw_mermaid_png()))