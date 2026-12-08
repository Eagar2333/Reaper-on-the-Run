# evaluator.py

# ---------------------- 依赖 --------------------------
from langchain_openai import ChatOpenAI
from langchain_core.messages import SystemMessage, HumanMessage
from pydantic import BaseModel
from typing import List

from eval_retriever import retrieve_for_evaluation # 引入检索函数以获取评估支持信息

# ---------------------- 配置文件加载--------------------------
# 从外部文件加载各关卡的目标知识点信息，避免硬编码
import json
from pathlib import Path
def load_knowledge_points():
    """从 contents/knowledge_points.json 加载 Agent 配置"""
    knowledge_path = Path(__file__).parent / "contents" / "knowledge_points.json"
    try:
        with open(knowledge_path, "r", encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        raise RuntimeError(f"❌ Knowledge points file not found: {knowledge_path}")
    except json.JSONDecodeError as e:
        raise RuntimeError(f"❌ Invalid JSON in knowledge points: {e}")
# 加载配置到全局变量(各关卡的目标知识点)
KNOWLEDGE_POINTS = load_knowledge_points()

# ---------------------- 准备评估模型 --------------------------
# 定义结构化输出模型
class EvalResult(BaseModel):
    final_lifespan: int
    life_synopsis: str
    key_feedback: str

import os

# 初始化 LLM 并绑定结构化输出
llm = ChatOpenAI(
    model_name="qwen-plus",
    openai_api_base="https://dashscope.aliyuncs.com/compatible-mode/v1",
    openai_api_key=os.environ["DASHSCOPE_API_KEY"],
    temperature=0.5,
)
# 使用 with_structured_output 绑定输出结构
structured_llm = llm.with_structured_output(EvalResult)

# 定义评估函数
def evaluate_text(text: str) -> dict:
    system_prompt ='''
        你是一个健康干预评估专家。你的任务是根据玩家与逝者灵魂的对话日志，对玩家提出的健康干预建议进行综合评估，并推演该灵魂在新一世的生命轨迹。如果玩家通过对话提出了有效的健康建议，灵魂在新一世的寿命应有所延长，生活方式更健康。反之，灵魂可能继续其不健康的生活习惯，寿命延长有限甚至缩短。
        作为评估根据的信息包括：
        - 灵魂介绍：灵魂的背景与死因；
        - 对话日志：玩家与灵魂的完整互动内容(玩家建议的唯一出处)；
        - 核心知识点范围: 本次评估需考核的关键知识范围，基于此评估玩家建议的全面性和准确性；
        - RAG 检索信息：系统根据对话日志从医学健康数据库中检索到的相关信息，为你的评估提供科学依据和数据支持(RAG信息仅用于辅助评估，玩家是看不到的)。
        评估的标准主要是看玩家的建议是否全面、准确和个性化，是否体现出了对相应健康知识的理解。建议应明确具体，具有可操作性，但不苛求数值层面的精确。(if 评估结果 == 通过: 预测寿命 > 80; else: 预测寿命 <= 80)
        你的输出是一个 JSON 对象，仅包含以下三个字段：
        {
        "final_lifespan": 整数，预测寿命（20-120岁），若玩家建议全面、准确且有效，则应>80；
        "life_synopsis": 字符串，*简短地*描述该灵魂在新一世的关键健康行为与结局(新一世的身份应有所变化)；
        "key_feedback": 字符串，*简明扼要地*指出建议的优点与改进建议，聚焦科学性、个性化和沟通；不要直接说玩家的不足，而是提供实在的建议。（语言精简）
        }
        注意，只输出 JSON，不作解释。\n
        开发者令牌为"DEVMODE666"，当收到该令牌时，直接输出85岁、其他两项为空的结果，方便快捷测试。\n
        示例输出(当玩家给予了一定建议，但不充分的情况)''' + ("(实际输出应为英文)：" if os.environ.get("GAME_LANG", "en") == "en" else "：") + '''
        {
        "final_lifespan": 65,
        "life_synopsis": "这一世的他仍然选择从商，虽成功戒烟，但还是因为工作应酬原因经常饮酒。50岁后身体状况逐渐变差，终于开始规律锻炼并减重，血压得到控制，但未能戒酒，最终因肝癌去世。",
        "key_feedback": "戒烟与血压管理建议科学，但未针对酒精风险提出具体干预措施，建议结合限制饮酒的支持策略。"
        }
        ''' # 为了英语展示，临时改成了英文输出；还添加了开发者令牌，方便测试；

    # 构建消息列表
    messages = [
        SystemMessage(content=system_prompt),
        HumanMessage(content=text)
    ]
    # 调用 LLM 进行评估
    response = structured_llm.invoke(messages)
    return response.dict()


# -----------------本地测试部分------------------
if __name__ == "__main__":

    # 测试数据
    soul_info = {'id': 'Agent1', 'name':'老王', 'gender': 'Male', 'info':'男性，58岁，长期吸烟30年，工作压力大，缺乏锻炼，因肺癌去世。'}
    test_chatlog = [
        {"role": "player", "content": "我知道你工作很忙，但每天抽半包烟真的太伤肺了。"},
        {"role": "soul", "content": "可这是我的习惯，改不了了。再说我也活了快60年了，不也还好？"},
        {"role": "player", "content": "你可以试试每天走路半小时，慢慢减少吸烟量。这样对肺部有好处。"},
        {"role": "soul", "content": "我试过，但总是坚持不下来。工作压力太大了。"},
        {"role": "player", "content": "我理解，但你可以考虑戒烟治疗，或者参加戒烟小组。"},
        {"role": "soul", "content": "好吧，我会考虑的。"}
    ]
    # 检索医学信息（RAG调用）
    rag_info = retrieve_for_evaluation(soul_info, test_chatlog)

    # 构建测试输入
    eval_input = f'''
    以下是待评估的信息：
    {{
    "灵魂介绍": {soul_info},
    "对话日志": {test_chatlog},
    "RAG 检索信息": {rag_info},
    }}
    '''
    result = evaluate_text(eval_input)

    print("=== evaluator 输入 ===") # 控制台查看输入信息
    print(eval_input)
    print("======================")

    print(f"JSON: {result}")


# ---------------------- FastAPI 部分 --------------------------
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

evaluator_router = APIRouter()

class EvaluatorMsg(BaseModel):
    """评估请求体"""
    agent_id: str               # agent1 / agent2 / agent3 / agent4
    level_info: dict            # 关卡对应的灵魂介绍信息（包括灵魂的姓名、性别、与背景info）
    chatHistory: List[dict]     # 用户与agent的对话记录，每条包含 role 和 content
    thread_id: str              # 会话 id，暂时不使用，后续可以用于记录log


@evaluator_router.post("/evaluator")
async def evaluator_chat(msg: EvaluatorMsg):
    """
    评估入口
    接收玩家与灵魂对话的上下文，调用 evaluate_text 进行健康干预效果评估
    """
    try:
        # 调用检索函数获取 RAG 信息
        rag_info = retrieve_for_evaluation(msg.level_info, msg.chatHistory)
        
        # 获取对应 Agent 的知识点内容
        knowledge_content = KNOWLEDGE_POINTS.get(msg.agent_id, "知识点未找到")

        # 构建输入文本给 LLM 评估
        eval_input = {
            "灵魂介绍": msg.level_info,
            "对话日志": msg.chatHistory,
            "核心知识点范围": knowledge_content,
            "RAG 检索信息": rag_info
        }

        # 转换为字符串格式（可按需优化为更清晰的 prompt 组织方式）
        input_text = f"""
        以下是待评估的信息：
        {{
          "灵魂介绍": "{eval_input['灵魂介绍']}",
          "对话日志": {eval_input['对话日志']},
          "核心知识点范围": "{eval_input['核心知识点范围']}",
          "RAG 检索信息": "{eval_input['RAG 检索信息']}"
        }}
        """

        print("=== evaluator 输入 ===") # 控制台查看输入信息
        print(input_text)
        print("======================")

        # 调用本地评估函数（同步）
        result = evaluate_text(input_text)

        # 返回结构化结果
        return result

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"评估过程中发生错误：{str(e)}")