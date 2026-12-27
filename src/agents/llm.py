from langchain_openai import ChatOpenAI
from config.setting import settings

def get_llm():
    return ChatOpenAI(
        base_url=f"{settings.AZURE_OPENAI_ENDPOINT}/openai/v1/",
        api_key=settings.AZURE_OPENAI_API_KEY.get_secret_value(),
        model=settings.AZURE_OPENAI_DEPLOYMENT,
    )
