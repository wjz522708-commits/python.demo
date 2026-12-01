from langchain.agents import create_agent
from langchain_community.chat_models import ChatTongyi
from langchain_core.tools import tool



# 装饰器：定义工具，描述工具作用：获取股价，传入股票名称，返回字符串信息
@tool(description="获取股价，传入股票名称，返回字符串信息")
def get_price(name: str) -> str:   # 工具函数：获取股价，参数name是字符串，返回字符串
    return f"股票{name}的价格是20元" # 模拟返回股价信息

# 装饰器：定义工具，描述工具作用：获取股票信息，传入股票名称，返回字符串信息
@tool(description="获取股票信息，传入股票名称，返回字符串信息")
def get_info(name: str) -> str:    # 工具函数：获取股票介绍，参数name字符串，返回字符串
    return f"股票{name}，是一家A股上市公司，专注于IT职业教育。" # 模拟股票介绍信息

# 创建智能体agent
agent = create_agent(
    model=ChatTongyi(model="qwen-max"), # 指定使用通义千问qwen-max大模型作为大脑
    tools=[get_price, get_info],         # 给智能体注册两个可用工具：查价格、查介绍
    system_prompt="你是一个智能助手，可以回答股票相关问题，记住请告知我思考过程，让我知道你为什么调用某个工具" # 系统提示词，设定agent角色
)

# 流式循环读取agent输出的每一块结果chunk
for chunk in agent.stream(
    input={"messages": [{"role": "user", "content": "传智教育股价多少，并介绍一下"}]}, # 用户提问：查询传智教育股价+介绍
    stream_mode="values"  # ✅重点：stream_mode="values" 就是你刚才问的！
):
    latest_message = chunk['messages'][-1]
    # chunk是stream_mode="values"返回的当前完整状态字典
    # chunk['messages'] 消息列表；[-1] 取列表最后一条消息（最新消息）

    if latest_message.content:
        # 判断最新消息是否有文本内容（不为空）
        print(type(latest_message).__name__, latest_message.content)
        # type(latest_message).__name__：打印消息对象类型，如AIMessage、HumanMessage
        # latest_message.content：打印消息的文本内容

    try:
        if latest_message.tool_calls:
        # 判断这条消息是否包含【工具调用请求】（大模型想要调用工具时才有tool_calls）
            print(f"工具调用： {[tc['name'] for tc in latest_message.tool_calls]}")
            # 列表推导式：遍历所有tool_call，取出每个tc的工具名称tc['name']
            # 打印大模型打算调用哪些工具，例如 ['get_price','get_info']
    except AttributeError as e:
        pass


