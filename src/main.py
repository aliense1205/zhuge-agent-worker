import os
import json
import logging
import time
import signal
import sys
from confluent_kafka import Consumer, KafkaError, KafkaException

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger("zhuge-agent-worker")

# 全局运行标志
RUNNING = True

def signal_handler(sig, frame):
    """处理 Docker 停止信号，确保优雅退出"""
    global RUNNING
    logger.info("Received termination signal. Shutting down gracefully...")
    RUNNING = False

# 注册信号处理
signal.signal(signal.SIGINT, signal_handler)
signal.signal(signal.SIGTERM, signal_handler)

def initialize_kimi_client():
    """初始化 Kimi 客户端 (模拟)"""
    try:
        # 这里放置你实际的 Kimi 初始化逻辑
        # from your_kimi_lib import KimiClient
        # client = KimiClient(api_key=os.getenv("KIMI_API_KEY"))
        logger.info("Successfully initialized Kimi client.")
        return True
    except Exception as e:
        logger.error(f"Failed to initialize Kimi client: {e}")
        return False

def create_consumer():
    """创建 Kafka 消费者配置"""
    conf = {
        'bootstrap.servers': os.getenv('KAFKA_BOOTSTRAP_SERVERS', 'kafka:29092'),
        'group.id': 'zhuge-agent-group',
        'auto.offset.reset': 'earliest',
        'enable.auto.commit': False,  # 改为手动提交，保证数据安全性
        # 优化网络设置
        'session.timeout.ms': 45000,
        'heartbeat.interval.ms': 15000,
    }
    return Consumer(conf)

def process_task(task_data):
    """
    处理具体的业务逻辑
    """
    try:
        logger.info(f"Processing task: {task_data}")
        # 模拟业务处理耗时
        time.sleep(1) 
        # TODO: 这里调用 Kimi 进行对话或推理
        logger.info("Task processed successfully.")
        return True
    except Exception as e:
        logger.error(f"Error processing task: {e}")
        return False

def main_loop():
    """主循环：包含重连机制和消息消费"""
    topic = os.getenv('KAFKA_TOPIC', 'agent_tasks')
    
    # 1. 初始化业务依赖
    if not initialize_kimi_client():
        sys.exit(1)

    logger.info(f"Starting Agent Worker Consumer. Target topic: {topic}")

    consumer = None
    
    while RUNNING:
        try:
            if consumer is None:
                consumer = create_consumer()
                consumer.subscribe([topic])
                logger.info(f"Subscribed to topic: {topic}")

            # 轮询消息，超时时间设为 1.0 秒
            msg = consumer.poll(1.0)

            if msg is None:
                continue

            if msg.error():
                # 处理 Kafka 错误
                if msg.error().code() == KafkaError._PARTITION_EOF:
                    continue
                elif msg.error().code() == KafkaError.UNKNOWN_TOPIC_OR_PART:
                    logger.warning(f"Topic '{topic}' not ready yet. Retrying in 5 seconds...")
                    time.sleep(5) # 避免死循环狂刷日志
                else:
                    logger.error(f"Kafka error: {msg.error()}")
                    #如果是致命错误，关闭 consumer 触发重建
                    if msg.error().is_fatal():
                        consumer.close()
                        consumer = None
                        time.sleep(2)
            else:
                # 正常收到消息
                try:
                    data_str = msg.value().decode('utf-8')
                    task_data = json.loads(data_str)
                    
                    # 执行业务逻辑
                    success = process_task(task_data)
                    
                    if success:
                        # 只有业务处理成功才提交偏移量，保证数据不丢失（At-Least-Once）
                        consumer.commit(msg)
                except json.JSONDecodeError:
                    logger.error(f"Failed to decode message: {msg.value()}")
                    # 格式错误的消息建议提交，否则会卡死在这里，或者移入死信队列
                    consumer.commit(msg)
                except Exception as e:
                    logger.error(f"Unexpected error in processing loop: {e}")

        except KafkaException as e:
            logger.error(f"Kafka Connection Exception: {e}")
            time.sleep(5) # 避免网络抖动导致 CPU 飙升
        except Exception as e:
            logger.critical(f"Critical Worker Error: {e}")
            time.sleep(5)

    if consumer:
        consumer.close()
    logger.info("Agent Worker stopped.")

if __name__ == "__main__":
    main_loop()