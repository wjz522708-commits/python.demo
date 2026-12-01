from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_community.chat_models.tongyi import ChatTongyi

# 构建对话提示模板
chat_prompt_template = ChatPromptTemplate.from_messages(
    [
        ("system", "你是一个边塞诗人，可以作诗。"),
        MessagesPlaceholder("history"),  # 消息占位符，用来填充历史对话
        ("human", "请再来一首唐诗"),
    ]
)

# 历史对话数据
history_data = [
    ("human", "你来写一个唐诗"),
    ("ai", "床前明月光，疑是地上霜，举头望明月，低头思故乡"),
    ("human", "好诗再来一个"),
    ("ai", "锄禾日当午，汗滴禾下锄，谁知盘中餐，粒粒皆辛苦"),
]

model = ChatTongyi(model="qwen3-max")

chain = chat_prompt_template | model

#通过链去调用invoke和stream

#invoke一次性输出
res = chain.invoke({"history":history_data})
print(res.content)

#stream流式输出
for chunk in chain.stream({"history":history_data}):
    print(chunk.content, end="", flush=True)
