# 完整指令：修改 start_gateway.sh
#!/bin/bash

# 显式等待 Kafka Broker 就绪（使用 KAFKA_BOOTSTRAP_SERVERS 环境变量）
echo "Waiting for Kafka service (${KAFKA_BOOTSTRAP_SERVERS}). Timeout: 60s"

# 解析 KAFKA_BOOTSTRAP_SERVERS
HOST=${KAFKA_BOOTSTRAP_SERVERS/:*/}
PORT=${KAFKA_BOOTSTRAP_SERVERS/*:/}

timeout 60 bash -c "until nc -z $HOST $PORT; do sleep 1; done"

if [ $? -ne 0 ]; then
    echo "Kafka connection timeout. Exiting."
    exit 1
fi

echo "Kafka ready. Executing gateway."

# 使用完整的 Python 模块路径启动 FastAPI
exec uvicorn src.gateway_main:app --host 0.0.0.0 --port 8000