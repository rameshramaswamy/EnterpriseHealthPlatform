from langchain_openai import ChatOpenAI
from backend.services.llm_agent.app.config import settings

def get_chat_model():
    """
    Returns the configured LLM.
    In Enterprise, this would handle Azure deployments or Local LLMs (Llama 3).
    """
    # If no API key is set, we can return a fake/mock for testing logic flow
    if settings.OPENAI_API_KEY == "sk-placeholder-key":
        from langchain_community.chat_models import FakeListChatModel
        return FakeListChatModel(responses=["I am a simulated AI response based on your health data."])

    return ChatOpenAI(
        model="gpt-4-turbo",
        temperature=0.3, # Low temp for medical accuracy
        api_key=settings.OPENAI_API_KEY
    )