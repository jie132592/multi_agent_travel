from langchain.chat_models import init_chat_model
from config.settings import settings
from utils.logger import logger

# 全局单例大模型
llm = init_chat_model(
    model=settings.ZHIPU_MODEL,
    model_provider="openai",
    base_url=settings.ZHIPU_BASE_URL,
    api_key=settings.ZHIPU_API_KEY,
)

async def llm_invoke(prompt: str) -> str:
    """大模型统一调用入口，增加日志与异常捕获"""
    try:
        logger.info("调用大模型推理")
        resp = await llm.ainvoke(prompt)
        return resp.content
    except Exception as e:
        logger.error(f"大模型调用异常：{str(e)}")
        return "大模型服务异常，生成内容失败"