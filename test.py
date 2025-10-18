import langchain
from langchain_openai import ChatOpenAI
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Create LLM object with GPT-4o mini
llm = ChatOpenAI(
    model="gpt-4o-mini",
    temperature=0.7,
    max_tokens=1000
)

print(f"LangChain version: {langchain.__version__}")
print(f"LLM model: {llm.model_name}")
print("LLM object created successfully!")