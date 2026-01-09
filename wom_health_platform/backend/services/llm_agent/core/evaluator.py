from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI
from backend.services.llm_agent.app.config import settings

# A smaller, cheaper model for checking logic (e.g., GPT-3.5 or Haiku)
judge_llm = ChatOpenAI(
    model="gpt-3.5-turbo", 
    temperature=0,
    api_key=settings.OPENAI_API_KEY
)

EVAL_PROMPT = ChatPromptTemplate.from_messages([
    ("system", "You are a compliance officer. Score the following answer based on the context provided."),
    ("human", """
    Context: {context}
    
    Question: {question}
    
    Answer: {answer}
    
    Task:
    1. Does the answer contradict the context?
    2. Does the answer contain medical claims not present in the context?
    
    Output JSON: {{ "hallucination": boolean, "reason": "string" }}
    """)
])

async def evaluate_faithfulness(question: str, context: str, answer: str):
    """
    Runs an automated audit on the response.
    """
    try:
        chain = EVAL_PROMPT | judge_llm
        result = await chain.ainvoke({
            "context": context,
            "question": question,
            "answer": answer
        })
        
        # Log this result to your MLOps platform (Arize / LangSmith)
        print(f"🕵️ Audit Result: {result.content}")
        return result.content
        
    except Exception as e:
        print(f"Eval Failed: {e}")