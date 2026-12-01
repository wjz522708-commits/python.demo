from langchain.agents import create_agent
from langchain_community.chat_models import ChatTongyi
from langchain_core.tools import tool



@tool(description="获取体重，返回值是整数，单位千克")  # 工具装饰器，声明这个函数是可用工具，描述功能
def get_weight() -> int:  # 定义获取体重函数，标注返回值类型为int整数
    return 90  # 返回体重90千克

@tool(description="获取身高，返回值是整数，单位厘米")  # 工具装饰器，声明工具，描述功能
def get_height() -> int:  # 定义获取身高函数，标注返回值类型为int整数
    return 172  # 返回身高172厘米


# 创建智能体agent
agent = create_agent( 
    model=ChatTongyi(model="qwen-max"), # 指定使用通义千问qwen-max大模型作为大脑
    tools=[get_weight, get_height],         # 给智能体注册两个可用工具：查价格、查介绍
    system_prompt="""你是严格遵循ReAct框架的智能体，必须按「思考→行动→观察→再思考」的流程执行，
    且***每轮仅能思考并调用1个工具***，禁止单次调用多个工具。
    并告知我你的思考过程，工具的调用原因，按思考、行动、观察三个结构告知我""" # 系统提示词，设定agent角色
)

# 流式循环读取agent输出的每一块结果chunk
for chunk in agent.stream(
    input={"messages": [{"role": "user", "content": "计算我的BMI"}]}, # 用户提问：查询传智教育股价+介绍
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


