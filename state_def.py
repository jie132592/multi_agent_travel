from operator import add
from typing import TypedDict, Annotated


# 主流程全局状态
class TravelPlanState(TypedDict):
    # 会话id
    session_id: str
    # 旅行目的地
    destination: str
    #出行开始日期
    start_date: str
    # 出行结束日期
    end_date: str
    # 出行人数
    num_travelers: int
    # 用户旅行总费用
    budget: float

    # 航班智能体输出的结果列表
    flight_recommendations: Annotated[list, add]
    # 酒店智能体输出的结果列表
    hotel_recommendations: Annotated[list, add]
    # 旅游智能体输出的结果列表
    activity_recommendations: Annotated[list, add]
    #费用明细，拆分航班、酒店、活动各项费用
    budget_breakdown: dict

    # 最终整合完成的完整旅行方案文本
    final_plan: str
    # 本地行程核算的总花费
    total_cost: float
    # 流程运行状态：running、success、failed
    status: str

# =================航班子图状态===================
class FlightSearchState(TypedDict):
    # 旅行目的地
    destination: str
    # 出行开始日期
    start_date: str
    # 出行结束日期
    end_date: str
    # 出行人数
    num_travelers: int
    # 航班基础信息查询结果列表
    search_results: list
    # 航班最终推荐结果列表
    recommendations: list

# ================酒店子图状态===================
class HotelRecommendationState(TypedDict):
    # 旅行目的地
    destination: str
    # 出行开始日期
    start_date: str
    end_date: str
    num_travelers: int
    search_results: list
    recommendations: list

# ==================活动子图状态===================
class ActivityRecommendationState(TypedDict):
    destination: str
    start_date: str
    end_date: str
    num_travelers: int
    search_results: list
    recommendations: list
