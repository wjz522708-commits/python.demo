import json, os
from langchain_community.chat_models import ChatTongyi
from langchain_core.messages import messages_from_dict, message_to_dict, BaseMessage
# message_to_dict: 单个消息对象（BaseMessage类实例） -> 字典
# messages_from_dict: [字典、字典...] -> [消息、消息...]

from langchain_core.chat_history import BaseChatMessageHistory, InMemoryChatMessageHistory
from typing import Sequence, List

from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import PromptTemplate
from langchain_core.runnables import RunnableWithMessageHistory


# ================== 修改重点：手写 __init__ 构造函数 ==================
class FileChatMessageHistory(BaseChatMessageHistory):
    def __init__(self, storage_path: str, session_id: str):
        self.storage_path = storage_path
        self.session_id = session_id

# 读取历史消息
    @property
    #装饰器，将方法转换为属性
    def messages(self) -> List[BaseMessage]:
        """读取文件，返回当前会话所有消息对象；文件不存在返回空列表"""
        try:
            file_path = os.path.join(self.storage_path, self.session_id)
            # 文件存在 → 读取文件
            with open(file_path, "r", encoding="utf-8") as f:
                messages_data = json.load(f)
                # json字典 → LangChain消息对象列表
                return messages_from_dict(messages_data)
        except FileNotFoundError:
            return []

# 添加消息
    def add_messages(self, messages: Sequence[BaseMessage]) -> None:
        #Sequence序列类型 → 列表类型
        """追加新消息，写入json文件"""
        # 获取已有历史消息
        all_messages = list(self.messages)
        # 追加新消息
        all_messages.extend(messages)
        # 消息对象 → 可序列化字典
        serialized = [message_to_dict(msg) for msg in all_messages]
        file_path = os.path.join(self.storage_path, self.session_id)
        # 自动创建文件夹，已存在不会报错
        os.makedirs(os.path.dirname(file_path), exist_ok=True)
        with open(file_path, "w", encoding="utf-8") as f:
            json.dump(serialized, f)

# 清空会话
    def clear(self) -> None:
        """清空当前会话消息，写入空列表[]"""
        file_path = os.path.join(self.storage_path, self.session_id)
        os.makedirs(os.path.dirname(file_path), exist_ok=True)
        with open(file_path, "w", encoding="utf-8") as f:
            json.dump([], f)






#----------------------------------------------------------------

def print_prompt(full_prompt):
    print("="*20, full_prompt.to_string(), "="*20)
    return full_prompt

model = ChatTongyi(model="qwen3-max")

prompt = PromptTemplate.from_template(
    "你需要根据对话历史回应用户问题。对话历史: {chat_history}。用户当前输入: {input}，请给出回应"
)

# 创建一个基础链
base_chain = prompt | print_prompt | model | StrOutputParser()



def get_history(session_id):
    return FileChatMessageHistory(
        storage_path="history", # 存储路径
        session_id=session_id # 当前会话ID
    )

# ------------包装基础链，增加消息记忆能力
conversation_chain = RunnableWithMessageHistory(

    base_chain,#被增强的基础的链
    get_history,# 获取历史记录
    input_messages_key="input",
    history_messages_key="chat_history"
)

if __name__ == '__main__':
    # 会话配置：指定会话ID user_001
    session_config = {"configurable": {"session_id": "user_001"}}

    # print(conversation_chain.invoke({"input": "小明有一只猫"}, session_config))
    # print(conversation_chain.invoke({"input": "小刚有两只狗"}, session_config))
    print(conversation_chain.invoke({"input": "共有几只宠物？"}, session_config))
