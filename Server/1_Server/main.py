from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from chat import chat_router
from mentor import mentor_router
from evaluator import evaluator_router
from STT import stt_router
from log import log_router
from ncd_guide import router as ncd_guide_router

app = FastAPI(title="Reaper on the Run - Prototype")

# 注册路由
app.include_router(chat_router)
app.include_router(mentor_router)
app.include_router(evaluator_router)
app.include_router(stt_router)
app.include_router(log_router)
app.include_router(ncd_guide_router)

# ---------------------- 跨域 --------------------------
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 启动：uvicorn main:app --reload
# 如果要测试局域网访问，使用这个命令: uvicorn main:app --reload --host 0.0.0.0