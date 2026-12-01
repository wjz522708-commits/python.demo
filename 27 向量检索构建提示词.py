
from langchain_community.chat_models import ChatTongyi
from langchain_core.vectorstores import InMemoryVectorStore
from langchain_community.embeddings import DashScopeEmbeddings
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

# 1. 初始化通义千问对话大模型
model = ChatTongyi(model="qwen3-max")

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

# 3. 相似度检索：similarity_search，k=2 取出最相关的2条文档
result = vector_store.similarity_search(input_text, k=2)

# 循环拼接检索出来的文档内容，作为参考资料context
# 检索向量库，获取最相关的文档
reference_text = "["
for doc in result:
    reference_text += doc.page_content
reference_text += "]"



#构建链并执行链
# 打印当前完整prompt，再原样返回prompt，供链路继续往下传
def print_prompt(prompt):
    print(prompt.to_string())
    print("="*20)
    return prompt

# 构建LangChain链式管道 | 是管道操作符，前一个输出作为后一个输入
chain = prompt | print_prompt | model | StrOutputParser()

# 执行链，传入两个变量：input用户问题，context检索到的参考资料
res = chain.invoke({"input": input_text, "context": reference_text})
print(res)

