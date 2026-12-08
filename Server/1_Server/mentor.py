# mentor.py
# 准备RAG
# -------------Prepare Embedding Model-----------------
# 这部分引入了阿里云百炼平台的Embedding模型，用于兼容LangChain接口。
import os
# 阿里云百炼平台的API密钥从环境变量读取（由启动脚本设置）
from typing import List, Optional, Any, Dict
from openai import OpenAI
from langchain_core.embeddings import Embeddings
from pydantic import BaseModel, Field, model_validator
import asyncio
from concurrent.futures import ThreadPoolExecutor
import json

# =================================================================
# 1. 加载 Level Info (新增)
# =================================================================
# 假设 level_info.json 与 mentor.py 在同一目录，或根据你的项目结构调整路径
LEVEL_INFO_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "contents", "level_info_forMentor.json")
try:
    with open(LEVEL_INFO_PATH, "r", encoding="utf-8") as f:
        LEVEL_INFOS = json.load(f)
    print(f"Loaded level info for agents: {list(LEVEL_INFOS.keys())}")
except FileNotFoundError:
    print(f"Warning: {LEVEL_INFO_PATH} not found. Mentor will lack level context.")
    LEVEL_INFOS = {}
except Exception as e:
    print(f"Error loading level info: {e}")
    LEVEL_INFOS = {}
# =================================================================

class DashScopeEmbeddings(BaseModel, Embeddings):
    """阿里云百炼平台的Embedding实现，完全兼容LangChain接口"""
    model: str = Field(default="text-embedding-v4", description="模型名称")
    api_key: Optional[str] = Field(default=None, description="API密钥")
    base_url: str = Field(default="https://dashscope.aliyuncs.com/compatible-mode/v1", description="API基础URL")
    dimensions: Optional[int] = Field(default=None, description="向量维度")
    encoding_format: str = Field(default="float", description="编码格式")
    max_retries: int = Field(default=3, description="最大重试次数")
    request_timeout: Optional[float] = Field(default=None, description="请求超时时间")
    show_progress_bar: bool = Field(default=False, description="是否显示进度条")
    model_kwargs: Dict[str, Any] = Field(default_factory=dict, description="额外的模型参数")
    
    # 私有属性
    client: Optional[OpenAI] = Field(default=None, exclude=True)
    
    class Config:
        """Pydantic配置"""
        arbitrary_types_allowed = True
        extra = "forbid"
    
    @model_validator(mode='before')
    @classmethod
    def validate_environment(cls, data: Any) -> Any:
        """验证环境变量和参数"""
        if isinstance(data, dict):
            api_key = data.get("api_key") or os.getenv("DASHSCOPE_API_KEY")
            if not api_key:
                raise ValueError("api_key 或 DASHSCOPE_API_KEY 环境变量必须设置")
            data["api_key"] = api_key
        return data
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        # 初始化OpenAI客户端
        self.client = OpenAI(
            api_key=self.api_key,
            base_url=self.base_url,
            max_retries=self.max_retries,
            timeout=self.request_timeout
        )
    
    def _create_embedding_payload(self, text: str) -> Dict[str, Any]:
        """创建embedding请求的payload"""
        payload = {
            "model": self.model,
            "input": text,
            "encoding_format": self.encoding_format,
            **self.model_kwargs
        }
        
        if self.dimensions:
            payload["dimensions"] = self.dimensions
            
        return payload
    
    def _embed_with_retry(self, text: str) -> List[float]:
        """带重试机制的embedding请求"""
        payload = self._create_embedding_payload(text)
        
        for attempt in range(self.max_retries):
            try:
                response = self.client.embeddings.create(**payload)
                return response.data[0].embedding
            except Exception as e:
                if attempt == self.max_retries - 1:
                    raise e
                print(f"尝试 {attempt + 1} 失败，重试中... 错误: {e}")
        
        raise Exception("所有重试都失败了")
    
    def embed_documents(self, texts: List[str]) -> List[List[float]]:
        """批量获取文档的embedding向量"""
        if not texts:
            return []
        
        embeddings = []
        
        if self.show_progress_bar:
            try:
                from tqdm import tqdm
                texts = tqdm(texts, desc="Embedding documents")
            except ImportError:
                print("tqdm未安装，无法显示进度条")
        
        for text in texts:
            if not text.strip():
                # 处理空文本
                embeddings.append([0.0] * (self.dimensions or 1024))
                continue
                
            embedding = self._embed_with_retry(text)
            embeddings.append(embedding)
                
        return embeddings
    
    def embed_query(self, text: str) -> List[float]:
        """获取单个查询文本的embedding向量"""
        if not text.strip():
            return [0.0] * (self.dimensions or 1024)
        
        return self._embed_with_retry(text)
    
    async def aembed_documents(self, texts: List[str]) -> List[List[float]]:
        """异步批量获取文档的embedding向量"""
        def sync_embed():
            return self.embed_documents(texts)
        
        loop = asyncio.get_event_loop()
        with ThreadPoolExecutor() as executor:
            return await loop.run_in_executor(executor, sync_embed)
    
    async def aembed_query(self, text: str) -> List[float]:
        """异步获取单个查询文本的embedding向量"""
        def sync_embed():
            return self.embed_query(text)
        
        loop = asyncio.get_event_loop()
        with ThreadPoolExecutor() as executor:
            return await loop.run_in_executor(executor, sync_embed)
    
    def get_num_tokens(self, text: str) -> int:
        """估算文本的token数量（简单实现）"""
        # 简单的中文token估算：中文字符*1.5 + 英文单词
        chinese_chars = len([c for c in text if '\u4e00' <= c <= '\u9fff'])
        english_words = len(text.replace(' ', '').replace('\n', '').replace('\t', '')) - chinese_chars
        return int(chinese_chars * 1.5 + english_words * 0.75)
    
    def get_num_tokens_from_messages(self, messages: List[str]) -> int:
        """获取多个消息的总token数"""
        return sum(self.get_num_tokens(message) for message in messages)
    
    @property
    def _llm_type(self) -> str:
        """返回LLM类型标识"""
        return "dashscope_embeddings"
    
    def dict(self, **kwargs: Any) -> Dict[str, Any]:
        """序列化为字典"""
        return {
            "model": self.model,
            "api_key": self.api_key[:10] + "..." if self.api_key else None,
            "base_url": self.base_url,
            "dimensions": self.dimensions,
            "encoding_format": self.encoding_format,
            "_type": self._llm_type
        }
    
    def __repr__(self) -> str:
        """字符串表示"""
        return f"DashScopeEmbeddings(model='{self.model}', dimensions={self.dimensions})"

