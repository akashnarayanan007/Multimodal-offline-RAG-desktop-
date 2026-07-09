import sys
from langchain_ollama import OllamaLLM
from langchain_core.prompts import PromptTemplate
from database import get_vector_store
import config

# Create prompt template
PROMPT_TEMPLATE = """You are a helpful assistant. Use the following context to answer the question.
If you don't know the answer based on the context, just say you don't know. Do not make up an answer.

Context:
{context}

Question:
{question}

Answer:"""

def main():
    print("Initializing Offline Multimodal RAG CLI...")
    
    try:
        vector_store = get_vector_store()
    except Exception as e:
        print(f"Could not connect to local vector database: {e}")
        sys.exit(1)
        
    print("Initializing local LLM...")
    try:
        llm = OllamaLLM(
            model=config.OLLAMA_LLM_MODEL,
            base_url=config.OLLAMA_BASE_URL,
            num_ctx=4096,
            keep_alive=-1,
            temperature=0.7
        )
    except Exception as e:
        print(f"Could not initialize local model: {e}")
        sys.exit(1)
    
    prompt = PromptTemplate(
        template=PROMPT_TEMPLATE,
        input_variables=["context", "question"]
    )
    
    print("\n--- System Ready ---")
    print("Type 'exit' or 'quit' to stop.\n")
    
    while True:
        try:
            user_input = input("User> ")
            if user_input.strip().lower() in ['exit', 'quit']:
                break
            if not user_input.strip():
                continue
            
            # Retrieve relevant documents
            # k=5 is a sensible default for the number of chunks to retrieve
            print("\n[Retrieving context...]")
            try:
                docs = vector_store.similarity_search(user_input, k=5)
                context_text = "\n\n".join([doc.page_content for doc in docs])
            except Exception as e:
                print(f"Error retrieving documents from local database: {e}\n")
                continue
            
            # Format the prompt
            formatted_prompt = prompt.format(context=context_text, question=user_input)
            
            print("Assistant> ", end="", flush=True)
            # Stream the response
            try:
                for chunk in llm.stream(formatted_prompt):
                    print(chunk, end="", flush=True)
            except Exception as e:
                print(f"\n[Model Error]: {e}")
            
            print("\n")
            
        except KeyboardInterrupt:
            print("\nExiting...")
            break
        except Exception as e:
            print(f"\nAn error occurred: {e}")

if __name__ == "__main__":
    main()
