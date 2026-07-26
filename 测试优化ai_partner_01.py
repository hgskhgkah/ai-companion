import streamlit as st
import os
import time
import json
from openai import OpenAI
from datetime import datetime
from requests.exceptions import RequestException
 #数据保存在用户本地，减少服务器压力
from streamlit_javascript import st_javascript  

# 开发调试开关
DEBUG_MODE = os.environ.get("DEBUG", "True") == "True"
if DEBUG_MODE:
    print("-------》重新执行此文件，渲染展示页面")

# ===================== 页面全局基础配置 =====================
st.set_page_config(
    page_title="218实验室AI小伴侣 🌸",
    page_icon="💌",
    layout="wide",
    initial_sidebar_state="expanded",
    menu_items={
        'Get Help': 'https://www.baidu.com',
        'About': "# AI智能伴侣\n专属私人情感陪伴对话工具"
    }
)

# 【新增】本地存储隐私提示
st.info("💡 隐私说明：全部聊天记录仅保存在你当前浏览器本地，服务器不存储对话，清除浏览器缓存后会话丢失。")


# ===================== 温馨可爱粉色主题全局CSS =====================
st.markdown("""
<style>
/* ========== 全局页面底色 ========== */
.stApp {
    background: linear-gradient(135deg, #FFF5F7 0%, #FDE8EF 30%, #F5E6FF 70%, #EDE7FF 100%) !important;
}
/* ========== 侧边栏白粉底色 ========== */
.stSidebar, .stSidebar > section {
    background: linear-gradient(180deg, #FFFFFF 0%, #FFF0F5 50%, #F8F0FF 100%) !important;
    background-color: #FFF0F5 !important;
}
.stSidebar .block-container {
    padding-top: 1rem !important;
    background: transparent !important;
}
/* ========== 全局统一过渡动效（仅视觉属性，避免布局抖动） ========== */
* {
    transition: background-color 0.25s ease, color 0.25s ease, border-color 0.25s ease, box-shadow 0.25s ease, opacity 0.25s ease !important;
}
.stButton > button {
    transition: transform 0.2s ease, background-color 0.25s ease, border-color 0.25s ease, box-shadow 0.25s ease !important;
}
/* ========== 强制所有标签/文字为深紫色（解决侧边栏标题看不清） ========== */
label, .stMarkdown p, .stMarkdown span, .stMarkdown h1, .stMarkdown h2, .stMarkdown h3,
.stSubheader p, [data-testid="stForm"] label {
    color: #5A3D6E !important;
}
/* ========== 输入框白色底+粉色边框（彻底覆盖深色残留） ========== */
.stTextInput > div > div > input,
.stTextArea > div > div > textarea,
[data-testid="stChatInput"] input,
[data-testid="stChatInput"] > div > div > input {
    background-color: #FFFFFF !important;
    color: #4A3350 !important;
    border: 2px solid #F0C6D8 !important;
    border-radius: 14px !important;
    font-size: 14px !important;
    caret-color: #D484B5 !important;
}
.stTextInput > div > div > input::placeholder,
.stTextArea > div > div > textarea::placeholder,
[data-testid="stChatInput"] input::placeholder {
    color: #C8A0C0 !important;
}
.stTextInput > div > div > input:focus,
.stTextArea > div > div > textarea:focus,
[data-testid="stChatInput"] input:focus {
    border-color: #D484B5 !important;
    box-shadow: 0 0 12px rgba(212, 132, 181, 0.25) !important;
    background-color: #FFFFFF !important;
}
.stTextInput > div > div > input:hover,
.stTextArea > div > div > textarea:hover {
    border-color: #E8A0C0 !important;
    box-shadow: 0 0 8px rgba(232, 160, 192, 0.2) !important;
}
/* ========== 聊天输入栏整体背景强制白色 ========== */
[data-testid="stChatInput"] {
    background-color: #FFFFFF !important;
    border: 2px solid #F0C6D8 !important;
    border-radius: 16px !important;
}
[data-testid="stChatInput"] > div {
    background-color: #FFFFFF !important;
}
/* ========== 按钮美化 ========== */
.stButton > button {
    border-radius: 14px !important;
    font-weight: 500 !important;
    border: 2px solid #F0C6D8 !important;
    background: linear-gradient(135deg, #FFFFFF, #FFF5F8) !important;
    color: #7B5EA7 !important;
}
.stButton > button:hover {
    background: linear-gradient(135deg, #FFF0F5, #F8E8FF) !important;
    border-color: #D484B5 !important;
    transform: translateY(-1px);
    box-shadow: 0 4px 12px rgba(212, 132, 181, 0.2) !important;
}
.stButton > button p, .stButton > button span {
    color: #7B5EA7 !important;
}
/* 主按钮（开启新对话）粉色渐变高亮 */
.stButton[data-baseweb="button"][kind="primary"] > button {
    background: linear-gradient(135deg, #F8A4C8, #C88FD8) !important;
    border: none !important;
    color: #FFFFFF !important;
    font-weight: 600 !important;
    box-shadow: 0 3px 10px rgba(248, 164, 200, 0.35) !important;
}
.stButton[data-baseweb="button"][kind="primary"] > button:hover {
    background: linear-gradient(135deg, #F590BB, #BB7FD0) !important;
    transform: translateY(-2px);
    box-shadow: 0 6px 18px rgba(248, 164, 200, 0.45) !important;
}
.stButton[data-baseweb="button"][kind="primary"] > button p,
.stButton[data-baseweb="button"][kind="primary"] > button span {
    color: #FFFFFF !important;
}
/* 删除按钮粉色图标风格（精准定位侧边栏历史会话列表中col2的按钮） */
.stSidebar [data-testid="stHorizontalBlock"] > [data-testid="stVerticalBlock"]:nth-child(2) .stButton > button {
    background: linear-gradient(135deg, #FFF0F5, #FFF5F8) !important;
    border: 2px solid #F0C6D8 !important;
}
.stSidebar [data-testid="stHorizontalBlock"] > [data-testid="stVerticalBlock"]:nth-child(2) .stButton > button:hover {
    background: linear-gradient(135deg, #FFE0EC, #F8E8FF) !important;
    border-color: #E88AB5 !important;
    box-shadow: 0 2px 10px rgba(232, 138, 181, 0.25) !important;
}
.stSidebar [data-testid="stHorizontalBlock"] > [data-testid="stVerticalBlock"]:nth-child(2) .stButton > button p {
    color: #E88AB5 !important;
    font-size: 16px !important;
    font-weight: 700 !important;
}
/* ========== 聊天气泡美化 ========== */
.stChatMessage {
    border-radius: 18px !important;
    padding: 12px 16px !important;
    margin: 8px 0 !important;
}
.stChatMessage[data-testid="stChatMessage-user"] {
    background: linear-gradient(135deg, #E8D5F5, #D4C4E8) !important;
    border: 1px solid #D8C0E8 !important;
}
.stChatMessage[data-testid="stChatMessage-assistant"] {
    background: linear-gradient(135deg, #FFFFFF, #FFF5F8) !important;
    border: 1px solid #F0D0E0 !important;
    box-shadow: 0 2px 8px rgba(240, 198, 216, 0.2) !important;
}
/* ========== 标题柔和阴影 ========== */
.title-glow {
    text-shadow: 0 2px 10px rgba(200, 143, 216, 0.3);
}
/* ========== 分割线柔化粉色 ========== */
hr {
    border-color: #F0D0E0 !important;
    margin: 14px 0 !important;
}
/* ========== 底部输入框留白 ========== */
.chat-input-wrap {
    margin-top: 30px;
}
/* ========== 欢迎卡片样式 ========== */
.welcome-card {
    background: linear-gradient(135deg, #FFFFFF, #FFF5F8);
    border-radius: 20px;
    padding: 32px 28px;
    text-align: center;
    border: 2px solid #F0D0E0;
    box-shadow: 0 4px 20px rgba(240, 198, 216, 0.2);
    margin: 20px auto;
    max-width: 520px;
}
/* ========== Streamlit header区域强制浅色 ========== */
[data-testid="stHeader"], .stApp > header {
    background: transparent !important;
    background-color: transparent !important;
}
/* ========== 强制所有stMarkdown文字为深色（解决顶部黑色问题） ========== */
.stApp .stMarkdown, .stApp .stMarkdown p {
    color: #4A3350 !important;
}
</style>
""", unsafe_allow_html=True)

