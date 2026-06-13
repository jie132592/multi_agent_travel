# 方案汇总智能体
import json

from state_def import TravelPlanState
from utils.logger import logger
from llm.llm_client import llm_invoke

async def summary_node(state: TravelPlanState) -> dict:
    logger.info("[汇总智能体]生成最终旅行方案")
    tips = ''
    if state['status'] == 'over_budget':
        tips = "温馨提示：本次规划总费用已超出您的预算，建议适当调整行程或选择性价比更高的方案。"

    prompt = f"""
请整合所有信息，生成一份正式的、详细的旅行方案。
{tips}
出行地方：{state['destination']}
出行时间：{state['start_date']}~{state['end_date']}
出行人数：{state['num_travelers']}
用户预算：{state['budget']}

【航班推荐】
{json.dumps(state['flight_recommendations'], ensure_ascii=False, indent=2)}
【酒店推荐】
{json.dumps(state['hotel_recommendations'], ensure_ascii=False, indent=2)}
【游玩推荐】
{json.dumps(state['activity_recommendations'], ensure_ascii=False, indent=2)}
【费用明细】
{json.dumps(state['budget_breakdown'], ensure_ascii=False, indent=2)}

要求：结构清晰、内容完整、语义通畅。
"""
    content = await llm_invoke(prompt)
    state['status'] = 'success'
    return {
        'final_plan': content,
        'status': state['status'],
    }