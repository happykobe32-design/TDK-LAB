from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey, UniqueConstraint, Text,TIMESTAMP , create_engine 
from sqlalchemy.orm import relationship, sessionmaker 
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.dialects.postgresql import JSONB
from datetime import datetime

Base = declarative_base()

# 1. 權限表 (Permission)
class Permission(Base):
    __tablename__ = "permissions"
    permission_id = Column(String, primary_key=True, unique=True)  
    module = Column(String)
    action = Column(String)
    is_active = Column(Boolean, default=True)
    modified_user = Column(String)
    modified_datetime = Column(DateTime, default=datetime.now)

# 2. 角色表 (Role)
class Role(Base):
    __tablename__ = "roles"
    role_id = Column(Integer, primary_key=True)
    role_name = Column(String, unique=True, nullable=False) # 防止重複角色
    is_active = Column(Boolean, default=True)

# 3. 角色權限關聯表 (Role-Permission)
class RolePermission(Base):
    __tablename__ = "role_permissions"
    id = Column(Integer, primary_key=True)
    role_id = Column(Integer, ForeignKey("roles.role_id"))
    permission_id = Column(String, ForeignKey("permissions.permission_id"))
    modified_user = Column(String)
    modified_date = Column(DateTime, default=datetime.now)

    __table_args__ = (
        # 組合約束：防止同一個角色重複領取同一個權限
        UniqueConstraint('role_id', 'permission_id', name='uq_role_permission'),
    )

# 4. 用戶表 (User)
class User(Base):
    __tablename__ = "users"
    user_id = Column(String, primary_key=True, unique=True) # Constraint
    user_name = Column(String, unique=True, nullable=False) # Constraint
    email = Column(String, unique=True, nullable=False)     # Constraint
    role_id = Column(Integer, ForeignKey("roles.role_id"))
    is_active = Column(Boolean, default=True)
   
# 5. 產品表 (Product)
class Product(Base):
    __tablename__ = "products"
    
    id = Column(Integer, primary_key=True, index=True)
    product_family = Column(String, nullable=False)
    product_name = Column(String, nullable=False)
    is_active = Column(Boolean, default=True)
   

    __table_args__ = (
    
        UniqueConstraint(
            'id', 
            'product_family', 
            'product_name', 
            name='uq_product_id_family_name'
        ),
    )
# 6. 專案表 (Projects)
class Project(Base):
    __tablename__ = "projects"

    project_id = Column(Integer, primary_key=True, autoincrement=True)
    product_id = Column(String(100), nullable=True)
    product_family = Column(String(100), nullable=True)
    product = Column(String(100), nullable=True)
    
    version = Column(String(50), nullable=True)
    qr = Column(String(100), nullable=True)
    sample_size = Column(String(50), default="0")
    
    owner = Column(String(100), nullable=True)
    remark = Column(Text, nullable=True)
    status = Column(String(50), default="Init")
    
    # 時間與人員
    created_at = Column(TIMESTAMP, default=datetime.now)
    created_by = Column(String(100), nullable=True)  # 新增欄位

# 7. 流程卡表 (Run Cards)
class RunCard(Base):
    __tablename__ = "run_cards"

    # 1. 身分與關聯
    run_card_id = Column(Integer, primary_key=True, autoincrement=True)
    lot_id = Column(String(100), unique=True, nullable=False) # 確保 Lot ID 唯一且不為空
    project_id = Column(Integer, ForeignKey("projects.project_id"), nullable=True)
    stress_id = Column(Integer, nullable=True) # 關聯基礎 Stress 定義或設定的 ID
    status = Column(String(50), default="Pending")
    start_time = Column(TIMESTAMP, nullable=True)
    end_time = Column(TIMESTAMP, nullable=True)
    created_at = Column(TIMESTAMP, default=datetime.now)
    created_by = Column(String(100), nullable=True)

