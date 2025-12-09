# reset_and_start.sh
#!/bin/bash

echo "--- 1. 清理：彻底停止并删除所有容器、网络和数据卷 ---"
# -v: 删除数据卷 (清除 Kafka/Zookeeper 缓存)
# --remove-orphans: 删除孤儿容器 (防止端口冲突)
docker compose down -v --remove-orphans

if [ $? -ne 0 ]; then
    echo "错误：清理步骤失败。请检查 Docker 是否正在运行。"
    exit 1
fi

echo "--- 2. 重建和启动：使用最新的代码和脚本重建镜像并启动服务 ---"
# --build: 强制重建镜像，确保使用最新的启动脚本和代码
# -d: 后台运行 (detached mode)
docker compose up -d --build

if [ $? -ne 0 ]; then
    echo "错误：重建和启动步骤失败。请检查日志。"
    exit 1
fi

echo "--- 3. 验证：服务已在后台启动。等待 Worker 日志 ---"
# 自动打印 Worker 启动日志，方便检查是否成功连接 Kafka
docker logs -f zhuge-agent-worker --tail 10

echo "--- 操作完成。请访问 http://localhost:8000/docs 进行最终验收 ---"