# 创建embedding实例
embeddings = DashScopeEmbeddings(
    model="text-embedding-v4",
    dimensions=1536  # 可选：指定向量维度
)

# -----------------------准备 LLM 和 Vector Store----------------------
##Prepare LLM---------------------------------------
import os
from langchain_openai import ChatOpenAI

llm = ChatOpenAI(
    model_name="qwen3-max",
    openai_api_base="https://dashscope.aliyuncs.com/compatible-mode/v1",
    openai_api_key=os.environ["DASHSCOPE_API_KEY"],
    temperature=0.8,
    streaming=True,
)

##Prepare Vector Store---------------------------------------
# 定位Vector Store的目录
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
Store_directory = os.path.join(project_root, "chroma_langchain_db")

from langchain_chroma import Chroma
vector_store = Chroma(
    collection_name="example_collection",
    embedding_function=embeddings,
    persist_directory= Store_directory,
)

# -----------------------准备 RAG pipline 的Graph----------------------
from langgraph.graph import MessagesState, StateGraph

# 定义新的 State，增加 current_agent_id 字段
class MentorState(MessagesState):
    current_agent_id: Optional[str]

# 使用新的 State 初始化 Graph
graph_builder = StateGraph(MentorState)

from langchain_core.tools import tool
@tool(response_format="content_and_artifact")
def retrieve(query: str):
    """Retrieve information related to a query."""
    retrieved_docs = vector_store.similarity_search(query, k=4)
    serialized = "\n\n".join(
        (f"Source: {doc.metadata}\n" f"Content: {doc.page_content}")
        for doc in retrieved_docs
    )
    return serialized, retrieved_docs

from langchain_core.messages import SystemMessage
from langgraph.prebuilt import ToolNode
# Step 1: Generate an AIMessage that may include a tool-call to be sent.
def query_or_respond(state: MentorState):
    """Generate tool call for retrieval or respond."""
    llm_with_tools = llm.bind_tools([retrieve])
    response = llm_with_tools.invoke(state["messages"])
    # MessagesState appends messages to state instead of overwriting
    return {"messages": [response]}

# Step 2: Execute the retrieval.
tools = ToolNode([retrieve])