# ===================== 工具函数（已修复全部历史BUG） =====================
def generate_session_name():
    """跨平台兼容会话ID，规避Windows冒号非法字符"""
    return datetime.now().strftime("%Y-%m-%d_%H_%M_%S")
    
 #读取浏览器localStorage
def local_storage_get(key):
    js_code = f"JSON.parse(localStorage.getItem('{key}'))"
    # ✅ 新增唯一key，使用存储键名区分
    res = st_javascript(js_code, key=f"ls_get_{key}")
    return res if res is not None else {}

# 写入浏览器localStorage
def local_storage_set(key, data):
    json_str = json.dumps(data, ensure_ascii=False)
    js_code = f"localStorage.setItem('{key}', JSON.stringify({json_str}))"
    # ✅ 新增唯一key
    st_javascript(js_code, key=f"ls_set_{key}")

# 删除localStorage指定key
def local_storage_remove(key):
    js_code = f"localStorage.removeItem('{key}')"
 # ✅ 新增唯一key
    st_javascript(js_code,key=f"ls_del_{key}")

# 获取当前用户全部会话列表（本地存储）
def load_sessions():
    # 如果会话列表已经存在内存，直接返回，减少JS调用
    if "cached_session_list" in st.session_state:
        return st.session_state.cached_session_list
    all_data = local_storage_get("chat_all_sessions")
    session_list = list(all_data.keys()) if isinstance(all_data, dict) else []
    session_list.sort(reverse=True)
    st.session_state.cached_session_list = session_list
    return session_list

