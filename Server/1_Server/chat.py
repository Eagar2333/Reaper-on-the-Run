# chat.py
# ---------------------- 依赖 --------------------------
from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import BaseModel

from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages
from langchain_openai import ChatOpenAI
from typing_extensions import TypedDict
from typing import Annotated
import os

# ---------------------- 配置文件加载--------------------------
# 从外部文件加载 Agent 配置，避免硬编码
import json
from pathlib import Path
def load_agent_config():
    """从 contents/ 加载 Agent 配置，根据 GAME_LANG 环境变量选择中文或英文"""
    lang = os.environ.get("GAME_LANG", "en")
    if lang == "zh":
        config_path = Path(__file__).parent / "contents" / "agents_config_zh.json"
    else:
        config_path = Path(__file__).parent / "contents" / "agents_config_en.json"
    try:
        with open(config_path, "r", encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        raise RuntimeError(f"❌ Agent config file not found: {config_path}")
    except json.JSONDecodeError as e:
        raise RuntimeError(f"❌ Invalid JSON in agent config: {e}")
# 加载配置到全局变量(各 Agent 的系统提示和开场白)
AGENT_DATA = load_agent_config()
# ---------------------- 加载 level_info --------------------------
def load_level_info():
    """从 contents/level_info.json 加载关卡背景信息"""
    info_path = Path(__file__).parent / "contents" / "level_info.json"
    try:
        with open(info_path, "r", encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        raise RuntimeError(f"❌ Level info file not found: {info_path}")
    except json.JSONDecodeError as e:
        raise RuntimeError(f"❌ Invalid JSON in level info: {e}")

LEVEL_INFO = load_level_info()

# ---------------------- LangGraph 部分 --------------------------

class State(TypedDict):
    """对话状态：只维护消息列表，LangGraph 会自动追加。"""
    messages: Annotated[list, add_messages]

# 设置 LLM 节点
def chatbot_node(state: State):
    llm = ChatOpenAI(
        model_name="Moonshot-Kimi-K2-Instruct",
        openai_api_base="https://dashscope.aliyuncs.com/compatible-mode/v1",
        openai_api_key=os.environ["DASHSCOPE_API_KEY"],
        temperature=1,
        streaming=True,
    )
    response = llm.invoke(state["messages"])
    return {"messages": [response]}

# 创建图并编译成可执行对象
builder = StateGraph(State)
builder.add_node("chatbot", chatbot_node)
builder.add_edge(START, "chatbot")
builder.add_edge("chatbot", END)

memory = MemorySaver()
graph = builder.compile(checkpointer=memory)

# ---------------------- FastAPI 部分 --------------------------

chat_router = APIRouter()

class Msg(BaseModel):
    """前端请求体"""
    agent_id: str   # agent1 / agent2 / agent3 / agent4
    text: str       # 用户本次说的话
    thread_id: str  # 会话 id，用于区分不同的对话线程

@chat_router.get("/start-chat/{agent_id}")
async def start_chat(agent_id: str):
    """获取指定 Agent 的开场白"""
    agent_info = AGENT_DATA.get(agent_id)
    if not agent_info:
        raise HTTPException(status_code=404, detail="Agent not found")
    return {"greeting": agent_info["initial_greeting"]}

async def langgraph_stream(agent_id: str, text: str, thread_id: str):
    """
    根据 agent_id 选择系统提示，再按 (agent_id, thread_id) 隔离记忆。
    系统提示和开场白只在第一次对话时插入，避免冗余。
    """
    
    # 1. 用组合键隔离记忆
    unique_thread = f"{agent_id}_{thread_id}"
    config = {"configurable": {"thread_id": unique_thread}}

    # 2. 读当前对话历史
    snapshot = await graph.aget_state(config)
    messages = snapshot.values.get("messages", [])

    # 3. 如果历史为空，插入系统提示和开场白
    messages_to_send = []
    if not messages:
        agent_info = AGENT_DATA.get(agent_id)
        if not agent_info:
            # 在流式响应中处理错误可能比较棘手，这里简单地 yield 一个错误信息
            yield "Error: Agent configuration not found."
            return

        system_prompt = agent_info["system_prompt"]
        initial_greeting = agent_info["initial_greeting"]
        messages_to_send.append(("system", system_prompt))
        # 将开场白作为 'ai' 消息添加到历史记录中，以匹配前端
        messages_to_send.append(("ai", initial_greeting))

    messages_to_send.append(("user", text))

    # 4. 流式运行图
    async for chunk, _ in graph.astream(
        {"messages": messages_to_send},
        config,
        stream_mode="messages",
    ):
        if chunk.content:
            yield chunk.content  # 纯文本逐 token 推给前端

@chat_router.post("/chat")
async def chat(msg: Msg):
    """统一入口：前端 POST /chat"""
    return StreamingResponse(
        langgraph_stream(msg.agent_id, msg.text, msg.thread_id),
        media_type="text/plain; charset=utf-8"
    )

# ---------------------- 获取关卡 info --------------------------
@chat_router.get("/level-info")
async def get_all_level_info():
    """一次性返回所有关卡的背景信息"""
    return LEVEL_INFO  # 直接返回 { "Agent1": "...", "Agent2": "..." }