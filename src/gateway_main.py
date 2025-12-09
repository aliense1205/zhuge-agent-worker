# src/gateway_main.py

import os
import json
from typing import Dict, Any
from fastapi import FastAPI, HTTPException, status, WebSocket
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

# 引入我们刚才创建的 Kafka 核心模块
from src.core.kafka import kafka_producer_lifespan, send_task_to_kafka

# --- FastAPI 应用定义 ---
# 【核心修正】确保 FastAPI 实例命名为 'app'，以便 Uvicorn 找到
app = FastAPI(
    title="Zhuge Agent Gateway",
    version="1.0.0",
    description="API Gateway for managing agent tasks via Kafka.",
    lifespan=kafka_producer_lifespan # 集成 Kafka Lifespan
)

# 允许跨域请求
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- 模型定义 ---
class Task(BaseModel):
    task_id: str
    content: str
    metadata: Dict[str, Any] = {}

# --- 路由 ---

@app.get("/")
def read_root():
    """健康检查路由"""
    return {"message": "Zhuge Gateway is running. Access /docs for API documentation."}

@app.post("/tasks", status_code=status.HTTP_202_ACCEPTED)
def submit_task(task: Task):
    """
    提交新任务到 Kafka 队列
    """
    if not task.task_id:
        raise HTTPException(status_code=400, detail="Task ID is required.")

    # 封装任务数据 (Kafka 只接收字典/JSON)
    task_data = {
        "task_id": task.task_id,
        "content": task.content,
        "metadata": task.metadata
    }

    if send_task_to_kafka(task_data):
        return {
            "status": "queued",
            "task_id": task.task_id,
            "message": "Task successfully queued to Kafka."
        }
    else:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to send task to Kafka."
        )

# --- 启动后操作 ---
# Uvicorn 现在会使用 lifespan=kafka_producer_lifespan 来初始化 Kafka