from langchain_core.messages import SystemMessage, HumanMessage, AIMessage
from langchain_tavily import TavilySearch
import wikipediaapi
from langchain_core.documents import Document
from langchain_core.messages import get_buffer_string
import re

from src.schemas.interview import InterviewState, SearchQuery
from src.prompts.interview import question_asking_intructions, generate_answer_instructions, generate_search_query_instructions, section_writer_instructions
from src.config import llm_20b, llm_120b, llm_google
from src.utils import log_llm_usage

tavily_search = TavilySearch(max_results=3)

def generate_question(state: InterviewState):
    """Node to ask questions in the interview"""
    analyst = state['analyst']
    sys_msg = question_asking_intructions.format(goals=analyst.persona)

    response = llm_20b.invoke([SystemMessage(content=sys_msg)] + state["messages"])

    log_llm_usage(response=response, node_name="generate_question")

    return {"messages": [response]}

def search_wikipedia(state: InterviewState):
    """Node to search wikipedia and get context related to the topic."""

    structured_llm = llm_google.with_structured_output(SearchQuery, method="json_schema")
    response = structured_llm.invoke(input=[SystemMessage(content=generate_search_query_instructions)] + state["messages"])
    topic = response.search_query
    
    wiki_user_agent = "WikipediaAPI (example@example.com)"

    def find_sections(text: str):
        pattern = r"Section:\s*\*?(.+?)\s*\(\d+\)"

        matches = re.findall(pattern, text)

        return matches

    # Get wikipedia page
    wiki_wiki = wikipediaapi.Wikipedia(user_agent=wiki_user_agent, language='en')
    page_py = wiki_wiki.page(topic)

    if page_py.exists():
        documents = []
        for section in page_py.sections:
            section_str = str(section)

            doc = Document(
                page_content=section_str,
                metadata={
                    "source": page_py.fullurl,
                    "title": page_py.title,
                    "topics": find_sections(text=section_str)
                }
            )

            documents.append(doc)
    else:
        documents = []

    # Format
    formatted_search_docs = "\n\n---\n\n".join(
        [
            f'<Document source="{doc.metadata["source"]}" title="{doc.metadata.get("title", "")}"/>\n{doc.page_content}\n</Document>'
            for doc in documents
        ]
    )

    return {"context": [formatted_search_docs]}

def search_web(state: InterviewState):
    """Node to search the web and get context related to the topic."""

    structured_llm = llm_google.with_structured_output(SearchQuery, method="json_schema")
    response = structured_llm.invoke(input=[SystemMessage(content=generate_search_query_instructions)] + state["messages"])
    topic = response.search_query

    response = tavily_search.invoke({"query": topic})
    results = response.get("results", response)

    # Format
    formatted_search_docs = "\n\n---\n\n".join(
        [
            f'<Document source="{doc["url"]}" title="{doc["title"]}"/>\n{doc["content"]}\n</Document>'
            for doc in results
        ]
    )

    return {"context": [formatted_search_docs]}

def generate_answer(state: InterviewState):
    """
    Node to generate answer of the analyst's question given the context from web and wikipedia and the conversation history.
    """
    analyst = state["analyst"]
    context = state["context"]
    messages = state["messages"]

    sys_msg = SystemMessage(content=generate_answer_instructions.format(analyst=analyst.persona, context=context))

    response = llm_120b.invoke(input=[sys_msg] + messages[-1:])
    response.name = "expert"

    log_llm_usage(response=response, node_name="generate_answer")

    return {"messages": [response]}

def save_interview(state: InterviewState):
    """Node to create transcript of the interview till now"""

    transcript = get_buffer_string(state["messages"])

    return {"interview": transcript}

def continue_interview(state: InterviewState, name: str = "expert"):
    """Function will help decide whether interview should be continued"""

    messages = state["messages"]
    max_num_turns = state.get("max_num_turns",2)

    entity_messages = [m for m in messages if isinstance(m, AIMessage) and m.name == name]

    print("Num of messages and max turns:", len(entity_messages), max_num_turns)

    if len(entity_messages) >= max_num_turns:
        return "save_interview"

    if len(messages) >= 2 and "Thank you so much for your help" in messages[-2].content:
        return "save_interview"
    return "generate_question"

def write_section(state: InterviewState):
    """Node to write a section of the report"""

    sys_msg = section_writer_instructions.format(focus=state["analyst"].description)
    hooman_msg = f"Use this information as source to write the section: {state["interview"]}"

    response = llm_120b.invoke(input=[SystemMessage(content=sys_msg)] + [HumanMessage(content=hooman_msg)])

    log_llm_usage(response=response, node_name="write_section")

    return {"sections": [response.content]}