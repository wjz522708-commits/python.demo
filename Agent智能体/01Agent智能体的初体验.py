from langchain.agents import create_agent
from langchain_community.chat_models.tongyi import ChatTongyi  # 导入通义千问聊天模型
from langchain_core.tools import tool                            # 导入LangChain工具装饰器

@tool(description="查询天气")                                    # 定义工具装饰器，描述工具作用
def get_weather() -> str:                                        # 自定义天气查询工具函数，返回字符串
    return "晴天"                                                # 工具返回结果：晴天

agent = create_agent(                                            # 创建智能体agent
    model=ChatTongyi(model="qwen-max"),                         # 指定智能体使用的大模型：qwen-max
    tools=[get_weather],                                         # 给智能体注入可用工具列表
    system_prompt="你是一个聊天助手，可以回答用户问题。",         # 系统提示词，设定智能体角色
)

res = agent.invoke(                                              # 调用智能体执行任务
    {
        "messages": [
            {"role": "user", "content": "明天深圳的天气如何？"}, # 用户提问消息
        ]
    }
)
for msg in res["messages"]:          # 遍历res字典中key为"messages"的消息列表，逐个取出消息对象msg
    print(type(msg).__name__, msg.content) # type(msg).__name__ 获取消息对象的类名；msg.content 获取消息文本内容