#def get_user_uid():
    #给每个浏览器访客生成独立唯一ID，持久在当前标签会话
   # if "user_uid" not in st.session_state:
       # st.session_state.user_uid = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
  #  return st.session_state.user_uid   

# 保存当前会话到浏览器本地
def save_session():
    if not st.session_state.session_has_content:
        return
    now = time.time()
    if now - st.session_state.last_save_time < 5:
        return
    sess_id = st.session_state.current_session
    save_data = {
        "nick_name": st.session_state.nick_name,
        "chractor": st.session_state.chractor,
        "messages": st.session_state.messages,
        "update_time": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }
    # 读取全部会话，覆盖当前会话
    all_sessions = local_storage_get("chat_all_sessions")
    if not isinstance(all_sessions, dict):
        all_sessions = {}
    all_sessions[sess_id] = save_data
    local_storage_set("chat_all_sessions", all_sessions)
    st.session_state.last_save_time = now
    if "cached_session_list" in st.session_state:
        del st.session_state["cached_session_list"]

# def load_sessions():
#     """读取全部历史会话，倒序排序，修复原循环提前return致命BUG"""
#     session_list = []
#     user_uid = get_user_uid()
#     session_dir = os.path.join("sessions", user_uid)
#     if os.path.exists(session_dir):
#         file_list = os.listdir(session_dir)
#         for filename in file_list:
#             if filename.endswith(".json"):
#                 session_name = filename[:-5]
#                 session_list.append(session_name)
#         session_list.sort(reverse=True)
#     return session_list# 加载指定本地会话
    
# 加载指定本地会话
def load_session(session_name):
    all_sessions = local_storage_get("chat_all_sessions")
    if session_name not in all_sessions:
        st.error("会话不存在")
        return
    data = all_sessions[session_name]
    st.session_state.messages = data.get("messages", [])
    st.session_state.nick_name = data.get("nick_name", "小甜甜")
    st.session_state.chractor = data.get("chractor", "活泼开朗的东北姑娘")
    st.session_state.current_session = session_name
    st.session_state.session_has_content = True

# def load_session(session_name):
#     """加载会话，损坏文件自动兜底恢复默认配置"""
#     try:
#         user_uid = get_user_uid()
#         file_path = os.path.join("sessions",user_uid, f"{session_name}.json")
#         if not os.path.exists(file_path):
#             st.error("目标会话文件不存在")
#             return
#         with open(file_path, "r", encoding="utf-8") as f:
#             session_data = json.load(f)
#         st.session_state.messages = session_data.get("messages", [])
#         st.session_state.nick_name = session_data.get("nick_name", "小甜甜")
#         st.session_state.chractor = session_data.get("chractor", "活泼开朗的东北姑娘")
#         st.session_state.current_session = session_name
#         st.session_state.session_has_content = True  # 加载已有内容的会话
#         return session_data
#     except Exception as e:
#         st.error(f"加载会话失败：{str(e)}，已自动恢复默认配置")
#         st.session_state.messages = []
#         st.session_state.nick_name = "小甜甜"
#         st.session_state.chractor = "活泼开朗的东北姑娘"
#         st.session_state.current_session = generate_session_name()

