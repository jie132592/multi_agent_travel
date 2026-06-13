import os
from dotenv import load_dotenv

load_dotenv()

class Settings:
    # 大模型
    ZHIPU_BASE_URL: str = os.getenv("ZHIPU_BASE_URL")
    ZHIPU_API_KEY: str = os.getenv("ZHIPU_API_KEY")
    ZHIPU_MODEL: str = os.getenv("ZHIPU_MODEL")

    # MCP
    GAODE_MCP_URL: str = os.getenv("GAODE_MCP_URL")
    MCP_TIMEOUT: int = int(os.getenv("MCP_TIMEOUT", 30))
    MCP_RETRY_TIMES: int = 2 # 失败重试次数

    # API服务
    API_HOST: str = os.getenv("API_HOST", '127.0.0.1')
    API_PORT: int = os.getenv("API_PORT", 8000)

settings = Settings()