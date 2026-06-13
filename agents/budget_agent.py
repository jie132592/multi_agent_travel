# 预算内智能体
import json

from llm.llm_client import llm_invoke
from state_def import TravelPlanState
from utils.logger import logger

async def budget_calc_node(state: TravelPlanState) -> dict:
    logger.info("[预算智能体] 开始核算费用")
    prompt = f"""
根据以下旅行项目、估算总花费、严格只输出JSON，不要多余文字：
航班信息：{state['flight_recommendations']}
酒店信息：{state['hotel_recommendations']}
旅行信息：{state['activity_recommendations']}
出行人数：{state['num_travelers']}

格式：
{{
    "flight_cost": 数字,
    "hotel_cost": 数字,
    "activity_cost": 数字,
    "total_cost": 数字
}}
"""
    content = await llm_invoke(prompt)
    try:
        budget_data = json.loads(content)
        total = budget_data.get('total_cost', 0)
    except Exception as e:
        logger.error(e)
        budget_data = {"flight_cost": 0, "hotel_cost": 0, "activity_cost": 0, "total_cost": 0}
        total = 0

    # 判断是否超预算
    if total > state['budget']:
        logger.warning(f"总费用：{total} 超出用户预算 {state['budget']}")
        state['status'] = 'over_budget'
    else:
        state['status'] = 'normal'

    return {
        "budget_breakdown": budget_data,
        "total_cost": total,
        "status": state['status'],
    }