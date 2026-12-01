# 导入Agent创建函数、Agent状态类
from langchain.agents import create_agent, AgentState
# 导入agent中间件钩子装饰器 before_agent
from langchain.agents.middleware import before_agent, after_agent, before_model, after_model, wrap_model_call, \
    wrap_tool_call
# 导入通义千问聊天大模型
from langchain_community.chat_models.tongyi import ChatTongyi
# 导入tool装饰器，用来定义工具函数
from langchain_core.tools import tool
# 导入LangGraph运行时对象Runtime
from langgraph.runtime import Runtime


# 定义工具函数
@tool(description="查询天气")  # tool装饰器，向大模型描述该工具功能
def get_weather(city: str) -> str:     # 定义查询天气工具，返回字符串类型
    return f"{city}的天气是晴天"             # 工具返回结果：晴天
    return "晴天"             # 工具返回结果：晴天

"""
1. agent执行前
2. agent执行后
3. model执行前
4. model执行后
5. 工具执行中
6. 模型执行中
"""

# before_agent中间件钩子装饰器：Agent正式运行**之前**触发，整个任务只执行一次
@before_agent
def log_before_agent(state: AgentState, runtime: Runtime) -> None:
    # agent执行前会调用这个函数并传入state和runtime两个对象
    print(f"[before agent]agent启动，并附带{len(state['messages'])}消息")

# ========== after_agent 钩子 ==========
@after_agent  # 装饰器：Agent全部任务结束后触发，整个会话只执行1次
def log_after_agent(state: AgentState, runtime: Runtime) -> None:
    # state：Agent状态，保存消息历史；runtime：运行时环境；返回值None，无返回
    print(f"[after agent]agent结束，并附带{len(state['messages'])}消息")
    # 打印日志：Agent执行完毕，输出当前消息列表的总条数


# ========== before_model 钩子 ==========
@before_model  # 装饰器：**每一轮调用大模型之前**触发，ReAct循环每轮都会执行
def log_before_model(state: AgentState, runtime: Runtime) -> None:
    print(f"[before_model]模型即将调用，并附带{len(state['messages'])}消息")
    # 打印日志：准备调用LLM，打印当前消息数量


# ========== after_model 钩子（注意代码里函数名写错了！） ==========
@after_model  # 装饰器：大模型推理完成、返回结果之后触发，每轮模型调用后执行
def log_after_model(state: AgentState, runtime: Runtime) -> None:
    # ⚠原图这里函数名写的是 log_before_model，属于bug，需要改成 log_after_model
    print(f"[after_model]模型调用结束，并附带{len(state['messages'])}消息")
    # 打印日志：大模型已经返回结果，打印消息数量

# ---------------- wrap_model_call 模型包装钩子 ----------------
@wrap_model_call  # 装饰器：包装大模型调用，对应流程图 wrap_model_call(model)
def model_call_hook(request, handler):
    print("模型调用啦")   # 自定义日志，在真正调用LLM之前打印
    return handler(request) # handler(request)：执行原始的模型调用，返回模型输出结果

# ---------------- wrap_tool_call 工具包装钩子 ----------------
@wrap_tool_call  # 装饰器：包装工具函数调用，对应流程图 wrap_tool_call(tools)
def monitor_tool(request, handler):
    # request：工具调用请求对象，里面存放工具名称、入参
    print(f"工具执行: {request.tool_call['name']}")       # 打印要执行的工具名（例如 get_weather）
    print(f"工具执行传入参数: {request.tool_call['args']}") # 打印传给工具的参数
    return handler(request) # handler(request)：执行原始工具函数，拿到工具返回的observation

# 创建agent实例
agent = create_agent(
    model=ChatTongyi(model="qwen-max"), # 指定使用通义千问qwen-max模型
    tools=[get_weather],                 # 绑定可用工具列表，这里是天气查询工具
    middleware=[log_before_agent, log_after_agent, log_before_model, log_after_model, model_call_hook, monitor_tool]
    # 注册全部六个中间件钩子（6个生命周期钩子全部挂载到agent）
)

# 调用agent，传入用户提问
res = agent.invoke({"messages": [{"role": "user", "content": "深圳今天天气如何呀，如何穿衣"}]})
# invoke：触发Agent执行；传入用户消息：用户问今天天气以及穿衣建议

# 打印最终返回结果
print("**********\n", res)
