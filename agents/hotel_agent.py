# 酒店智能体
from langgraph.constants import START, END
from langgraph.graph import StateGraph

from llm.llm_client import llm_invoke
from state_def import HotelRecommendationState
from utils.logger import logger


async def hotel_search_node(state: HotelRecommendationState) -> dict:
    """酒店子图状态"""
    logger.info("[酒店智能体] 生成酒店基础信息")
    prompt = (
        f"生成：{state['destination']} 入住{state['start_date']}、退房{state['end_date']}的2家酒店，"
        "包含名称、星级、每晚价格、配套设施。"
    )
    content = await llm_invoke(prompt)
    return {"search_results": content}

async def hotel_commend_node(state: HotelRecommendationState) -> dict:
    logger.info("[酒店智能体] 分析并生成推荐")
    raw_data = state["search_results"]
    prompt = f"""根据酒店信息，推荐合适住宿并说明理由：
{raw_data}
"""
    content = await llm_invoke(prompt)
    recommendations = [{
        "recommendation_info": content,
        "reason": "智能推荐酒店方案"
    }]
    return {"recommendations": recommendations}

def build_hotel_subgraph():
    graph = StateGraph(HotelRecommendationState)
    graph.add_node("hotel_search_node", hotel_search_node)
    graph.add_node("hotel_commend_node", hotel_commend_node)

    graph.add_edge(START, "hotel_search_node")
    graph.add_edge("hotel_search_node", "hotel_commend_node")
    graph.add_edge("hotel_commend_node", END)
    return graph.compile()

hotel_agent = build_hotel_subgraph()