# 8. 實驗定義表 (stress_test_settings)
class StressTestSetting(Base):
    __tablename__ = "stress_test_settings"

    # 1. 身分標識 (ID)
    stress_test_id = Column(Integer, primary_key=True, autoincrement=True)
    
    # 2. 核心內容欄位
    stress = Column(String(50), nullable=False)       # 例如: HTOL
    type = Column(String(50), nullable=True)           # 測試分類
    operation = Column(String(100), nullable=True)      # 站點/工序名稱
    condition = Column(Text, nullable=True)            # 具體測試條件
    sequence_order = Column(Integer, default=0)        # 執行順序 (新增)

    __table_args__ = (
        # 確保「代碼 + 分類 + 工序 + 順序」的組合在資料庫中唯一
        UniqueConstraint('stress', 'type', 'operation', 'sequence_order', name='uq_stress_test_definition'),
    )

# 9. 基礎應力定義表 (stress)
class Stress(Base):
    __tablename__ = "stress"

    # 1. 身分標識 (ID)
    stress_id = Column(Integer, primary_key=True, autoincrement=True)

    # 2. 核心內容欄位
    stress = Column(String(50), nullable=False)      # 例如: HTOL (簡稱)
    stress_name = Column(String(100), nullable=False) # 例如: High Temp Operating Life (全名)
    is_active = Column(Boolean, default=True)        # 是否啟用中

    # 3. 時間與人員紀錄
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)
    created_by = Column(String(100), nullable=True)

    __table_args__ = (
        # 確保「stress」在系統中是唯一的 (例如不能有兩個 HTOL)
        UniqueConstraint('stress', name='uq_stress_code_definition'),
    )

# 10. 任務順序表 (Tasks)
class Task(Base):
    __tablename__ = "tasks"

    # 1. 識別與關聯
    task_id = Column(Integer, primary_key=True, autoincrement=True)
    run_card_id = Column(Integer, ForeignKey("run_cards.run_card_id"), nullable=False)
    sequence_order = Column(Integer, default=0) # 執行順序
    status = Column(String, default="Wait")     # 任務狀態 (Wait, In Progress, Done...)

    # 2. 測試規格內容 (詳細資訊)
    type = Column(String, nullable=True)         # 測試分類
    operation = Column(String, nullable=True)    # 站點/工序名稱
    condition = Column(String, nullable=True)    # 具體測試條件
    unit_qty = Column(String, nullable=True)     # 樣本數量 (依你要求設為 String)
    hardware = Column(String, nullable=True)     # 硬體/治具編號
    test_program = Column(String, nullable=True) # 測試程式路徑
    program_name = Column(String, nullable=True) # 測試程式名稱
    test_script = Column(String, nullable=True)  # 腳本名稱

    # 3. 執行紀錄與時間
    check_in_time = Column(DateTime, nullable=True)
    check_out_time = Column(DateTime, nullable=True)
    note = Column(Text, nullable=True)           # 備註
    
    # 4. 系統紀錄
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now) 
    created_by = Column(String, nullable=True)
    updated_by = Column(String, nullable=True)

    __table_args__ = (
        # 組合約束：確保同一張 RunCard 內的 sequence_order 不會重複
        UniqueConstraint('run_card_id', 'sequence_order', name='uq_task_flow'),
    )

 # 11. 審計日誌表 (Audit Logs) 
class AuditLog(Base):
    __tablename__ = "audit_logs"

    id = Column(Integer, primary_key=True, autoincrement=True)
    target_table = Column(String(50), nullable=False)   # 哪張表
    target_id = Column(String(100), nullable=False)    # 資料 ID 
    action = Column(String(20), nullable=False)        # INSERT, UPDATE, DELETE
    changed_by = Column(String(100))                   # 誰做的
    changed_at = Column(DateTime, default=datetime.now) # 發生時間
    old_data = Column(JSONB, nullable=True)            # 舊資料
    new_data = Column(JSONB, nullable=True)            # 新資料 

    from sqlalchemy import create_engine

# 資料庫連線字串
DATABASE_URL = "postgresql://ginawang:ginawang@TWTSA-VALSWVM01:5433/lab_management"  

def init_db():
    engine = create_engine(DATABASE_URL)
    # 這行會根據你定義的類別 (Permission, User等) 自動在資料庫建立表格
    Base.metadata.create_all(bind=engine)
    print("✓ Database tables created successfully") 