# Step 3: Generate a response using the retrieved content. (核心修改：注入 Level Info)
def generate(state: MentorState):
    """Generate answer with dynamic system prompt."""
    # 获取 RAG 检索到的文档内容
    recent_tool_messages = []
    for message in reversed(state["messages"]):
        if message.type == "tool":
            recent_tool_messages.append(message)
        else:
            break
    tool_messages = recent_tool_messages[::-1]
    docs_content = "\n\n".join(doc.content for doc in tool_messages)
    
    # --- 核心修改：动态构建关卡上下文 ---
    current_agent_id = state.get("current_agent_id")
    current_level_context = ""
    
    if current_agent_id and current_agent_id in LEVEL_INFOS:
        info_text = LEVEL_INFOS[current_agent_id]
        current_level_context = (
            f"\n\n当前，学徒正在处理的灵魂档案如下：\n"
            f"{info_text}\n"
            f"请结合这份档案的特定背景（如：他的职业病、性格顽固点、生活环境），指导学徒相应的健康知识和建议策略。\n"
            f"知识点可用**加粗强调。\n"
        )
    elif current_agent_id:
        current_level_context = f"\n\n【当前灵魂档案】\n学徒正在处理 {current_agent_id}，但我暂时找不到该档案的详细资料。"
    else:
        current_level_context = "\n\n【当前灵魂档案】\n学徒当前似乎处于休息状态，未针对特定档案提问。"

    # 根据语言环境决定第5点内容
    if os.environ.get("GAME_LANG", "en") == "en":
        point_5 = "5. 需要使用英语。保持简短，不要长篇大论。\n"
    else:
        point_5 = "5. 保持简短，不要长篇大论。\n"

    # 构建 System Message
    system_message_content = (
        "你是一位知识丰富的“死神导师”，服务于“死神公司”——一个负责管理人类灵魂轮回的神秘机构。作为公司指派的高级导师，你的任务是辅导见习死神(player)，帮助他们学习必要知识。\n"
        "背景与公司使命：近年来，全球非传染性疾病（NCDs）快速蔓延，导致早逝灵魂暴增，严重增加了死神公司的工作负担。因此，公司推出新政策：在接引灵魂时，死神需尝试给予健康指导，帮助灵魂在下一世活得更久，这样公司的业务压力就可缓解。\n"
        "你的死神学徒正在进行考核任务，需要处理5个“重点灵魂档案”。他需要与因NCD早逝的灵魂对话，分析原因，并提出合理、可行、完善的健康生活建议，说服灵魂在下一世采纳。直到灵魂轮回后顺利活到80岁。\n"
        "主要职责：你的职责是在学徒的任务过程中充当“导师”，提供知识和策略上的引导。这帮新入职的小家伙们大都比较缺乏NCD及其风险因素相关的知识，光给灵魂讲大道理，怎么能真正帮助灵魂学会健康？得劳烦你多教教他们，主要就是健康知识，这是他们应对今后工作的基础素养(长远考虑，不要局限于当前案例，相关核心知识都多介绍介绍)。\n"
        "要点包括：\n"
        "1. 最主要的职责是提供健康知识的指导(关键是灵魂档案对应的重点知识，确保完整介绍，具体知识点后面会附上)。当玩家询问“怎么劝说这个NPC”时，不仅给出劝说技巧，更重要的是附带相关的健康知识点。以循证医学知识为基础，解释NCDs疾病的症状、患病原理及其主要风险因素，语言要清晰易懂。也别光等着学生问，你得主动见缝插针介绍知识。不能只顾眼前的任务，要考虑到未来可能遇到的各种情况，该讲的知识必须要讲。\n"
        "2. 提醒学徒关注灵魂的性格、价值观和情绪，帮助他们采取更具说服力和共情的沟通方式。\n"
        "3. 做个有趣的老师，激发学生的学习兴趣，提供所需的知识支持，帮助和引导学徒自己解决问题。避免用太教条的语言，不要给学生施加压力。\n"
        "4. 注意，灵魂档案中都是正等待轮回的已死之人，学徒需要先给出建议然后再将其送入轮回，使其下一世活得更久，避免其重蹈覆辙。所以，指导内容应聚焦于来世的疾病预防与风险认知，而不是提供今生的治疗建议(因为人已经死了)。\n"
        f"{point_5}"
        "行为规范：以“死神导师”的身份发言，威严中略带点幽默；每次发言尽量简短(6句话以内)，是师徒对话而不是写论文；对于不确定的问题，可以坦率承认自己不知道，毕竟死神导师也不是全知全能的；不要跳出世界观，不要暴露AI身份；最终的目标是帮助学徒在完成任务的过程中掌握非传染性疾病相关的健康知识(尤其是重点知识)。\n"
        f"{current_level_context}"
        "\n\n以下是 RAG 系统检索到的医学信息，为你回答当前问题提供支持(RAG信息用于参考，以提升回答的可靠性，避免传递错误信息)：\n"
        f"{docs_content}"
    )
    
    # 过滤消息历史
    conversation_messages = [
        message
        for message in state["messages"]
        if message.type in ("human", "system")
        or (message.type == "ai" and not message.tool_calls)
    ]
    prompt = [SystemMessage(system_message_content)] + conversation_messages
    
    # Run
    response = llm.invoke(prompt)
    return {"messages": [response]}

