# ClawOrder - AI Agent 在线点餐系统

## 环境要求
- Python 3.9+
- OpenAI API Key（或兼容接口）

## 安装与运行
1. 克隆代码后进入 `backend` 目录
2. 安装依赖：`pip install -r requirements.txt`
3. 设置 API Key：`export OPENAI_API_KEY=your-key`
4. 启动服务：`uvicorn main:app --reload --port 8000`
5. 打开浏览器访问 `http://localhost:8000`

## 使用示例
- 说“我要一个香辣鸡腿堡，大份薯条” → Agent 添加菜品
- 说“可乐要去冰” → 添加特殊说明
- 说“给我推荐个套餐” → Agent 根据当前订单推荐组合
- 说“就这些，下单” → 确认并生成订单

## 项目亮点
- 纯自然语言交互，无需点击菜单
- Agent 自动处理模糊匹配、组合折扣、特殊要求
- 可扩展为语音点餐或接入微信小程序