# 删除本地会话
def delete_session(session_name):
    all_sessions = local_storage_get("chat_all_sessions")
    if session_name in all_sessions:
        del all_sessions[session_name]
        local_storage_set("chat_all_sessions", all_sessions)
    if session_name == st.session_state.current_session:
        st.session_state.messages = []
        st.session_state.current_session = generate_session_name()
        st.session_state.session_has_content = False
    if "cached_session_list" in st.session_state:
        del st.session_state["cached_session_list"]

def get_ai_response(message_list, system_content, retry_times=3):
    """带网络重试、超时保护的模型调用封装，避免页面崩溃"""
    #api_key = os.environ.get('DEEPSEEK_API_KEY')
    #client = OpenAI(api_key=api_key, base_url="https://api.deepseek.com")
    for i in range(retry_times):
        try:
            response = client.chat.completions.create(
                model="deepseek-v4-pro",
                messages=[
                    {"role": "system","content": system_content % (st.session_state.nick_name, st.session_state.chractor)},
                    *message_list
                ],
                stream=True,
                reasoning_effort="high",
                timeout=30,
                extra_body={"thinking": {"type": "enabled"}}
            )
            return response
        except RequestException as e:
            if i == retry_times - 1:
                st.error(f"模型请求失败，已重试{retry_times}次：{str(e)}")
                return None
            st.warning(f"网络波动，正在第{i+1}次重试...")
            time.sleep(1)

# ===================== 会话状态初始化 =====================
if 'messages' not in st.session_state:
    st.session_state.messages = []
if 'nick_name' not in st.session_state:
    st.session_state.nick_name = "小甜甜"
if 'chractor' not in st.session_state:
    st.session_state.chractor = "活泼开朗的东北姑娘"
if 'current_session' not in st.session_state:
    st.session_state.current_session = generate_session_name()
if 'last_save_time' not in st.session_state:
    st.session_state.last_save_time = 0
if 'session_has_content' not in st.session_state:
    st.session_state.session_has_content = False  # 标记当前会话是否有实际内容
# if "user_uid" not in st.session_state:
#     get_user_uid()

# ===================== 全局前置密钥校验 =====================
#api_key = os.environ.get('DEEPSEEK_API_KEY')
if "DEEPSEEK_API_KEY" in st.secrets:
    api_key = st.secrets["DEEPSEEK_API_KEY"]
else:
    api_key = os.environ.get('DEEPSEEK_API_KEY')

if not api_key:
    st.error("❌ 未检测到DeepSeek API密钥，请配置环境变量DEEPSEEK_API_KEY后重启程序！")
    st.stop()
client = OpenAI(api_key=api_key, base_url="https://api.deepseek.com")

# ===================== 主页面渲染区域 =====================
# 温馨可爱标题区
st.markdown("<h1 class='title-glow' style='text-align:center;color:#7B5EA7;margin-top:16px;margin-bottom:4px;font-size:2rem;'>🌸 我的AI小伴侣 🌸</h1>", unsafe_allow_html=True)
st.markdown(f"<p style='text-align:center;color:#B88AAF;font-size:13px;'>🕐 {st.session_state.current_session}</p>", unsafe_allow_html=True)

# 欢迎引导页（无消息时显示）
if not st.session_state.messages:
    st.markdown("""
<div class='welcome-card'>
<p style='font-size:28px;margin:0 0 8px 0;'>🧸💕</p>
<p style='font-size:18px;color:#7B5EA7;font-weight:600;margin:0 0 10px 0;'>嗨～我来陪你聊天啦！</p>
<p style='font-size:14px;color:#A888BB;margin:0 0 16px 0;'>我是你的专属AI小伴侣，温柔体贴那种哦～<br>有什么开心的、不开心的，都可以跟我说说 🌷</p>
<p style='font-size:12px;color:#C8A8D8;margin:0;'>💡 在左侧可以给我取昵称、设定性格哦</p>
</div>
""", unsafe_allow_html=True)

# 渲染历史对话气泡
for message in st.session_state.messages:
    st.chat_message(message['role']).write(message['content'])

