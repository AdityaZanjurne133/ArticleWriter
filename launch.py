from src.graphs.research import research_graph
from src.utils import format_final_markdown

def launch_research_graph(topic: str):
    max_analysts = 2
    research_topic = topic
    research_config = {"configurable": {"thread_id": "1"}}

    count=1
    for chunk in research_graph.stream({"topic": research_topic, "max_analysts": max_analysts}, config=research_config, stream_mode="values"):
        print(f"\nChunk {count}:", chunk)
        
        curr_state = research_graph.get_state(config=research_config)
        print(f"Next state: {curr_state.next}\n")
        
        count += 1

    final_state = research_graph.get_state(research_config)
    report = final_state.values.get('final_report')

    # print(report)

    return format_final_markdown(report)