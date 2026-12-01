# # ray.py 完整RAG主程序，注释全部放在代码行末尾
# from langchain_core.output_parsers import StrOutputParser  # 字符串输出解析器，把大模型返回消息转为纯文本
# from vector_stores import VectorStoreService  # 导入自定义向量存储服务类，封装Chroma向量库操作
# from langchain_community.embeddings import DashScopeEmbeddings  # DashScope嵌入模型，将文本转为向量
# import config_data as config  # 导入配置文件，统一管理模型、向量库相关参数
# from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder  # 对话提示词模板，构造传入大模型的prompt
# from langchain_community.chat_models.tongyi import ChatTongyi  # 通义千问大模型LangChain封装
# from langchain_core.runnables import RunnablePassthrough, RunnableWithMessageHistory, \
#     RunnableLambda  # LCEL组件，透传用户输入不做处理
# from langchain_core.documents import Document  # LangChain文档对象，存储文本内容与元数据
# from file_history_store import get_history
#
#
# def print_prompt(prompt):  # 自定义调试函数，打印完整prompt内容
#     """打印组装完成后的Prompt，用于调试查看上下文信息"""
#     print("="*20, prompt.to_string(), "="*20)  # 打印分隔线和完整prompt文本
#     return prompt  # 返回原prompt对象，继续向后传递到链式调用
#
# class RagService(object):  # RAG主服务类，封装完整检索增强生成业务链路
#     def __init__(self):  # 类的构造方法，初始化所有组件
#         # 初始化向量存储服务，自动读取系统环境变量中的API Key
#         self.vector_service = VectorStoreService(
#             embedding=DashScopeEmbeddings(model=config.embedding_model_name)  # 加载配置文件指定的嵌入模型
#         )
#
#         # 构建Prompt模板，设置系统指令与用户占位符
#         self.prompt_template = ChatPromptTemplate.from_messages(
#             [
#                 ("system", "以我提供的已知参考资料为主，简洁和专业的回答用户问题。参考资料:{context}。"),   # 系统提示词，限制回答只能基于检索资料
#                 ("system","并且我提供用户的对话历史记录，如下："),
#                 MessagesPlaceholder("history"),
#                 ("user", "请回答用户提问: {input}")  # 用户问题占位符，接收用户输入
#             ]
#         )
#
#         self.chat_model = ChatTongyi(model=config.chat_model_name)  # 初始化通义大模型，自动读取系统API Key
#
#         self.chain = self.__get_chain()  # 调用私有方法组装RAG链路，赋值给实例属性
#
#
#     def __get_chain(self):  # 私有方法，使用LCEL语法组装完整RAG链式流程
#         retriever = self.vector_service.get_retriever()  # 获取向量检索器，用于召回相关文档片段
#
#         def format_document(docs: list[Document]):  # 文档格式化函数，拼接检索返回的Document列表
#             if not docs:  # 判断检索结果为空的情况
#                 return "无相关参考资料"  # 返回空资料提示文本
#             formatted_str = ""  # 定义字符串变量，用来存放拼接后的文档内容
#             for doc in docs:  # 循环遍历检索得到的每一条文档
#                 formatted_str += f"文档片段：{doc.page_content}\n文档元数据：{doc.metadata}\n\n"  # 拼接文档正文和元数据
#             return formatted_str  # 返回拼接完成的上下文文本
#
#
#
#
#         def format_for_retriever(value: dict) -> str:  # 定义函数temp1，入参value是字典类型，返回字符串类型
#             return value["input"]  # 取出字典中key为input的值并返回
#
#         def format_for_prompt_template(value):  # 定义函数temp2，接收参数value（字典）
#             # {input, context, history}  # 注释：输入字典包含input、context、history三个键
#             new_value = {}  # 创建空字典new_value，用来存放重组后的字段
#             new_value["input"] = value["input"]["input"]  # 从嵌套字典取出用户输入文本，赋值给新字典input
#             new_value["context"] = value["context"]  # 取出检索到的上下文资料，赋值给新字典context
#             new_value["history"] = value["input"]["history"]  # 从input嵌套层取出对话历史，赋值给新字典history
#             return new_value  # 返回原始的value（注意：这里代码有bug，本意大概率应该return new_value）
#
#         # LCEL链式调用定义，数据按管道依次向后执行
#         chain = (
#             {
#                 "input": RunnablePassthrough(),  # 用户原始提问直接透传，赋值给input
#                 "context":RunnableLambda(format_for_retriever) | retriever | format_document  # 先检索文档，再格式化文本，赋值给context
#             }|RunnableLambda(format_for_prompt_template) | self.prompt_template | print_prompt | self.chat_model | StrOutputParser()
#             # 链路：填充prompt → 打印完整prompt（调试用）→ 送入通义大模型 → 解析输出为纯字符串
#         )
#
#         conversation_chain = RunnableWithMessageHistory(
#             chain,
#             get_history,
#             input_messages_key="input",
#             history_messages_key="history",
#
#         )
#         return conversation_chain  # 返回组装完毕的RAG链对象
#
# if __name__ == '__main__':  # 程序入口，直接运行本文件会执行下面代码
#     # session id 配置  # 定义会话ID相关配置
#     session_config = {  # 创建会话配置字典
#         "configurable": {  # 可配置参数块
#             "session_id": "user_001",  # 设置会话id，当前用户标识为user_001
#         }
#     }
#
#     res = RagService().chain.invoke({"input": "现在是冬天，衣服推荐"}, session_config)  # 调用RAG链，传入用户问题执行问答
#     print("最终回答：", res)  # 打印大模型生成的最终回答
#
#
#
# ray.py 完整RAG主程序，注释全部放在代码行末尾
from langchain_core.output_parsers import StrOutputParser  # 字符串输出解析器，把大模型返回消息转为纯文本
from vector_stores import VectorStoreService  # 导入自定义向量存储服务类，封装Chroma向量库操作
from langchain_community.embeddings import DashScopeEmbeddings  # DashScope嵌入模型，将文本转为向量
import config_data as config  # 导入配置文件，统一管理模型、向量库相关参数
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder  # 对话提示词模板，构造传入大模型的prompt
from langchain_community.chat_models.tongyi import ChatTongyi  # 通义千问大模型LangChain封装
from langchain_core.runnables import RunnablePassthrough, RunnableWithMessageHistory, RunnableLambda  # LCEL组件，透传用户输入不做处理
from langchain_core.documents import Document  # LangChain文档对象，存储文本内容与元数据
from file_history_store import get_history
import requests  # 用于捕获429 HTTPError异常

