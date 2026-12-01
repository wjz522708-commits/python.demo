import time
import requests  # 新增：捕获429 HTTP异常
from rag import RagService
import streamlit as st
import config_data as config

#标题
st.title("智能客服")
st.divider()      #分隔符

# 如果会话状态中没有"message"键（首次打开页面）
if "message" not in st.session_state:
    # 初始化对话历史，存入助手的开场白消息
    st.session_state["message"] = [{"role": "assistant", "content": "你好，有什么可以帮助你?"}]

# 如果会话状态中没有"rag"键
if "rag" not in st.session_state:
    # 实例化RAG服务对象，保存在会话中，只创建一次
    st.session_state["rag"] = RagService()

# 循环遍历会话里保存的所有对话消息
for message in st.session_state["message"]:
    # 根据角色渲染聊天气泡，并输出消息内容
    st.chat_message(message["role"]).write(message["content"])

# 在页面最下方提供用户输入栏，获取用户输入的问题
prompt = st.chat_input()

# 捕获流式输出的生成器，存入缓存列表
def capture(generator, cache_list):
    for chunk in generator:
        cache_list.append(chunk)
        yield chunk

# 判断用户是否输入了内容并提交
if prompt:
    # 在页面输出用户的提问（展示用户消息气泡）
    st.chat_message("user").write(prompt)
    # 将用户提问追加到对话历史列表中保存
    st.session_state["message"].append({"role": "user", "content": prompt})

    ai_res_list = []
    # 显示加载动画，提示AI正在思考
    with st.spinner("AI思考中..."):
        try:
            # ✅ 改用stream获取流式迭代器，适配write_stream
            res_stream = st.session_state["rag"].chain.stream({"input": prompt}, config.session_config)
            st.chat_message("assistant").write_stream(capture(res_stream, ai_res_list))
            st.session_state["message"].append({"role": "assistant", "content": "".join(ai_res_list)})
        except requests.exceptions.HTTPError as e:
            # 捕获DashScope 429频率超限异常
            err_msg = "⚠️ API访问频率超限，请等待5~10分钟之后再提问！"
            st.chat_message("assistant").write(err_msg)
            st.session_state["message"].append({"role": "assistant", "content": err_msg})
        except Exception as e:
            # 捕获其他通用异常
            err_msg = f"⚠️ 系统异常：{str(e)}"
            st.chat_message("assistant").write(err_msg)
            st.session_state["message"].append({"role": "assistant", "content": err_msg})
