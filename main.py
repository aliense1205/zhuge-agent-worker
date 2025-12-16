# main.py
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from api_service import process_query, AgentResponse 

app = FastAPI(title="诸葛Agent Service API")

# ================= 🚨 CORS 配置 🚨 =================
# 这里配置允许谁来访问你的后端。
# 我加上了 5173 (Vite 默认端口) 和 "*" (允许所有)，确保前端绝对能连上。
origins = [
    "http://localhost:5173",        # 🟢 前端 Vite 默认端口
    "http://127.0.0.1:5173",        # 🟢 前端 Vite IP 访问
    "http://localhost:3000",        # React 备用端口
    "http://192.168.3.190:5173",    # 你的 MBP 远程访问
    "*"                             # 🟢 终极方案: 允许任何 IP 访问 (开发期防报错)
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.post("/api/query-agent", response_model=AgentResponse)
async def query_agent(query_data: dict):
    """
    Agent 统一入口。接收前端 POST 的 {"query": "..."}，返回 JSON 数据。
    """
    # 获取前端发来的 query 字段
    user_query = query_data.get("query", "")
    
    if not user_query:
        return AgentResponse(reply="请输入有效的查询指令。", visual=None)
        
    # 调用 api_service 处理逻辑
    return process_query(user_query)

@app.get("/")
def read_root():
    return {"message": "Agent Service is running. Check /docs for API documentation."}