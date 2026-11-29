
import os
from dotenv import load_dotenv

from langchain_groq import ChatGroq
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.checkpoint.memory import MemorySaver

# Load environment variables
load_dotenv()

# Validate and load API keys
TAVILY_API_KEY = os.getenv("TAVILY_API_KEY")
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")

# Initialize LLMs
llm_20b = ChatGroq(
    model="openai/gpt-oss-20b"
)

llm_120b = ChatGroq(
    model="openai/gpt-oss-120b"
)

llm_google = ChatGoogleGenerativeAI(
    model="gemini-3.1-flash-lite",
    temperature=0
)

# Initialize memory
memory = MemorySaver()
