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

# 全局运行标志，用于优雅退出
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
        api_key = os.getenv("KIMI_API_KEY")
        if not api_key:
            logger.warning("KIMI_API_KEY not found in environment variables.")
        
        # TODO: 这里放置实际的 Kimi 初始化逻辑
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
        'enable.auto.commit': False,
        'session.timeout.ms': 45000,
        'heartbeat.interval.ms': 15000,
    }
    return Consumer(conf)

def process_task(task_data):
    """
    处理具体的业务逻辑 (TODO: 调用 Kimi 进行对话或推理)
    """
    try:
        logger.info(f"Processing task data: {task_data}")
        time.sleep(0.5) 
        logger.info("Task processed successfully.")
        return True
    except Exception as e:
        logger.error(f"Error processing task: {e}")
        return False

def main_loop():
    """主循环：包含重连机制、消息消费和心跳信号"""
    topic = os.getenv('KAFKA_TOPIC', 'agent_tasks')
    
    if not initialize_kimi_client():
        sys.exit(1)

    logger.info(f"Starting Agent Worker. Watching topic: {topic}")

    consumer = None
    last_heartbeat_time = time.time() # 记录上次心跳时间
    
    while RUNNING:
        try:
            if consumer is None:
                consumer = create_consumer()
                consumer.subscribe([topic])
                logger.info(f"Connected and subscribed to {topic}")

            # 轮询消息
            msg = consumer.poll(1.0) # 非阻塞轮询 1.0 秒

            if msg is None:
                # 【心跳】如果长时间没有收到消息，打印心跳日志
                current_time = time.time()
                if current_time - last_heartbeat_time > 60: # 每 60 秒打印一次
                    logger.info("Heartbeat: Worker is running and awaiting new tasks.")
                    last_heartbeat_time = current_time
                continue

            if msg.error():
                err_code = msg.error().code()
                if err_code == KafkaError._PARTITION_EOF:
                    continue
                elif err_code == KafkaError.UNKNOWN_TOPIC_OR_PART:
                    # Topic 未找到时，等待并重试
                    logger.warning(f"Topic '{topic}' not found. Retrying in 5s...")
                    time.sleep(5)
                else:
                    logger.error(f"Kafka error: {msg.error()}")
                    if msg.error().is_fatal():
                        consumer.close()
                        consumer = None
                        time.sleep(2)
            else:
                # 正常收到消息
                try:
                    data_str = msg.value().decode('utf-8')
                    task_data = json.loads(data_str)
                    
                    if process_task(task_data):
                        consumer.commit(msg)
                except json.JSONDecodeError:
                    logger.error(f"Invalid JSON format: {msg.value()}")
                    consumer.commit(msg)
                except Exception as e:
                    logger.error(f"Unexpected processing error: {e}")

        except KafkaException as e:
            logger.error(f"Kafka Connection Error: {e}")
            time.sleep(5)
        except Exception as e:
            logger.critical(f"Critical Worker Loop Error: {e}")
            time.sleep(5)

    if consumer:
        consumer.close()
    logger.info("Agent Worker stopped.")

if __name__ == "__main__":
    main_loop()