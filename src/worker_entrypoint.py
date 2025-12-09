# src/worker_entrypoint.py (Worker 服务的启动入口)

import asyncio
import logging
from dotenv import load_dotenv

# 导入核心模块
from src.core.db import init_db 
from src.consumers.task_consumer import start_consumer_loop 

# 配置日志和环境变量
load_dotenv()
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(threadName)s - %(message)s')
logger = logging.getLogger(__name__)

async def main():
    logger.info("Starting Zhuge Agent Worker Service...")
    
    # 注意：在 Docker 环境中，init_db.py 通常在容器启动前独立运行。
    # 这里我们只保留对主要消费循环的调用。
    
    # 启动异步 Kafka 消费者主循环
    await start_consumer_loop()

if __name__ == "__main__":
    try:
        # 使用 asyncio 启动异步主函数
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("Service shutting down...")
    except Exception as e:
        logger.error(f"Critical error in main service loop: {e}")