FROM python:3.11-slim

WORKDIR /app

# 1. 安装系统依赖
RUN apt-get update && \
    apt-get install -y --no-install-recommends \
        gcc make libc-dev librdkafka-dev netcat-traditional bash && \
    rm -rf /var/lib/apt/lists/*

# 2. 安装 Python 依赖
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 3. 【核心修正】设置 PYTHONPATH，让 Python 知道根目录是 /app
# 这样 uvicorn 就能识别 src.main 或 src.api.main
ENV PYTHONPATH=/app

# 4. 复制启动脚本
COPY start_worker.sh start_gateway.sh ./
RUN chmod +x start_worker.sh start_gateway.sh

# 5. 【核心修正】只复制 src 目录
COPY src/ ./src/

# CMD 由 docker-compose 指定