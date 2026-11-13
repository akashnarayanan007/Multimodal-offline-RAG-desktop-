import sys
import os

from backend import config
from langchain_ollama import OllamaLLM
from langchain_core.prompts import PromptTemplate

PROMPT_TEMPLATE = """You are a helpful assistant. Use the following context to answer the question.
If you don't know the answer based on the context, just say you don't know. Do not make up an answer.

Context:
{context}

Question:
{question}

Answer:"""

print("Initializing local LLM...")
llm = OllamaLLM(
    model="gemma4:e4b",
    base_url=config.OLLAMA_BASE_URL,
    num_ctx=4096,
    keep_alive=-1,
    temperature=0.7
)

prompt = PromptTemplate(
    template=PROMPT_TEMPLATE,
    input_variables=["context", "question"]
)

formatted_prompt = prompt.format(context="", question="list all the names from the .jpg file")

print("Prompt sent:")
print(formatted_prompt)
print("----")
print("Response:")

try:
    for chunk in llm.stream(formatted_prompt):
        print(chunk, end="", flush=True)
except Exception as e:
    print(f"\n[Model Error]: {e}")
print("\n----")
