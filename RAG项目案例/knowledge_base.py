#
#        知识库的基础服务代码    检查 保存 获取md5值

import os
#导入配置文件，获取配置信息
import config_data as config
#导入hashlib库，用于获取md5值
import hashlib
#导入Chroma库，用于向量存储
from langchain_chroma import Chroma
#导入DeepInfraEmbeddings库，用于向量获取
from langchain_community.embeddings import DeepInfraEmbeddings, DashScopeEmbeddings
#导入文本分割器库，用于将大文本分割成小文本
from langchain_text_splitters import RecursiveCharacterTextSplitter

from datetime import datetime

def check_md5(md5_str):
    """检查传入的md5字符串是否已经被处理过了
    :return False表示没有被处理过，True表示已经处理过
    """
    if not os.path.exists(config.md5_path):
        #if进入表示文件不存在，那肯定没有被处理过这个md5
        #创建文件，表示已经处理过这个md5
        open(config.md5_path, 'w', encoding='utf-8').close()
        return False
    else:
        for line in open(config.md5_path, 'r', encoding='utf-8').readlines():
            line = line.strip()  # 处理字符串前后的空格和回车

            if line == md5_str:
                return True  # 已处理过


        return False


def save_md5(md5_str: str):
    """将传入的md5字符串，记录到文件内保存"""
    with open(config.md5_path, 'a', encoding="utf-8") as f:
        f.write(md5_str + '\n')



def get_string_md5(input_str: str, encoding='utf-8'):
    """将传入的字符串转换为md5字符串"""
    # 将字符串转换为bytes字节数组
    str_bytes = input_str.encode(encoding=encoding)
    # 创建md5对象
    md5_obj = hashlib.md5()        # 得到md5对象
    md5_obj.update(str_bytes)      # 更新内容（传入即将要转换的字节数组）
    md5_hex = md5_obj.hexdigest()  # 得到md5的十六进制字符串
    return md5_hex


class KnowledgeBaseService(object):
    def __init__(self):
        # 如果文件夹不存在则创建，如果存在则跳过
        os.makedirs(config.persist_directory, exist_ok=True)

        #   self.chroma：Chroma 向量库实例
        self.chroma = Chroma(
            collection_name=config.collection_name, #数据库的表名
            embedding_function=DashScopeEmbeddings(model="text-embedding-v4"),
            persist_directory=config.persist_directory #数据库本地存储文件夹
        )  # 向量存储的实例 Chroma向量库对象

        #    self.spliter：文本分割器实例
        self.spliter = RecursiveCharacterTextSplitter(
            chunk_size=config.chunk_size,  # 分割后的文本段最大长度
            chunk_overlap=config.chunk_overlap,  # 连续文本段之间的字符重叠数量
            separators=config.separators,  # 自然段落划分的符号
            length_function=len,  # 使用Python自带的len函数做长度统计的依据
        )  # 文本分割器的对象

    def upload_by_str(self, data:str , filename):
        """将传入的字符串，进行向量化，存入向量数据库中"""
        # 先得到传入字符串的md5值
        md5_hex = get_string_md5(data)

        if check_md5(md5_hex):
            return "[跳过]内容已经存在知识库中"

#        如果内容长度超过阈值，则进行分割
        if len(data) > config.max_split_char_number:
            knowledge_chunks: list[str] = self.spliter.split_text(data)
        else:
            # 不分割，直接把原文放进列表`[data]`，保持格式统一
            knowledge_chunks = [data]

#        准备元数据
        metadata = {
            "source": filename, #记录来源文件名，方便追溯这段文本来自哪个文档
            "create_time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"), #记录创建时间
            "operator": "小曹", #记录操作人
        }

        self.chroma.add_texts(  # 内容就加载到向量库中了
            # iterable -> list \ tuple
            knowledge_chunks,
            metadatas=[metadata for _ in knowledge_chunks],
        )

        save_md5(md5_hex)
        return "[保存]内容已保存到知识库"

if __name__ == '__main__':
    service = KnowledgeBaseService()
    r = service.upload_by_str(data="周杰伦", filename="testfile")
    print(r)