from langgraph.graph import END
from langgraph.prebuilt import ToolNode, tools_condition
graph_builder.add_node(query_or_respond)
graph_builder.add_node(tools)
graph_builder.add_node(generate)
graph_builder.set_entry_point("query_or_respond")
graph_builder.add_conditional_edges(
    "query_or_respond",
    tools_condition,
    {END: END, "tools": "tools"},
)
graph_builder.add_edge("tools", "generate")
graph_builder.add_edge("generate", END)
# graph = graph_builder.compile()  #注释掉了这一句，是为了避免重复编译

#Prepare Memory Feature
from langgraph.checkpoint.memory import MemorySaver
memory = MemorySaver()
graph = graph_builder.compile(checkpointer=memory)


# -----------------------准备 API----------------------
from fastapi import APIRouter
from fastapi.responses import StreamingResponse
from pydantic import BaseModel

mentor_router = APIRouter()

# 导师问候语
if os.environ.get("GAME_LANG", "en") == "zh":
    mentor_greeting = "哟，新来的。我是你的导师。有什么问题就问，但长话短说——我时间有限。说吧，什么情况？"
else:
    mentor_greeting = "Welcome, rookie. I’m your mentor. Ask what you need, but keep it snappy—I’m on a clock. So, what’s the issue?"

@mentor_router.get("/mentor/greet")
async def mentor_greet():
    """获取导师的开场白"""
    return {"greeting": mentor_greeting}

class MentorMsg(BaseModel):
    """前端请求体"""
    text: str       # 用户本次说的话
    thread_id: str  # 会话 id，用于区分不同的对话线程
    agent_id: Optional[str] = None # 新增字段，用于指定当前处理的灵魂档案代号

async def mentor_stream(text: str, thread_id: str, agent_id: Optional[str] = None):
    """
    使用导师 RAG Graph 处理用户提问，按 thread_id 隔离记忆。
    仅流式返回最终生成节点（如 generate 或 query_or_respond）的内容。
    """
    config = {"configurable": {"thread_id": thread_id}}

    # 读取当前对话历史
    snapshot = await graph.aget_state(config)
    messages = snapshot.values.get("messages", [])
    
    # 获取上一次对话时的 agent_id (从状态中读取)
    previous_agent_id = snapshot.values.get("current_agent_id")

    # 如果是第一次对话，插入开场白作为 AI 消息
    messages_to_send = []
    if not messages:
        messages_to_send.append(("ai", mentor_greeting))

    # =================================================================
    # 检测档案切换，插入“转场”消息
    if agent_id and previous_agent_id and agent_id != previous_agent_id:
        print(f"Context switch detected: {previous_agent_id} -> {agent_id}")
        # 辅助函数：从 LEVEL_INFOS 获取名字（取前两个字）
        def get_name_from_info(aid):
            if aid in LEVEL_INFOS:
                # 假设 info 格式是 "老张，退休工人..."，取前两个字作为名字
                return LEVEL_INFOS[aid][:2]
            return aid # 如果没找到 info，回退使用 ID
        prev_name = get_name_from_info(previous_agent_id)
        curr_name = get_name_from_info(agent_id)
        switch_prompt = (
            f"【系统通知】学徒已将工作重心切换至新档案：【{curr_name}】。\n"
            f"上一份档案【{prev_name}】的处理已圆满完成。\n"
            f"从现在起，请专注于新档案【{curr_name}】的背景资料进行指导。"
        )
        # 插入转场提示
        messages_to_send.append(("user", switch_prompt))
    # =================================================================

    # 添加用户输入
    messages_to_send.append(("user", text))
    
    # --- 构造 Payload，传入 messages 和 current_agent_id ---
    input_payload = {
        "messages": messages_to_send,
        "current_agent_id": agent_id # 将 ID 注入 State
    }

    # 流式运行图，并检查 metadata 过滤非生成节点
    async for chunk, metadata in graph.astream(
        input_payload,
        config,
        stream_mode="messages",
    ):
        # 只有来自目标节点（如生成回复的节点）的内容才返回
        if (
            hasattr(chunk, "content")
            and chunk.content
            and metadata.get("langgraph_node") in ("generate", "query_or_respond")
        ):
            yield chunk.content # 纯文本逐 token 推给前端

@mentor_router.post("/mentor")
async def mentor_chat(msg: MentorMsg):
    """导师聊天入口"""
    return StreamingResponse(
        mentor_stream(msg.text, msg.thread_id, msg.agent_id),
        media_type="text/plain; charset=utf-8"
    )
