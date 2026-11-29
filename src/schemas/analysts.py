from pydantic import BaseModel, Field
from typing_extensions import TypedDict

class Analyst(BaseModel):
    affiliation: str = Field(
        description="Primary affiliation of the analyst"
    )

    name: str = Field(
        description="Name of the analyst."
    )

    role: str = Field(
        description="Role of the analyst with regards to the topic at hand."
    )

    description: str = Field(
        description="Description of the analyst's focus, concerns and motives."
    )

    @property
    def persona(self):
        return f"Name: {self.name}\nRole: {self.role}\nAffiliation: {self.affiliation}\nDescription: {self.description}"

class Perspectives(BaseModel):
    analysts: list[Analyst] = Field(
        description="List of analysts with their roles and affiliations."
    )

class GenerateAnalystsState(TypedDict):
    topic: str
    human_analyst_feedback: str
    max_analysts: int
    analysts: list[Analyst]