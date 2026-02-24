from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.pool import QueuePool  # 改用 QueuePool
 
Base = declarative_base()
 
# PostgreSQL 連線設定
DATABASE_URL = "postgresql://ginawang:ginawang@TWTSA-VALSWVM01:5433/lab_management"
 
try:
    engine = create_engine(
        DATABASE_URL,
        pool_size=10,           # 同時保持 10 個連線在池子裡重複使用
        max_overflow=5,         # 巔峰時額外允許 5 個
        pool_recycle=1800,      # 每 30 分鐘自動回收
        connect_args={"connect_timeout": 10}
    )
    with engine.connect() as conn:
        pass
    print("✓ Using PostgreSQL database")
except Exception as e:
    print(f"✗ PostgreSQL connection failed: {e}")
    DATABASE_URL = "sqlite:///./lab_management.db"
    engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
 
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
 
# 確保這個 get_db 存在，因為 api/users.py 需要它
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close() # 這是釋放連線的關鍵
 
def init_db():
    try:
        import test_models
        Base.metadata.create_all(bind=engine)
       
        # 使用原生 SQL 自動解除 QR 的唯一限制，省去手動操作 pgAdmin 的麻煩
        with engine.begin() as connection:
            connection.execute(text("ALTER TABLE projects DROP CONSTRAINT IF EXISTS projects_qr_key;"))
            connection.execute(text("ALTER TABLE run_cards DROP CONSTRAINT IF EXISTS run_cards_lot_id_key;"))
           
        print("Database tables created and constraints updated successfully")
    except Exception as e:
        print(f"Database error during initialization: {e}")
        