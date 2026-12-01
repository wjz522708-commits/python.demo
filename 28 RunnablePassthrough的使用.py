
from langchain_community.chat_models import ChatTongyi
from langchain_core.vectorstores import InMemoryVectorStore
from langchain_community.embeddings import DashScopeEmbeddings
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

# 1. 初始化通义千问对话大模型
model = ChatTongyi(model="qwen3-max")

#构建链并执行链
# 打印当前完整prompt，再原样返回prompt，供链路继续往下传
def print_prompt(prompt):
    print(prompt.to_string())
    print("="*20)
    return prompt

# 2. 构造提示词模板（RAG核心！）
prompt = ChatPromptTemplate.from_messages(
    [
        ("system", "以我提供的已知参考资料为主，简洁和专业的回答用户问题。参考资料:{context}。"),
        ("user", "用户提问：{input}")
    ]
)

# 3. 初始化内存向量库，指定阿里云v4嵌入模型
vector_store = InMemoryVectorStore(embedding=DashScopeEmbeddings(model="text-embedding-v4"))

# 2. 往向量库添加文本片段（add_texts接收字符串列表list[str]）
vector_store.add_texts([
    "减肥就是要少吃多练",
    "在减脂期间吃东西很重要,清淡少油控制卡路里摄入并运动起来",
    "跑步是很好的运动哦"
])

# 用户提问
input_text = "怎么减肥？"

retriever = vector_store.as_retriever(search_kwargs={"k":2})


from langchain_core.documents import Document
from langchain_core.runnables import RunnablePassthrough

def format_func(docs: list[Document]):
    # 兜底：检索不到文档时返回提示文本
    if not docs:
        return "无相关参考资料"
    formatted_str = "["
    for doc in docs:
        formatted_str += doc.page_content
    formatted_str += "]"
    return formatted_str

# 构建RAG链
chain = (
    {"input": RunnablePassthrough(), "context": retriever | format_func} | prompt | print_prompt | model  | StrOutputParser()
)

res = chain.invoke(input_text)
print(res)
