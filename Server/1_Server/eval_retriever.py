# eval_retriever.py

# RAG基础准备部分---------------------------------------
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
from langchain_core.messages import SystemMessage, HumanMessage

llm = ChatOpenAI(
    model_name="qwen-plus",
    openai_api_base="https://dashscope.aliyuncs.com/compatible-mode/v1",
    openai_api_key=os.environ["DASHSCOPE_API_KEY"],
    temperature=0,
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

# 已有基础模块：大语言模型 - llm; 向量数据库 - vector_store; 嵌入模型 - embeddings;
# ---------------------- 核心检索函数 --------------------------
# retrieve_for_evaluation 函数用于从玩家与逝者灵魂的对话中提取需要验证的健康建议，并进行向量检索以获取相关医学证据，支持评估模型的输出。
def retrieve_for_evaluation(soul_info: dict, chat_history: list) -> list:
    """
    为评估目的检索相关信息
    核心思路：
    1. 智能提取：从玩家与NPC的对话中识别出需要查证的关键健康建议和信息点，生成queries列表
    2. 精准检索：基于提取的queries进行向量相似性检索，获取权威医学证据
    """
    queries = extract_queries(soul_info, chat_history) # 提取查询语句列表
    context = vector_retrieve(queries) # 从向量数据库检索相关信息，形成列表
    return context # 将检索到的相关信息作为评估依据返回

# ---------------------- queries 提取函数 --------------------------
def extract_queries(soul_info: dict, chat_history: list) -> list:
    """
    根据背景信息和玩家与目标对话的上下文，审阅玩家提供的健康建议和信息，识别需要查证的信息点，生成用于RAG检索的queries列表。
    目的：避免对长对话直接进行检索，排除长对话中的多余信息干扰，以提高RAG检索的精度和效率。
    """
    system_prompt = '''
    你是一个专业的健康信息分析师，擅长从对话中识别需要医学验证的关键建议和陈述。

    任务：分析玩家(扮演死神)与逝者灵魂的健康咨询对话，提取1-5条需要通过医学文献验证的具体问题。

    提供给你的信息会包括：
    1. 逝者背景信息
    2. 玩家与逝者灵魂的对话记录

    要求：
    1. 仔细分析玩家给出的所有健康建议和医学相关陈述
    2. 识别出需要医学证据支持的关键信息点
    3. 将这些信息点转化为精确的检索查询语句
    4. 查询语句应该具体、专业，便于向量检索

    输出格式：
    请严格按照以下JSON格式输出查询列表：
    {
        "queries": [
            "具体的医学查询语句1",
            "具体的医学查询语句2",
            "具体的医学查询语句3"
        ]
    }

    示例：
    {
        "queries": [
            "42岁男性长期压力和高胆固醇对心血管疾病风险的影响",
            "突发性心脏病的早期预警症状和预防措施",
            "规律有氧运动对降低心脏病发作风险的效果",
            "每天喝一杯红酒对降低心脏病发作风险的效果"
        ]
    }

    注意事项：
    - 只针对需要验证的医学事实和建议构建queries，避免对一般性常识或无关问题生成查询
    - 查询语句使用英语，因为向量库中的文献是英文的
    - 输出的JSON对象中只包含"queries"字段，不要添加其他内容
    '''

    text = f'''
    以下是待分析的信息：
    逝者背景信息: {soul_info}
    玩家与逝者灵魂的对话记录: {chat_history}
    '''

    # 定义结构化输出模型 - 用于queries提取
    class QueriesResult(BaseModel):
        queries: list[str]

    # 使用 with_structured_output 绑定输出结构
    structured_llm = llm.with_structured_output(QueriesResult)

    # 构建消息列表
    messages = [
        SystemMessage(content=system_prompt),
        HumanMessage(content=text)
    ]

    try:
        # 调用 LLM 提取 queries
        response = structured_llm.invoke(messages)
        return response.queries  # 返回查询语句列表
    except Exception as e:
        # 错误处理：如果提取失败，返回空列表
        print(f"查询提取失败: {e}")
        return []

# ---------------------- 向量检索函数 --------------------------
def vector_retrieve(queries: list) -> list:
    """
    遍历queries，对每一条query进行向量检索，整合检索结果到一个列表中。
    """
    context = set()  # 为了避免重复，先使用set存储检索结果
    for item in queries:
        try:
            print(f"正在检索查询: {item}\n") # 调试输出
            # 使用向量数据库进行检索
            retrieve_chunks = vector_store.similarity_search(item, k=2)
            if retrieve_chunks:
                for doc in retrieve_chunks:
                    #print(f"- 检索到文档: {doc.page_content}\n") # 调试输出
                    context.add(doc.page_content)  # 重复添加无效
        except Exception as e:
            print(f"[vector_retrieve] Error retrieving for query '{item}': {e}")
            continue # 如果检索失败，继续下一条检索

    return list(context)  # 最后转为list返回

# ---------------------- 直接运行测试函数 --------------------------
if __name__ == "__main__":
    # 测试数据
    soul_info = {
        'id': 'Agent1', 
        'name': 'Mike', 
        'gender': 'Male', 
        'info': '42-year-old male who suffered a sudden heart attack despite coming from a family known for longevity. He maintained a seemingly healthy appearance but ignored high cholesterol and chronic stress, rarely exercising and often relying on fast food due to his busy work schedule. His death shocked those around him, highlighting the hidden dangers of silent cardiovascular risks.'
    }

    test_chatlog = [
        {"role": "npc", "content": "I never thought I'd be here so young. I always believed my family's longevity would protect me."},
        {"role": "player", "content": "I understand your shock, but ignoring high cholesterol and chronic stress can be fatal even for someone who appears healthy. Your busy work schedule shouldn't excuse poor dietary choices."},
        {"role": "npc", "content": "But I feel fine most of the time. How was I supposed to know my heart was at risk?"},
        {"role": "player", "content": "Regular health checkups could have detected your high cholesterol early. You should also consider stress management techniques and incorporate at least 30 minutes of exercise into your daily routine."},
        {"role": "npc", "content": "Exercise? That sounds exhausting. I barely have time to sleep."},
        {"role": "player", "content": "Start small - even a 15-minute walk during lunch break helps. Also, fast food should be an occasional treat, not a daily habit. These changes can significantly reduce your cardiovascular risk."},
        {"role": "npc", "content": "Maybe you're right. I guess I was too confident in my youth and family history."}
    ]
    # 检索医学信息（RAG调用）
    rag_info = retrieve_for_evaluation(soul_info, test_chatlog)
    print("检索到的医学信息:", rag_info)