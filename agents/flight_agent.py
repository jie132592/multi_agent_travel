# 航班智能体子图
from langgraph.constants import START, END

from llm.llm_client import llm_invoke
from state_def import FlightSearchState
from langgraph.graph import StateGraph
from utils.logger import logger


async def flight_search_node(state: FlightSearchState) -> dict:
    logger.info("[航班智能体] 生成航班基础信息")
    # 拼接提示词，告知大模型需要生成的内容要求
    prompt = (
        f"生成前往{state['destination']}, {state['start_date']}出发的2组航班信息，"
        "包含航空公司、起降时间、单人单价。"
    )
    # 异步调用大模型，返回文本内容
    content = await llm_invoke(prompt)
    # 将倒叙结果封装到字典，更新到状态的查询结果字段
    return {"search_results": [{"raw_data": content}]}

async def flight_recommend_node(state: FlightSearchState) -> dict:
    logger.info("[航班智能体] 分析并生成推荐")
    # 从状态中提取上一步生成的航班原始数据
    raw_data = state["search_results"]
    # 拼接提示词，让大模型基于已有的航班信息做推荐并说明理由
    prompt = f"""基于以下航班信息，给出推荐方案与理由：
{raw_data}
"""
    # 异步调用大模型，获取推荐内容
    content = await llm_invoke(prompt)
    recommendations = [{
        "flight_info": content,
        "reason": "智能推荐航班方案"
    }]
    # 将推荐结果更新到对应字典
    return {"recommendations": recommendations}

# 构建航班专属子图
def build_flight_subgraph():
    graph = StateGraph(FlightSearchState)
    graph.add_node("flight_search_node", flight_search_node)
    graph.add_node("flight_recommend_node", flight_recommend_node)

    graph.add_edge(START, "flight_search_node")
    graph.add_edge("flight_search_node", "flight_recommend_node")
    graph.add_edge("flight_recommend_node", END)
    return graph.compile()

# 生成航班智能体子图实例
flight_agent = build_flight_subgraph()