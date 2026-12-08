# log.py

import json
from pathlib import Path
from fastapi import Request, HTTPException, APIRouter

log_router = APIRouter()

# --- 日志记录功能 ---
# 定义日志存储目录 (为清晰起见，重命名为游戏日志目录)
LOG_DIR_GAME = Path("logs01")

@log_router.post("/log01")
async def write_log_game(request: Request):
    """
    负责游戏"Reaper on the Run"的日志记录。
    接收前端发送的日志数据，并根据 sessionLogId 写入对应的 .jsonl 文件。
    """
    try:
        log_data = await request.json()
        session_log_id = log_data.get("sessionLogId")

        if not session_log_id:
            raise HTTPException(status_code=400, detail="sessionLogId is required")

        # 简单的安全检查，防止路径遍历攻击
        if "/" in session_log_id or "\\" in session_log_id or ".." in session_log_id:
            raise HTTPException(status_code=400, detail="Invalid sessionLogId format")

        # 确保日志目录存在
        LOG_DIR_GAME.mkdir(exist_ok=True)

        # 定义日志文件路径
        log_file = LOG_DIR_GAME / f"{session_log_id}.jsonl"

        # 将日志数据转换为JSON字符串并追加到文件末尾
        with open(log_file, "a", encoding="utf-8") as f:
            f.write(json.dumps(log_data, ensure_ascii=False) + "\n")

        return {"status": "success", "message": "Log received"}

    except json.JSONDecodeError:
        raise HTTPException(status_code=400, detail="Invalid JSON format")
    except Exception as e:
        # 最简单的错误处理
        raise HTTPException(status_code=500, detail=f"Internal Server Error: {e}")

# --- 【新增】NCD Guide 项目日志记录功能 ---
# 定义 NCD Guide 项目日志存储目录
LOG_DIR_GUIDE = Path("logs02")

@log_router.post("/log02")
async def write_log_guide(request: Request):
    """
    【新增】负责 "NCD Guide" 项目的日志记录。
    接收前端发送的日志数据，并根据 sessionLogId 写入对应的 Guide_{sessionLogId}.jsonl 文件。
    """
    try:
        log_data = await request.json()
        session_log_id = log_data.get("sessionLogId")

        if not session_log_id:
            raise HTTPException(status_code=400, detail="sessionLogId is required")

        # 简单的安全检查，防止路径遍历攻击
        if "/" in session_log_id or "\\" in session_log_id or ".." in session_log_id:
            raise HTTPException(status_code=400, detail="Invalid sessionLogId format")

        # 确保日志目录存在
        LOG_DIR_GUIDE.mkdir(exist_ok=True)
        
        # 定义日志文件路径，并添加项目前缀
        log_file = LOG_DIR_GUIDE / f"Guide_{session_log_id}.jsonl"

        # 将日志数据转换为JSON字符串并追加到文件末尾
        with open(log_file, "a", encoding="utf-8") as f:
            f.write(json.dumps(log_data, ensure_ascii=False) + "\n")

        return {"status": "success", "message": "Log received for NCD Guide"}

    except json.JSONDecodeError:
        raise HTTPException(status_code=400, detail="Invalid JSON format")
    except Exception as e:
        # 最简单的错误处理
        raise HTTPException(status_code=500, detail=f"Internal Server Error: {e}")