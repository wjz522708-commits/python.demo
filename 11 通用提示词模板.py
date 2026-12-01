from langchain_core.prompts import PromptTemplate
from langchain_community.llms.tongyi import Tongyi
#zero-shot

# 1. 创建提示词模板
prompt_template = PromptTemplate.from_template(
    "我的邻居姓{lastname}，刚生了{gender}，你帮我起个名字，简单回答。"
)

# # 2. 填充模板变量，生成完整prompt字符串
# prompt_text = prompt_template.format(lastname="张", gender="女儿")

# 3. 初始化通义千问大模型（qwen-max）
model = Tongyi(model="qwen-max")

# # 4. 调用模型，传入提示词，获取返回结果
# res = model.invoke(input=prompt_text)
#
# # 5. 打印模型输出
# print(res)
# 6. 创建链式调用，将提示词模板和模型连接起来
chain = prompt_template | model

# 7. 调用链式调用，传入输入参数，获取返回结果
res = chain.invoke(input={"lastname": "张", "gender": "女儿"})
print(res)