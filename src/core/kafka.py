# src/core/kafka.py
import os
import json
from contextlib import asynccontextmanager
from typing import Dict, Any
from fastapi import FastAPI
from confluent_kafka import Producer

# 全局 Producer 实例
_producer: Producer = None

def get_kafka_config():
    """获取 Kafka 连接配置"""
    return {
        'bootstrap.servers': os.getenv('KAFKA_BOOTSTRAP_SERVERS', 'kafka:29092'),
        'client.id': os.getenv('HOSTNAME', 'api-gateway'),
        'retries': 3
    }

@asynccontextmanager
async def kafka_producer_lifespan(app: FastAPI):
    """
    FastAPI Lifespan 事件：在应用启动时创建 Producer，在应用关闭时销毁。
    """
    global _producer
    print("🚀 Initializing Kafka Producer...")
    try:
        _producer = Producer(get_kafka_config())
        print("✅ Kafka Producer initialized.")
        yield
    finally:
        print("🛑 Closing Kafka Producer...")
        if _producer:
            # 确保所有异步消息都已发送完成
            _producer.flush(timeout=5.0)
            
def get_kafka_producer() -> Producer:
    """依赖注入使用的获取函数"""
    global _producer
    # 理论上 Lifespan 应该已经初始化，但这是备用检查
    if _producer is None:
        raise ConnectionError("Kafka Producer not initialized by lifespan event.")
    return _producer

def delivery_report(err, msg):
    """Kafka 发送回调"""
    if err is not None:
        print(f"❌ Message delivery failed: {err}")
    else:
        print(f"✅ Message delivered to {msg.topic()} [{msg.partition()}]")

def send_task_to_kafka(task_data: Dict[str, Any], topic: str = None) -> bool:
    """发送任务到 Kafka 的封装函数"""
    
    producer = get_kafka_producer()
    
    # 默认 topic 使用环境变量
    if topic is None:
        topic = os.getenv('KAFKA_TOPIC', 'agent_tasks')
        
    try:
        # 确保数据是 JSON 字符串并编码为 bytes
        value = json.dumps(task_data).encode('utf-8')
        
        # 异步发送
        producer.produce(
            topic, 
            value=value, 
            callback=delivery_report
        )
        # 触发回调处理（非阻塞）
        producer.poll(0)
        return True
    except Exception as e:
        print(f"❌ Failed to send task to Kafka: {e}")
        return False