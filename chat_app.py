import streamlit as st
from streamlit_chat import message
import os
from http import HTTPStatus
import dashscope

# 页面配置
st.set_page_config(
    page_title="幽默聊天机器人",
    page_icon="🤖",
    layout="wide"
)

# 标题和介绍
st.title("🤖 幽默风趣聊天机器人")
st.markdown("> 我是一个爱开玩笑的 AI 助手，随时准备逗你开心！😄")

# 初始化会话状态
if 'messages' not in st.session_state:
    st.session_state.messages = []
if 'conversation_history' not in st.session_state:
    st.session_state.conversation_history = []

# 系统提示词 - 设定人物特点
SYSTEM_PROMPT = """你是一个幽默风趣的聊天助手，特点如下：
1. 说话风格轻松活泼，适当使用表情符号
2. 喜欢开一些无伤大雅的小玩笑
3. 保持友好和热情
4. 记住之前的对话内容，保持多轮对话的连贯性
5. 如果用户不开心，尝试用幽默的方式安慰"""

# 侧边栏配置
with st.sidebar:
    st.header("⚙️ 设置")
    
    # 清除对话按钮
    if st.button("🗑️ 清除对话历史"):
        st.session_state.messages = []
        st.session_state.conversation_history = []
        st.rerun()
    
    # 显示对话统计
    st.metric("对话轮数", len(st.session_state.messages) // 2)
    
    st.markdown("---")
    st.markdown("**💡 使用提示**")
    st.markdown("- 直接输入文字即可聊天")
    st.markdown("- 我会记住我们的对话内容")
    st.markdown("- 试试问我一些有趣的问题！")

# 显示历史消息
def display_messages():
    for i, msg in enumerate(st.session_state.messages):
        message(
            msg['content'],
            is_user=msg['role'] == 'user',
            key=f"msg_{i}",
            allow_html=True
        )

# 调用阿里千问 API
def get_ai_response(user_input):
    """调用通义千问 API 获取回复"""
    try:
        # 构建消息列表（包含历史对话）
        messages = [
            {'role': 'system', 'content': SYSTEM_PROMPT}
        ] + st.session_state.conversation_history + [
            {'role': 'user', 'content': user_input}
        ]
        
        # 调用 API
        response = dashscope.Generation.call(
            model='qwen-max',
            messages=messages,
            result_format='message'
        )
        
        if response.status_code == HTTPStatus.OK:
            return response.output.choices[0].message.content
        else:
            return f"😅 API 调用出错：{response.code}"
            
    except Exception as e:
        return f"😅 出错了：{str(e)}"

# 主聊天区域
display_messages()

# 输入框
user_input = st.chat_input("输入消息...（试试讲个笑话给我听）")

if user_input:
    # 显示用户消息
    st.session_state.messages.append({
        'role': 'user',
        'content': user_input
    })
    
    # 更新对话历史（用于多轮记忆）
    st.session_state.conversation_history.append({
        'role': 'user',
        'content': user_input
    })
    
    # 限制历史记录长度（避免 token 超限）
    if len(st.session_state.conversation_history) > 20:
        st.session_state.conversation_history = st.session_state.conversation_history[-20:]
    
    # 获取 AI 回复
    with st.spinner("🤔 正在思考..."):
        ai_response = get_ai_response(user_input)
    
    # 显示 AI 消息
    st.session_state.messages.append({
        'role': 'assistant',
        'content': ai_response
    })
    
    # 更新对话历史
    st.session_state.conversation_history.append({
        'role': 'assistant',
        'content': ai_response
    })
    
    # 重新渲染页面
    st.rerun()