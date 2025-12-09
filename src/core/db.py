# src/core/db.py

from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.ext.declarative import declarative_base
from os import getenv

# 注意: 这里使用环境变量，确保你的 .env 文件中的 DB_HOST, POSTGRES_USER, 等已设置
DATABASE_URL = (
    f"postgresql+asyncpg://{getenv('POSTGRES_USER')}:{getenv('POSTGRES_PASSWORD')}"
    f"@{getenv('DB_HOST')}:5432/{getenv('POSTGRES_DB')}"
)

# SQLAlchemy 异步引擎
async_engine = create_async_engine(DATABASE_URL, echo=True)

# 异步会话工厂
AsyncSessionLocal = sessionmaker(
    autocommit=False, 
    autoflush=False, 
    bind=async_engine, 
    class_=AsyncSession, 
    expire_on_commit=False
)

# 数据库模型基类
Base = declarative_base()

# 【关键修复点】: FastAPI 依赖注入所需的异步会话生成器
# 必须定义这个函数，并将其暴露给 dependencies.py 导入
async def get_async_session() -> AsyncSession:
    async with AsyncSessionLocal() as session:
        yield session

# 数据库初始化函数 (如果您的应用需要在启动时创建表，则保留此函数)
async def init_db():
    async with async_engine.begin() as conn:
        # 这里执行 DDL，例如创建所有表
        # await conn.run_sync(Base.metadata.create_all)
        pass