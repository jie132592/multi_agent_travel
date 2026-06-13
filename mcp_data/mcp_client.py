import asyncio

from config.settings import settings
from langchain_mcp_adapters.client import MultiServerMCPClient
from utils.logger import logger

# 全局变量
mcp_client = None
mcp_tools = []
_client_started = False

async def init_mcp():
    global mcp_client, mcp_tools, _client_started
    logger.info("===== 开始初始化MCP客户端 =====")
    try:
        mcp_configs = {}
        addr = settings.GAODE_MCP_URL
        logger.info(f"读取配置 GAODE_MCP_URL = {addr}")
        if addr and addr.strip():
            mcp_configs["gaode_map"] = {
                "url": addr.strip(),
                "transport": "sse",
                "timeout": settings.MCP_TIMEOUT
            }
            logger.info(f"已装配高德MCP配置")
        else:
            logger.warning("GAODE_MCP_URL配置为空，MCP跳过初始化")
            mcp_tools = []
            _client_started = False
            return

        # 0.1.0 标准写法，无需手动start_session、无需async with包裹整体client
        mcp_client = MultiServerMCPClient(mcp_configs)
        mcp_tools = await mcp_client.get_tools()
        _client_started = True

        logger.info(f"MCP初始化成功，加载工具数量: {len(mcp_tools)}")
        for tool in mcp_tools:
            logger.info(f"MCP可用工具名称: {tool.name}")

    except Exception as e:
        logger.error(f"【MCP初始化失败完整异常】{str(e)}", exc_info=True)
        mcp_tools = []
        _client_started = False

async def call_mcp_tool(tool_name: str, tool_args: dict) -> str:
    """MCP工具调用，支持重试，异常熔断"""
    global mcp_tools, _client_started
    if not _client_started or not mcp_tools:
        logger.error("MCP工具列表为空或连接未就绪，服务不可用")
        return "MCP服务不可用"

    target_tool = None
    for tool in mcp_tools:
        if tool.name == tool_name:
            target_tool = tool
            break
    if not target_tool:
        logger.warning(f"未找到MCP工具：{tool_name}")
        return f"未找到MCP工具：{tool_name}"

    retries = settings.MCP_RETRY_TIMES
    for i in range(retries + 1):
        try:
            logger.info(f"调用mcp工具{tool_name}，入参：{tool_args}， 第{i+1}次尝试")
            res = await target_tool.ainvoke(tool_args)
            return str(res)
        except Exception as e:
            logger.error(f"MCP调用失败 第{i+1}次：{str(e)}")
            if i == retries:
                return f"mcp工具{tool_name}调用多次失败"
            await asyncio.sleep(1)
    return "MCP调用异常"