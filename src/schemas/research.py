from typing_extensions import TypedDict
from typing import Annotated
import operator

from src.schemas.analysts import Analyst

class ResearchGraphState(TypedDict):
    topic: str
    max_analysts: int
    analysts: list[Analyst]
    human_analyst_feedback: str
    sections: Annotated[list[str], operator.add]
    introduction: str
    conclusion: str
    content: str
    final_report: str