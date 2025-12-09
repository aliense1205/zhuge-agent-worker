# src/core/dependencies.py

from typing import Annotated
from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession
from aiokafka import AIOKafkaProducer 

# 导入数据库会话生成器
from .db import get_async_session

# 【关键修复点】：直接导入修复后的依赖生成器名称
from .kafka import get_kafka_producer_dependency

# 定义 AsyncSession 的依赖类型别名
AsyncSessionDep = Annotated[AsyncSession, Depends(get_async_session)]

# 定义 KafkaProducer 的依赖类型别名
# 确保类型注解和依赖函数名称正确
KafkaProducerDep = Annotated[AIOKafkaProducer, Depends(get_kafka_producer_dependency)]