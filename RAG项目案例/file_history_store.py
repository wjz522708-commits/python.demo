# ================== 修改重点：手写 __init__ 构造函数 ==================
import os  # 导入os模块，用于文件路径拼接、文件夹创建等文件操作
import json  # 导入json模块，实现消息的序列化与反序列化保存
from typing import Sequence  # 导入Sequence类型注解，代表消息序列（列表）
from langchain_core.chat_history import BaseChatMessageHistory  # 导入LangChain对话历史基类，继承实现自定义历史存储
from langchain_core.messages import BaseMessage, message_to_dict, messages_from_dict  # 导入消息基类、消息转字典、字典还原消息对象工具

def get_history(session_id):
    # 工厂函数，根据会话id返回FileChatMessageHistory实例，对外快速获取会话历史对象
    return FileChatMessageHistory(
        storage_path="./chat_history", # 存储路径，所有会话文件放在chat_history文件夹下
        session_id=session_id # 当前会话唯一标识，一个session_id对应一个对话文件
    )

class FileChatMessageHistory(BaseChatMessageHistory):  # 继承LangChain自带的对话历史抽象基类
    def __init__(self, storage_path: str, session_id: str):
        self.storage_path = storage_path  # 保存消息文件的根目录
        self.session_id = session_id  # 当前对话的会话编号，作为文件名区分不同用户对话

    @property  # 装饰器，把这个方法变成属性，调用时不用加()，直接访问.messages
    def messages(self) -> list[BaseMessage]:
        """读取文件，返回当前会话所有消息对象；文件不存在返回空列表"""
        try:
            file_path = os.path.join(self.storage_path, self.session_id)  # 拼接得到当前会话消息文件完整路径
            # 文件存在 → 读取文件
            with open(file_path, "r", encoding="utf-8") as f:  # 只读方式打开json文件，utf-8防止中文乱码
                messages_data = json.load(f)  # 读取json文件内容，转为python字典列表
                # json字典 → LangChain消息对象列表
                return messages_from_dict(messages_data)  # 将字典格式消息还原成LangChain的Message对象
        except FileNotFoundError:  # 捕获文件不存在异常（新用户第一次对话，还没有历史文件）
            return []  # 文件不存在，返回空消息列表

    def add_messages(self, messages: Sequence[BaseMessage]) -> None:
        #Sequence序列类型 → 列表类型，接收多条消息
        """追加新消息，写入json文件"""
        # 获取已有历史消息
        all_messages = list(self.messages)  # 读取当前已经保存的历史消息
        # 追加新消息
        all_messages.extend(messages)  # 把新传入的消息追加到消息列表末尾
        # 消息对象 → 可序列化字典
        serialized = [message_to_dict(msg) for msg in all_messages]  # 遍历所有消息，转为字典，方便json存储
        file_path = os.path.join(self.storage_path, self.session_id)  # 拼接消息文件路径
        # 自动创建文件夹，已存在不会报错
        os.makedirs(os.path.dirname(file_path), exist_ok=True)  # 父目录不存在就创建，exist_ok=True避免重复创建报错
        with open(file_path, "w", encoding="utf-8") as f:  # 写模式打开文件，覆盖原有内容写入最新消息
            json.dump(serialized, f)  # 将消息字典列表写入json文件持久化

    def clear(self) -> None:
        """清空当前会话消息，写入空列表[]"""
        file_path = os.path.join(self.storage_path, self.session_id)  # 获取当前会话消息文件路径
        os.makedirs(os.path.dirname(file_path), exist_ok=True)  # 保证存储目录一定存在
        with open(file_path, "w", encoding="utf-8") as f:  # 打开文件写入
            json.dump([], f)  # 直接写入空列表，清空该会话全部历史消息
