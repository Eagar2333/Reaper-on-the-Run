# STT.py
# 这是后端的语音识别接口模块，使用FastAPI连接前端 (需要ffmpeg)
# ---------------------- 依赖 --------------------------
from fastapi import APIRouter, UploadFile, File
from fastapi.responses import PlainTextResponse
# --- [关键修改] 导入 FastAPI 的并发工具 ---
from fastapi.concurrency import run_in_threadpool
import dashscope
import tempfile
import os
import time

# ---------------------- FastAPI 路由 --------------------------
stt_router = APIRouter()

@stt_router.post("/STT", response_class=PlainTextResponse)
async def speech_to_text(audio_file: UploadFile = File(...)):
    """
    语音识别接口：接收上传的音频文件，返回最终识别文本（非流式）。
    """
    total_start = time.time()
    tmp_path = None  # 初始化临时文件路径变量
    try:
        # 将上传的文件保存到临时文件（这是一个同步IO操作）
        suffix = os.path.splitext(audio_file.filename)[-1]
        with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
            # 读取上传文件的内容（这是异步的）
            content = await audio_file.read()
            # --- [关键修改] 在线程池中执行同步的文件写入，避免阻塞 ---
            await run_in_threadpool(tmp.write, content)
            tmp_path = tmp.name

        save_end = time.time()
        print(f"[ASR] 已收到语音并保存，耗时 {save_end - total_start:.2f} seconds")

        # 构造 ASR 请求消息体
        messages = [
            {
                "role": "system",
                "content": [{"text": ""}]
            },
            {
                "role": "user",
                "content": [{"audio": tmp_path}]
            }
        ]
        
        # 定义一个同步的调用函数，以便传递给线程池
        def do_asr_call():
            return dashscope.MultiModalConversation.call(
                api_key=os.environ["DASHSCOPE_API_KEY"],
                model="qwen3-asr-flash",
                messages=messages,
                result_format="message",
                asr_options={
                    "language": "zh" if os.environ.get("GAME_LANG", "en") == "zh" else "en",
                    "enable_lid": False,
                    "enable_itn": False
                }
            )

        # --- [关键修改] 在线程池中执行同步的、会阻塞网络的 ASR 请求 ---
        response = await run_in_threadpool(do_asr_call)

        total_end = time.time()
        print(f"[ASR] 已完成ASR，总耗时: {total_end - total_start:.2f} seconds")

        # 检查调用是否成功
        if response.status_code == 200:
            try:
                # ⚠️ 重点：response 是 dict，必须用 [] 访问
                text = response['output']['choices'][0]['message']['content'][0]['text']
                print("ASR Result:", text)  # 调试时查看识别结果
                return text
            except (KeyError, IndexError, TypeError) as e:
                return f"[ASR Parse Error: {str(e)}]"
        else:
            # 调用失败，返回错误信息
            return f"[ASR API Error: {response.message if hasattr(response, 'message') else 'Unknown Error'}]"

    except Exception as e:
        return f"[System Error: {str(e)}]"
    finally:
        # 确保无论成功或失败，都清理临时文件
        if tmp_path and os.path.exists(tmp_path):
            os.remove(tmp_path)