from langgraph.graph import MessagesState
from typing import Annotated
import operator
from pydantic import BaseModel, Field

from src.schemas.analysts import Analyst

class InterviewState(MessagesState):
    analyst: Analyst
    context: Annotated[list[str], operator.add]
    interview: str
    max_num_turns: int
    sections: list

    is_valid: bool
    feedback: str
    reprompts: int
    max_reprompts: int
    question: str
    previous_answer: str

class SearchQuery(BaseModel):
    search_query: str = Field(
        description="Search query that will be used to get context for answering analyst questions"
    )