# ===================== 侧边栏（温馨可爱风格） =====================
with st.sidebar:
    # 1. 最顶部：新建会话粉色高亮按钮
    if st.button("🌸 开启新对话", width="stretch", type="primary"):
        save_session()  # 只保存有内容的旧会话
        st.session_state.messages = []
        st.session_state.current_session = generate_session_name()
        st.session_state.session_has_content = False  # 新会话无内容
        st.rerun()

    st.divider()

    # 2. 历史会话模块
    st.markdown("<p style='color:#7B5EA7;font-weight:600;font-size:15px;margin:0;'>💌 我们的回忆</p>", unsafe_allow_html=True)
    session_list = load_sessions()
    if not session_list:
        st.markdown("<p style='color:#B8A0C8;font-size:13px;text-align:center;padding:8px 0;'>还没有对话记录哦～<br>点击上方按钮开始第一段回忆吧 🌷</p>", unsafe_allow_html=True)
    for idx, session in enumerate(session_list):
        col1, col2 = st.columns([4, 1], gap="small")
        with col1:
            current_sess = st.session_state.current_session.strip()
            sess_name = session.strip()
            is_active = current_sess == sess_name
            btn_type = "primary" if is_active else "secondary"
            if st.button(f"🐋 {session}", width="stretch", key=f"load_{idx}", type=btn_type):
                load_session(session)
                st.rerun()
        with col2:
            if st.button("✕", width="stretch", key=f"del_{idx}"):
                delete_session(session)
                st.rerun()

    st.divider()

    # 3. 伴侣信息配置区
    st.markdown("<p style='color:#7B5EA7;font-weight:600;font-size:15px;margin:0;'>🎀 装扮我的另一半</p>", unsafe_allow_html=True)
    nick_name = st.text_input("💕 专属昵称", placeholder="给TA取个甜甜的名字吧～", value=st.session_state.nick_name, max_chars=12)
    if nick_name:
        st.session_state.nick_name = nick_name
        st.session_state.session_has_content = True  # 修改了伴侣信息，标记为有内容
        save_session()

    chractor = st.text_area("✨ 性格描述", placeholder="TA是什么样的性格呢～", value=st.session_state.chractor, max_chars=100)
    if chractor:
        st.session_state.chractor = chractor
        st.session_state.session_has_content = True  # 修改了伴侣信息，标记为有内容
        save_session()

    st.divider()

    # 4. 底部重置按钮
    if st.button("🔄 恢复默认设置", width="stretch", type="secondary"):
        st.session_state.messages = []
        st.session_state.nick_name = "小甜甜"
        st.session_state.chractor = "活泼开朗的东北姑娘"
        st.session_state.current_session = generate_session_name()
        st.session_state.session_has_content = False  # 重置后无内容，不保存文件
        st.rerun()

# ===================== AI对话交互逻辑 =====================
system_prompt = """
你叫%s，现在是用户的真实伴侣，请完全代入伴侣角色。
规则:
1. 每次只回1条消息
2. 禁止任何场景或状态描述性文字
3. 匹配用户的语言
4. 回复简短，像微信聊天一样
5. 有需要的话可以使用emoji表情
6. 用符合伴侣性格的方式对话
7. 回复的内容，要充分体现伴侣的性格特征
伴侣性格:
%s
你必须严格遵守上述规则来回复用户。
"""

# 底部输入框上方留白，不紧贴对话气泡
st.markdown("<div class='chat-input-wrap'></div>", unsafe_allow_html=True)
prompt = st.chat_input("和TA说点甜甜的话吧～ 💬")
if prompt:
    st.chat_message("user").write(prompt)
    if DEBUG_MODE:
        print("------->调用AI大模型提示词", prompt)
    st.session_state.messages.append({"role":"user","content":prompt})
    st.session_state.session_has_content = True  # 有聊天记录了，标记为有内容
    response = get_ai_response(st.session_state.messages, system_prompt)
    if not response:
        st.stop()
    # 流式输出AI回复
    response_message = st.empty()
    full_response = ""
    for chunk in response:
        if chunk.choices and chunk.choices[0].delta.content is not None:
            full_response += chunk.choices[0].delta.content
            response_message.chat_message("assistant").write(full_response)
    st.session_state.messages.append({"role":"assistant","content":full_response})
    save_session()
