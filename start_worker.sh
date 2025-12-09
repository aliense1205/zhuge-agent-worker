# 完整指令：修改 start_worker.sh
#!/bin/bash

# 显式等待 Kafka Broker 就绪（使用 KAFKA_BOOTSTRAP_SERVERS 环境变量）
echo "Waiting for Kafka service (${KAFKA_BOOTSTRAP_SERVERS}). Timeout: 60s"

# 解析 KAFKA_BOOTSTRAP_SERVERS (例如 kafka:29092)
HOST=${KAFKA_BOOTSTRAP_SERVERS/:*/}
PORT=${KAFKA_BOOTSTRAP_SERVERS/*:/}

timeout 60 bash -c "until nc -z $HOST $PORT; do sleep 1; done"

if [ $? -ne 0 ]; then
    echo "Kafka connection timeout. Exiting."
    exit 1
fi

echo "Kafka ready. Executing worker logic."

# 使用 Python 模块方式启动，确保所有相对导入正确
exec python -m src.worker_main