from openai.types import embedding_model
from sqlalchemy.orm.collections import collection

# vector_stores.py 配置参数
md5_path = "./md5.text"  # 记录文档md5的文件，用于判断文件是否变更，避免重复入库
collection_name = "rag"  # Chroma向量库集合名称，同一库可以多个collection隔离数据
persist_directory = "./chroma_db"  # 向量库持久化存储文件夹，向量与元数据保存在这里

# 文本分割器配置
chunk_size = 500  # 每个文档切片最大字符长度
chunk_overlap = 50  # 切片之间重叠字符数，保证上下文不被切断
separators = ["\n\n", "\n", "。", "，", "！", "？"," "]  # 文本切割分隔符，按优先级依次尝试切割，删掉空字符串防止单字符切片
max_split_char_number = 1000  # 文本分割的阈值，超过该长度才执行分割

top_k = 3  # 检索返回匹配的文档数量，召回top3最相似文档
#检索返回匹配的文档数量

# config_data.py
embedding_model_name = "text-embedding-v1"  # DashScope嵌入模型名称，用于文本转向量
chat_model_name = "qwen-max"  # 通义千问对话大模型名称，用于生成回答

session_config = {  # 创建会话配置字典
        "configurable": {  # 可配置参数块
            "session_id": "user_001",  # 设置会话id，当前用户标识为user_001
        }
    }
