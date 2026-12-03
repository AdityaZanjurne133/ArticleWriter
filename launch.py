import traceback

from src.graphs.research import research_graph
from src.utils import format_final_markdown, logs_file_path, ValidationError

def launch_research_graph(topic: str):
    max_analysts = 2
    research_topic = topic
    research_config = {"configurable": {"thread_id": "1"}}

    # Overwrite the logs file to avoid accumulation
    open(logs_file_path, "w").close()

    try:
        count=1
        for chunk in research_graph.stream({"topic": research_topic, "max_analysts": max_analysts}, config=research_config, stream_mode="values"):
            # print(f"\nChunk {count}:", chunk)
            
            curr_state = research_graph.get_state(config=research_config)
            print(f"Next state: {curr_state.next}\n")
            
            count += 1

        final_state = research_graph.get_state(research_config)
        report = final_state.values.get('final_report')

        # print(report)

        with open("input.md", "w", encoding="utf-8") as f:
            f.write(report)

        return report
    
    except Exception as e:
        error_traceback = traceback.format_exc()
        print(error_traceback)

        return None