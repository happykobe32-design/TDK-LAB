from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.pool import StaticPool

# 統一的 Base
Base = declarative_base()

# 使用 SQLite 作为本地测试数据库（使用 :memory: 或文件）
# 如果要持久化，改为 "sqlite:///./lab_management.db"
DATABASE_URL = "sqlite:///./lab_management.db"

engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# 依賴注入（放在建表之前）
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# 建立資料表（如果不存在）
# 注意：確保所有模型都已導入後才執行 create_all
def init_db():
    try:
        Base.metadata.create_all(bind=engine)
        print("Database tables created successfully")
    except Exception as e:
        print(f"Database connection error: {e}")
