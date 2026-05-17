import os
import json
from openai import OpenAI
from menu import MENU, get_item_by_name, find_best_combo
from typing import Dict, Any

# 初始化 OpenAI 客户端
client = OpenAI(
    api_key=os.getenv("OPENAI_API_KEY", "your-key-here"),
    # 如果使用其他兼容接口（如 localAI），可设置 base_url
    # base_url="http://localhost:8080/v1"
)

SYSTEM_PROMPT = """你是一个快餐店点餐助手 Agent。你的任务是将用户的自然语言请求转换为结构化的订单。
你会收到用户消息和当前已有订单（可能为空）。请输出一个 JSON 对象，包含以下字段：
{
  "action": "add_items" | "remove_items" | "modify_quantity" | "recommend" | "confirm_order" | "ask_clarify",
  "items": [{"name": "香辣鸡腿堡", "quantity": 1, "special": "少辣"}],
  "recommendation": "根据当前订单建议添加的菜品或套餐（如果 action=recommend）",
  "reply": "给用户的自然语言回复"
}

注意：
- 菜单项名称严格参考：经典牛肉汉堡、香辣鸡腿堡、薯条、可乐、冰淇淋、鸡块（4块）
- 支持辣度、冰量等特殊要求（保存在 special 字段）
- 如果用户要求套餐（如“来个套餐”），请自动分解成具体菜品并计算折扣（折扣规则后处理）
- 如果信息不足（例如没说要哪个汉堡），action 设为 "ask_clarify" 并让 reply 询问用户
- 如果用户表达确认（如“就这些”“下单”），action 设为 "confirm_order"
- 实时推荐：当订单总价超过 30 元且未包含甜品时，可推荐加 3 元换购冰淇淋（具体在 recommendation 字段给出自然语言）
"""

def call_agent(user_message: str, current_order_items: list) -> Dict[str, Any]:
    """调用大模型 Agent 解析用户意图"""
    # 构建当前订单的简单描述
    order_desc = "无"
    if current_order_items:
        order_desc = ", ".join([f"{it['name']} x{it['quantity']}" for it in current_order_items])
    
    user_prompt = f"用户消息：{user_message}\n当前订单：{order_desc}"
    
    response = client.chat.completions.create(
        model="gpt-3.5-turbo",  # 可换为其他模型
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_prompt}
        ],
        temperature=0.3,
        response_format={"type": "json_object"}
    )
    
    content = response.choices[0].message.content
    return json.loads(content)

def apply_agent_action(agent_output: Dict, current_order: Dict) -> tuple:
    """将 Agent 输出应用到订单，返回 (新订单, 回复消息, 是否需要确认)"""
    action = agent_output.get("action")
    reply = agent_output.get("reply", "好的。")
    new_order = current_order.copy()
    items = new_order.get("items", [])
    
    if action == "add_items":
        for req in agent_output.get("items", []):
            # 根据名称查找菜单项
            item_info = get_item_by_name(req["name"])
            if not item_info:
                reply = f"抱歉，没有找到 '{req['name']}'，请检查菜单。"
                continue
            # 检查是否已存在相同菜品且特殊要求相同
            existing = None
            for idx, it in enumerate(items):
                if it["item_id"] == item_info["id"] and it.get("special_instructions") == req.get("special"):
                    existing = idx
                    break
            if existing is not None:
                items[existing]["quantity"] += req["quantity"]
            else:
                items.append({
                    "item_id": item_info["id"],
                    "name": item_info["name"],
                    "quantity": req["quantity"],
                    "special_instructions": req.get("special", "")
                })
        # 应用套餐折扣（简单后处理：检查是否有组合符合套餐）
        item_ids = [it["item_id"] for it in items for _ in range(it["quantity"])]
        combo = find_best_combo(item_ids)
        if combo:
            reply += f" 检测到您可享受{combo['name']}，享{int((1-combo['discount'])*100)}%优惠！"
        new_order["items"] = items
        
    elif action == "remove_items":
        for req in agent_output.get("items", []):
            item_info = get_item_by_name(req["name"])
            if item_info:
                items = [it for it in items if it["item_id"] != item_info["id"]]
        new_order["items"] = items
        
    elif action == "modify_quantity":
        for req in agent_output.get("items", []):
            item_info = get_item_by_name(req["name"])
            if item_info:
                for it in items:
                    if it["item_id"] == item_info["id"]:
                        it["quantity"] = req["quantity"]
        new_order["items"] = items
    
    elif action == "recommend":
        # 推荐信息已包含在 reply 中，不做订单修改
        pass
    
    elif action == "confirm_order":
        return new_order, reply, True
    
    # 重新计算总价
    total = 0.0
    for it in items:
        menu_item = get_item_by_name(it["name"])
        if menu_item:
            total += menu_item["price"] * it["quantity"]
    # 应用最佳套餐折扣（简单实现：如果有组合，重新计算一次所有组合折扣）
    item_ids = [it["item_id"] for it in items for _ in range(it["quantity"])]
    combo = find_best_combo(item_ids)
    if combo:
        # 注意：此折扣计算未处理套餐外的单品，实际业务会更复杂，示例简化
        combo_items_price = sum(next(i for i in MENU["items"] if i["id"]==it)["price"] for it in combo["items"])
        total = total - combo_items_price * (1 - combo["discount"])
    new_order["total_price"] = round(total, 2)
    
    return new_order, reply, False