import os
import json
from typing import AsyncGenerator, Dict, Any
from langchain_community.vectorstores import FAISS
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnablePassthrough

FAISS_DB_DIR = os.getenv("FAISS_DB_DIR", "./faiss_indexes")
embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")

# Using ChatOpenAI. If a local model via Ollama is preferred, it can easily swap here
# e.g., ChatOllama(model="llama3")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "dummy") 

llm = ChatOpenAI(
    model="gpt-3.5-turbo", 
    streaming=True, 
    api_key=OPENAI_API_KEY,
    # If using local ollama proxy, set base_url
)

prompt_template = ChatPromptTemplate.from_messages([
    ("system", "You are an Enterprise AI Customer Support Agent. Answer the user's question accurately based ONLY on the provided context. If the answer is not in the context, say you don't know and do not hallucinate.\n\nContext:\n{context}"),
    ("human", "{question}")
])

def format_docs(docs):
    return "\n\n".join(doc.page_content for doc in docs)

async def generate_chat_response(user_id: int, question: str) -> AsyncGenerator[str, None]:
    """
    Executes the RAG pipeline and yields streamed tokens.
    """
    user_index_path = os.path.join(FAISS_DB_DIR, f"user_{user_id}")
    
    # Check if user has an index
    if not os.path.exists(user_index_path):
        yield json.dumps({"token": "I don't have any knowledge base documents indexed yet. Please upload some documents first."})
        return

    vectorstore = FAISS.load_local(user_index_path, embeddings, allow_dangerous_deserialization=True)
    retriever = vectorstore.as_retriever(search_kwargs={"k": 3})

    # Retrieve documents
    docs = retriever.invoke(question)
    
    citations = [{"document_id": doc.metadata.get("document_id")} for doc in docs]
    
    # Send citations as the first chunk
    yield json.dumps({"citations": citations}) + "\n"

    # Build the RAG chain
    chain = (
        {"context": lambda x: format_docs(docs), "question": RunnablePassthrough()}
        | prompt_template
        | llm
        | StrOutputParser()
    )

    try:
        # Stream the response
        async for chunk in chain.astream(question):
            yield json.dumps({"token": chunk}) + "\n"
    except Exception as e:
        # Fallback if OpenAI API key is invalid/missing during dev
        print("RAG Error:", e)
        yield json.dumps({"token": "\n\n[System: Model error or missing API key. But RAG retrieved contexts successfully.]"}) + "\n"
