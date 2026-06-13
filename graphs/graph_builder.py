from langgraph.constants import START, END
from langgraph.graph import StateGraph

from agents.activity_agent import activity_agent
from agents.budget_agent import budget_calc_node
from agents.hotel_agent import hotel_agent
from agents.summary_agent import summary_node
from state_def import TravelPlanState
from agents.flight_agent import flight_agent

# 调用子图
async def call_flight_agent(state: TravelPlanState) -> dict:
    sub_state = {
        # 旅行目的地
        'destination': state['destination'],
        # 出行开始日期
        'start_date': state['start_date'],
        # 出行结束日期
        'end_date': ['end_date'],
        # 出行人数
        'num_travelers': ['num_travelers'],
        # 航班基础信息查询结果列表
        'search_results': [],
        # 航班最终推荐结果列表
        'recommendations': []
    }
    res = await flight_agent.ainvoke(sub_state)
    return {"flight_recommendations": res['recommendations']}

async def call_hotel_agent(state: TravelPlanState) -> dict:
    sub_state = {
        # 旅行目的地
        'destination': state['destination'],
        # 出行开始日期
        'start_date': state['start_date'],
        # 出行结束日期
        'end_date': ['end_date'],
        # 出行人数
        'num_travelers': ['num_travelers'],
        # 酒店基础信息查询结果列表
        'search_results': [],
        # 酒店最终推荐结果列表
        'recommendations': []
    }
    res = await hotel_agent.ainvoke(sub_state)
    return {"flight_recommendations": res['recommendations']}

async def call_activity_agent(state: TravelPlanState) -> dict:
    sub_state = {
        # 旅行目的地
        'destination': state['destination'],
        # 出行开始日期
        'start_date': state['start_date'],
        # 出行结束日期
        'end_date': ['end_date'],
        # 出行人数
        'num_travelers': ['num_travelers'],
        # 游玩基础信息查询结果列表
        'search_results': [],
        # 游玩最终推荐结果列表
        'recommendations': []
    }
    res = await activity_agent.ainvoke(sub_state)
    return {"flight_recommendations": res['recommendations']}

def build_main_graph():
    """并行执行三大智能体+预算+方案汇总"""
    graph = StateGraph(TravelPlanState)
    graph.add_node("call_flight_agent", call_flight_agent)
    graph.add_node("call_hotel_agent", call_hotel_agent)
    graph.add_node("call_activity_agent", call_activity_agent)
    graph.add_node("budget_calc_node", budget_calc_node)
    graph.add_node("summary_node", summary_node)

    # 并行启动
    graph.add_edge(START, "call_flight_agent")
    graph.add_edge(START, "call_hotel_agent")
    graph.add_edge(START, "call_activity_agent")
    # 全部进入预算
    graph.add_edge("call_flight_agent", "budget_calc_node")
    graph.add_edge("call_hotel_agent", "budget_calc_node")
    graph.add_edge("call_activity_agent", "budget_calc_node")
    # 最终方案汇总
    graph.add_edge("budget_calc_node", "summary_node")
    graph.add_edge("summary_node", END)
    return graph.compile()

# 全局主图实例
main_graph = build_main_graph()