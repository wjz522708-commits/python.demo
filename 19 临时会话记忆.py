from langchain_community.chat_models.tongyi import ChatTongyi
# 创建一个内存中的聊天历史记录
from langchain_core.chat_history import InMemoryChatMessageHistory
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import PromptTemplate
# 创建一个新链，增加消息历史记录
from langchain_core.runnables.history import RunnableWithMessageHistory

# 打印提示词
def print_prompt(full_prompt):
    print("="*20, full_prompt.to_string(), "="*20)
    return full_prompt




model = ChatTongyi(model="qwen3-max")

prompt = PromptTemplate.from_template(
    "你需要根据对话历史回应用户问题。对话历史: {chat_history}。用户当前输入: {input}，请给出回应"
)

# 创建一个基础链
base_chain = prompt | print_prompt | model | StrOutputParser()





# ------------存储所有会话的历史记录，key = session_id
chat_history_store = {}

def get_history(session_id):
    if session_id not in chat_history_store:
        # 新建内存会话历史
        # 刚运行时没有历史记录就创建一个InMemoryChatMessageHistory对象
        chat_history_store[session_id] = InMemoryChatMessageHistory()

    return chat_history_store[session_id]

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

    print(conversation_chain.invoke({"input": "小明有一只猫"}, session_config))
    print(conversation_chain.invoke({"input": "小刚有两只狗"}, session_config))
    print(conversation_chain.invoke({"input": "共有几只宠物？"}, session_config))