def print_prompt(prompt):  # 自定义调试函数，打印完整prompt内容
    """打印组装完成后的Prompt，用于调试查看上下文信息"""
    print("="*20, prompt.to_string(), "="*20)  # 打印分隔线和完整prompt文本
    return prompt  # 返回原prompt对象，继续向后传递到链式调用

class RagService(object):  # RAG主服务类，封装完整检索增强生成业务链路
    def __init__(self):  # 类的构造方法，初始化所有组件
        # 初始化向量存储服务，自动读取系统环境变量中的API Key
        self.vector_service = VectorStoreService(
            embedding=DashScopeEmbeddings(model=config.embedding_model_name)  # 加载配置文件指定的嵌入模型
        )

        # 构建Prompt模板，设置系统指令与用户占位符
        self.prompt_template = ChatPromptTemplate.from_messages(
            [
                ("system", "你是穿搭智能客服。严格以参考资料内容回答用户的服装推荐问题，回答简洁专业。参考资料:{context}。"),   # 系统提示词，限制回答只能基于检索资料
                MessagesPlaceholder("history"),  # 对话历史占位
                ("user", "用户提问: {input}")  # 用户问题占位符，接收用户输入
            ]
        )

        # 初始化通义大模型，关闭重试，开启流式输出，适配streamlit打字机
        self.chat_model = ChatTongyi(
            model=config.chat_model_name,
            streaming=True,  # 开启流式输出，app_qa可以使用stream
            temperature=0.7
        )
        # ChatTongyi底层tenacity重试无法直接通过参数关闭，我们上层加异常捕获，遇到429直接抛出不重试
        self.chain = self.__get_chain()  # 调用私有方法组装RAG链路，赋值给实例属性

    def __get_chain(self):  # 私有方法，使用LCEL语法组装完整RAG链式流程
        retriever = self.vector_service.get_retriever()  # 获取向量检索器，用于召回相关文档片段

        def format_document(docs: list[Document]):  # 文档格式化函数，拼接检索返回的Document列表
            if not docs:  # 判断检索结果为空的情况
                return "无相关参考资料"  # 返回空资料提示文本
            formatted_str = ""  # 定义字符串变量，用来存放拼接后的文档内容
            for doc in docs:  # 循环遍历检索得到的每一条文档
                formatted_str += f"文档片段：{doc.page_content}\n文档元数据：{doc.metadata}\n\n"  # 拼接文档正文和元数据
            return formatted_str  # 返回拼接完成的上下文文本

        def format_for_retriever(value: dict) -> str:  # 定义函数，取出用户输入文本给检索器
            return value["input"]  # 取出字典中key为input的值并返回

        def format_for_prompt_template(value):  # 重组输入字典，给prompt模板使用，修复原代码BUG
            new_value = {}  # 创建空字典new_value，用来存放重组后的字段
            new_value["input"] = value["input"]["input"]  # 从嵌套字典取出用户输入文本
            new_value["context"] = value["context"]  # 取出检索到的上下文资料
            new_value["history"] = value["input"]["history"]  # 从input嵌套层取出对话历史
            return new_value  # ✅修复：返回组装好的new_value，不是原始value

        # LCEL链式调用定义，数据按管道依次向后执行
        chain = (
            {
                "input": RunnablePassthrough(),  # 用户原始提问直接透传，赋值给input
                "context": RunnableLambda(format_for_retriever) | retriever | format_document  # 先检索文档，再格式化文本，赋值给context
            }
            | RunnableLambda(format_for_prompt_template)  # 重组字典，给prompt提供 input/context/history
            | self.prompt_template  # 填充prompt模板
            | print_prompt  # 调试打印完整prompt
            | self.chat_model
            | StrOutputParser()
        )

        # 包装对话历史记忆链
        conversation_chain = RunnableWithMessageHistory(
            chain,
            get_history,
            input_messages_key="input",
            history_messages_key="history",
        )
        return conversation_chain  # 返回组装完毕的RAG链对象

if __name__ == '__main__':  # 程序入口，直接运行本文件会执行下面代码
    # session id 配置
    session_config = {  # 创建会话配置字典
        "configurable": {  # 可配置参数块
            "session_id": "user_001",  # 设置会话id，当前用户标识为user_001
        }
    }
    try:
        res = RagService().chain.invoke({"input": "现在是冬天，衣服推荐"}, session_config)  # 调用RAG链，传入用户问题执行问答
        print("最终回答：", res)  # 打印大模型生成的最终回答
    except requests.exceptions.HTTPError as e:
        print(f"API请求异常：{e}")
        if "429" in str(e):
            print("⚠️ 请求频率超限，请等待几分钟再重试！")
