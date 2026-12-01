#        向量存储服务

from langchain_chroma import Chroma  # 导入LangChain封装的Chroma向量数据库，用于向量存储与相似度检索
import config_data as config          # 导入项目配置文件，读取集合名、存储路径等配置参数

class VectorStoreService(object):     # 定义向量存储服务类，封装Chroma向量库相关操作
    def __init__(self, embedding):    # 类的构造方法，初始化向量库；参数embedding为文本嵌入模型
        """
        :param embedding: 嵌入模型的传入
        """
        self.embedding = embedding     # 将传入的嵌入模型保存为实例成员变量

        self.vector_store = Chroma(    # 创建Chroma向量库实例对象
            collection_name=config.collection_name, # 指定向量集合名称，用于区分不同文档库
            embedding_function=self.embedding,      # 设置向量化函数，使用传入的嵌入模型
            persist_directory=config.persist_directory, # 向量持久化本地目录，数据保存在磁盘
        )

    def get_retriever(self):           # 定义获取检索器的方法
        """返回向量检索器，方便加入chain"""
        # 修正语法错误，search_kwargs需要字典{k:数值}，k代表召回top-k条相关文档
        return self.vector_store.as_retriever(search_kwargs={"k": config.top_k})

# from langchain_chroma import Chroma  # 导入LangChain封装的Chroma向量数据库，用于向量存储与相似度检索
# import config_data as config          # 导入配置文件，读取数据库路径、切片参数等
# from langchain_text_splitters import RecursiveCharacterTextSplitter  # 递归文本分割器，用于知识库文本切片
# from langchain_community.document_loaders import TextLoader  # txt文本加载器
# import hashlib  # md5哈希，用来检测文件是否变更，避免重复入库
#
# class VectorStoreService(object):     # 向量存储服务封装类
#     def __init__(self, embedding):    # 构造函数，传入嵌入模型
#         """
#         :param embedding: DashScope嵌入模型实例
#         """
#         self.embedding = embedding     # 保存嵌入模型
#         self.vector_store = Chroma(    # 初始化Chroma向量数据库
#             collection_name=config.collection_name, # 集合名称
#             embedding_function=self.embedding,
#             persist_directory=config.persist_directory, # 持久化保存路径
#         )
#         self.md5_path = config.md5_path  # md5记录文件路径
#
#     def get_file_md5(self, file_path): # 计算文件md5哈希
#         hash_md5 = hashlib.md5()
#         with open(file_path, "rb") as f:
#             for chunk in iter(lambda: f.read(4096), b""):
#                 hash_md5.update(chunk)
#         return hash_md5.hexdigest()
#
#     def load_knowledge(self, txt_file_path): # 加载txt知识库，切片并写入向量库
#         new_md5 = self.get_file_md5(txt_file_path)
#         try:
#             with open(self.md5_path, "r", encoding="utf-8") as f:
#                 old_md5 = f.read().strip()
#         except:
#             old_md5 = ""
#         if new_md5 == old_md5:
#             print("文档无变更，跳过入库")
#             return
#         loader = TextLoader(txt_file_path, encoding="utf-8")
#         docs = loader.load()
#         splitter = RecursiveCharacterTextSplitter(
#             chunk_size=config.chunk_size,
#             chunk_overlap=config.chunk_overlap,
#             separators=config.separators
#         )
#         split_docs = splitter.split_documents(docs)
#         self.vector_store.add_documents(split_docs)
#         with open(self.md5_path, "w", encoding="utf-8") as f:
#             f.write(new_md5)
#         print("✅ 文档入库完成！")
#
#     def get_retriever(self):           # 获取检索器
#         """返回向量检索器，用于LCEL链路"""
#         return self.vector_store.as_retriever(search_kwargs={"k": config.top_k})




