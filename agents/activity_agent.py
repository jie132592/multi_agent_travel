# 游玩智能体
from langgraph.constants import START, END
from langgraph.graph import StateGraph

from llm.llm_client import llm_invoke
from mcp_data.mcp_client import call_mcp_tool
from state_def import ActivityRecommendationState
from utils.logger import logger

async def activity_search_node(state: ActivityRecommendationState) -> dict:
    logger.info("[游玩智能体] 调用MCP查询景点")
    keywords = f"{state['destination']} 景点"
    map_res = await call_mcp_tool("maps_around_search", {"keywords": keywords})
    prompt = f"""结合地图查询结果：{map_res}，
生成{state['destination']}热门景点、游玩活动、特色美食、每项包含时长与参考价格。
"""
    content = await llm_invoke(prompt)
    return {"search_results": [{"raw_data": content}]}

async def hotel_commend_node(state: ActivityRecommendationState) -> dict:
    logger.info("[游玩智能体] 筛选游玩方案")
    raw_data = state["search_results"]
    prompt = f"""根据游玩信息，筛选3个经典活动/景点，说明时长与参考花费；
{raw_data}
"""
    content = await llm_invoke(prompt)
    recommendations = [{
        "activity_info": content,
        "reason": "智能推荐旅行方案"
    }]
    return {
        "recommendations": recommendations
    }

def build_activity_subgraph():
    graph = StateGraph(ActivityRecommendationState)
    graph.add_node("activity_search_node", activity_search_node)
    graph.add_node("hotel_commend_node", hotel_commend_node)

    graph.add_edge(START, "activity_search_node")
    graph.add_edge("activity_search_node", "hotel_commend_node")
    graph.add_edge("hotel_commend_node", END)
    return graph.compile()

activity_agent = build_activity_subgraph()