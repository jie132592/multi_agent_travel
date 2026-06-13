# 异步上下文管理器，用来实现lifespan生命周期
from contextlib import asynccontextmanager

import uvicorn
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import uuid

from config.settings import settings
from graphs.graph_builder import main_graph
from utils.logger import logger
from mcp_data.mcp_client import init_mcp

@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("服务启动，阻塞初始化MCP，连接成功后才接收接口请求")
    await init_mcp()
    logger.info("mcp服务启动完成，开始对外提供接口")
    yield
    # 可选：服务关闭时断开MCP连接
    global mcp_client
    if mcp_client:
        try:
            await mcp_client.close()
            logger.info("MCP连接已正常关闭")
        except:
            pass
class TravelRequest(BaseModel):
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

app = FastAPI(title="旅行规划多智能体", version="1.0.0", lifespan=lifespan)

@app.post("/api/travel_plan")
async def create_travel_plan(req: TravelRequest):
    """对外接口：生成旅行规划方案"""
    try:
        session_id = str(uuid.uuid4())
        logger.info(f"收到新请求，session_id:{session_id}， 目的地：{req.destination}")
        # 初始状态
        init_status = {
            "session_id": session_id,
            # 旅行目的地
            "destination": req.destination,
            # 出行开始日期
            "start_date": req.start_date,
            # 出行结束日期
            "end_date": req.end_date,
            # 出行人数
            "num_travelers": req.num_travelers,
            # 用户旅行总费用
            "budget": req.budget,

            # 航班智能体输出的结果列表
            "flight_recommendations": [],
            # 酒店智能体输出的结果列表
            "hotel_recommendations": [],
            # 旅游智能体输出的结果列表
            "activity_recommendations": [],
            # 费用明细，拆分航班、酒店、活动各项费用
            "budget_breakdown": {},

            # 最终整合完成的完整旅行方案文本
            "final_plan": '',
            # 本地行程核算的总花费
            "total_cost": 0.0,
            # 流程运行状态：running、success、failed
            "status": 'running'
        }
        # 执行多智能体
        res = await main_graph.ainvoke(init_status)

        return {
            "code": 200,
            "msg": "规划成功",
            "destination": res["destination"],
            "total_cost": res["total_cost"],
            "final_plan": res["final_plan"],
        }
    except Exception as e:
        logger.error(f"接口异常:{str(e)}")
        return HTTPException(status_code=500, detail="服务内部异常")

if __name__ == '__main__':
    uvicorn.run(app, host=settings.API_HOST, port=settings.API_PORT, reload=False)