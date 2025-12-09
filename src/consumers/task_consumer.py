# src/consumers/task_consumer.py

from aiokafka import AIOKafkaConsumer
from aiokafka.errors import KafkaConnectionError
import asyncio
from os import getenv
import logging

# 配置日志
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# 从环境变量获取 Kafka 配置
KAFKA_BROKER_HOST = getenv("KAFKA_BROKER_HOST", "kafka:29092")
TASK_TOPIC = "zhuge-tasks"
CONSUMER_GROUP = "zhuge-agent-group"

async def consume_messages(consumer):
    """异步消费 Kafka 消息的实际逻辑"""
    logger.info("Starting message consumption...")
    try:
        async for msg in consumer:
            logger.info(f"Received message: Topic={msg.topic}, Partition={msg.partition}, Offset={msg.offset}")
            message_content = msg.value.decode('utf-8')
            
            # TODO: 这里添加处理消息的业务逻辑
            logger.info(f"Processing Task: {message_content}")

    except Exception as e:
        logger.error(f"Error during message consumption: {e}", exc_info=True)
    finally:
        await consumer.stop()

# 【关键修复点】：添加重试逻辑，等待 Kafka 启动
async def start_consumer_loop(max_retries=10, delay_seconds=5):
    """带重试机制的 Worker 启动循环"""
    retry_count = 0
    while retry_count < max_retries:
        try:
            logger.info(f"Attempting to connect to Kafka at {KAFKA_BROKER_HOST} (Attempt {retry_count + 1}/{max_retries})")
            
            consumer = AIOKafkaConsumer(
                TASK_TOPIC,
                bootstrap_servers=KAFKA_BROKER_HOST,
                group_id=CONSUMER_GROUP,
                auto_offset_reset="earliest"
            )
            # 尝试启动连接
            await consumer.start()
            logger.info("Kafka connection successful. Starting consumer...")
            
            # 成功连接后进入主消费循环，等待消息
            await consume_messages(consumer)
            
            # Worker 正常工作后不应该退出，所以如果 consume_messages 结束，可能是 Kafka 挂了
            logger.error("Consumer loop exited unexpectedly. Retrying...")
            
        except KafkaConnectionError as e:
            logger.warning(f"Kafka connection failed. Retrying in {delay_seconds}s. Error: {e}")
            retry_count += 1
            await asyncio.sleep(delay_seconds)
            
        except Exception as e:
            logger.error(f"An unexpected error occurred: {e}", exc_info=True)
            # 如果是其他错误，也重试
            retry_count += 1
            await asyncio.sleep(delay_seconds)

    if retry_count == max_retries:
        logger.error("Failed to connect to Kafka after multiple retries. Exiting Worker.")

if __name__ == "__main__":
    # 使用 asyncio 运行 Worker 主循环
    asyncio.run(start_consumer_loop())