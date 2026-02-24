import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware  # 導入 CORS 中間件
import test_models  # 引入 test_models 模組以確保模型被定義     
from api.users import router as users_router
from api.products import router as products_router
from api.stress import router as stress_router
from api.stress_test_setting import router as stress_test_settings_router
from api.permissions import router as permissions_router
from api.roles import router as roles_router
from api.role_permissions import router as role_permissions_router
from api.projects import router as projects_router
from api.run_cards import router as run_cards_router  # api/run_cards.py 文件中的 router
from api.tasks import router as tasks_router  # api/tasks.py 文件中的 router
from api.audit import router as audit_router 
from test_models import init_db
 
# FastAPI 應用初始化
app = FastAPI(
    title="Lab Management",
    description="用戶管理 API",
    version="1.0.0"
)
 
# --- 新增：CORS 設定 ---
# 允許前端 (localhost:5173) 跨域存取後端 
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 測試環境設為 "*" 允許所有來源
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
 
# 在應用啟動時初始化數據庫
@app.on_event("startup")
def on_startup():
    print("Initializing database...")
    init_db()
 
# 註冊路由
app.include_router(permissions_router)
app.include_router(roles_router)
app.include_router(role_permissions_router)
app.include_router(users_router)
app.include_router(products_router)
app.include_router(stress_router) 
app.include_router(stress_test_settings_router)
app.include_router(projects_router)
app.include_router(run_cards_router)
app.include_router(tasks_router)
app.include_router(audit_router) 
 
@app.get("/")
def root():
    return {
        "message": "Lab Management API is running",
        "docs": "/docs"
    }
 
if __name__ == "__main__":
    import uvicorn
    
    uvicorn.run(
        "main:app",
        host="0.0.0.0", 
        port=8000,
        reload=True
    ) 