from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from typing import List, Dict, Optional
import os

from agent import call_agent, apply_agent_action
from order import create_order, confirm_order, get_order, orders_db, OrderItem
from menu import MENU

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# 每个会话临时存储（生产环境应使用 Redis）
sessions: Dict[str, Dict] = {}

class ChatRequest(BaseModel):
    session_id: str
    message: str

class ChatResponse(BaseModel):
    reply: str
    order_summary: Optional[Dict] = None
    need_confirm: bool = False

@app.post("/api/chat")
async def chat(req: ChatRequest):
    session = sessions.get(req.session_id, {"order": {"items": [], "total_price": 0.0}})
    current_order = session["order"]
    
    # 调用 Agent
    agent_out = call_agent(req.message, current_order["items"])
    new_order, reply, need_confirm = apply_agent_action(agent_out, current_order)
    
    # 保存回会话
    session["order"] = new_order
    sessions[req.session_id] = session
    
    # 如果需要确认，则额外处理
    if need_confirm:
        # 创建正式订单
        order_id = create_order({
            "items": [OrderItem(**it) for it in new_order["items"]],
            "total_price": new_order["total_price"],
            "user_message": req.message
        })
        session["order_id"] = order_id
        reply += f" 订单已生成，订单号 #{order_id}，请确认支付（此处模拟）。"
    
    return ChatResponse(
        reply=reply,
        order_summary=new_order,
        need_confirm=need_confirm
    )

@app.post("/api/confirm/{order_id}")
async def confirm(order_id: int):
    if confirm_order(order_id):
        return {"status": "confirmed"}
    raise HTTPException(404, "订单不存在")

@app.get("/api/menu")
async def get_menu():
    return MENU

# 挂载前端静态文件（假设前端在 frontend 目录）
app.mount("/", StaticFiles(directory="../frontend", html=True), name="frontend")