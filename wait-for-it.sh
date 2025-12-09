#!/bin/bash
# wait-for-it.sh: 检查目标主机和端口是否可达

# target=$1 (e.g., kafka:29092)
target=$1
shift
cmd=$@

host=$(echo $target | cut -d: -f1)
port=$(echo $target | cut -d: -f2)

echo "Waiting for $host:$port to be available..."

# 循环检查端口是否开放
while ! nc -z $host $port; do
  echo "Still waiting for $host:$port..."
  sleep 1
done

echo "$host:$port is available. Executing command..."

# 执行 Worker 或 Gateway 的实际启动命令
exec $cmd