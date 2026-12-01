from langchain_core.output_parsers import StrOutputParser # 解析器导入
from langchain_core.prompts import PromptTemplate
from langchain_community.chat_models.tongyi import ChatTongyi
from langchain_core.messages import AIMessage

# 创建字符串解析器
parser = StrOutputParser()

model = ChatTongyi(model="qwen3-max")
prompt = PromptTemplate.from_template(
    "我邻居姓：{lastname}，刚生了{gender}，请起名，仅告知我名字无需其它内容。"
)

# 调用解析器加入链，实现输入输出的解析
chain = prompt | model | parser | model | parser

# 调用示例
res: AIMessage = chain.invoke({"lastname":"张", "gender":"男孩"})
print(res)

