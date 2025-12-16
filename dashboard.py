import streamlit as st
import google.generativeai as genai
import pandas as pd
import plotly.express as px
import time
import tabulate 

# ================= 配置区 (请替换您的 Key) =================
# 注意：API Key 最好通过 Streamlit Secrets 或环境变量管理
API_KEY = "AIzaSyADOvNI8UiBjWbXPuB5VdMFIKV1F9mdoqM" 

MODEL_NAME = 'models/gemini-2.0-flash' 
try:
    genai.configure(api_key=API_KEY)
    model = genai.GenerativeModel(MODEL_NAME)
except Exception as e:
    st.error(f"API 配置失败或模型加载失败。请检查 API Key 是否正确填写。错误信息：{e}")
    st.stop()


# ================= 页面设置 (为 IFrame 嵌入优化) =================
# 必须使用 layout="wide" 以保证 col_info 有足够的宽度
st.set_page_config(page_title="诸葛空间·智慧视窗", layout="wide", initial_sidebar_state="collapsed")

# 视觉融合 CSS 注入：消除边距，隐藏多余 UI 元素
st.markdown("""
<style>
    /* 1. 隐藏 Streamlit 主标题 (因为 React 前端已渲染) */
    h1 { 
        display: none !important;
    }
    
    /* 2. 隐藏 Streamlit 菜单和页脚 (右上角三点/底部 'Made with Streamlit') */
    /* 针对 Streamlit v1.x 和 v1.x+ 版本的常见 class */
    .st-emotion-cache-1c7y2qn, .st-emotion-cache-h5rb0s, .st-emotion-cache-1v0nb87, .st-emotion-cache-16niylo, .st-emotion-cache-10trblm {
        visibility: hidden !important;
        height: 0px !important;
        margin: 0px !important;
    }
    
    /* 3. 消除 Streamlit 主体内容的默认边距 (Padding)，实现贴边显示 */
    /* 针对 Streamlit 主容器的常见 class */
    .st-emotion-cache-1iy493y, .st-emotion-cache-z5ttm3, .st-emotion-cache-1wivap2, .main {
        padding-top: 0rem;
        padding-right: 0rem;
        padding-left: 0.5rem; 
        padding-bottom: 0rem;
    }

    /* 4. 确保对话框容器背景透明，与前端融合 */
    div[data-testid="stVerticalBlock"] {
        background-color: transparent !important;
    }
    
    /* 5. 确保自定义输入容器的样式与深色主题和 IFrame 布局融合 */
    .custom-input-container {
        position: fixed;
        bottom: 0;
        right: 0;
        width: 30%; /* 保持 30% 宽度 */
        padding: 10px 10px 20px 10px;
        /* 使用深色半透明背景，与 React 驾驶舱的深色背景融合 */
        background-color: rgba(0, 0, 0, 0.8); 
        border-top: 1px solid #1E88E5; /* 科技蓝线条 */
        z-index: 100;
        /* IFrame 模式下，直接使用 right: 0 */
        left: unset !important;
        right: 0 !important;
    }

    /* 6. 移除 st.chat_input 容器，避免冲突，我们使用自定义的 st.text_input */
    div[data-testid="stChatInput"] {
        display: none !important;
    }

    /* 7. 确保 st.subheader 颜色在深色背景下正常显示 */
    h2 { 
        color: #1E88E5 !important; 
        font-family: 'Arial'; 
    }
</style>
""", unsafe_allow_html=True)

# 确保 st.title 放在 CSS 之后，让其被 CSS 隐藏
st.title("🚀 诸葛空间 · 智慧视窗 (v3.7 Agent MVP)")


# ================= 模拟数据 (Mock Data) =================
def get_mock_investment_data():
    data = {
        "企业名称": ["未来机器人", "智元科技", "深空动力", "灵巧手科技"],
        "产业链环节": ["减速器", "本体制造", "伺服电机", "末端执行器"],
        "匹配度": [98, 95, 88, 85], 
        "状态": ["拟迁入", "洽谈中", "已调研", "初次接触"]
    }
    return pd.DataFrame(data)

POLICY_CONTEXT = """
【成都市首台套重大技术装备认定及补贴政策】
1. 支持对象：在成都市注册，具有独立法人资格的工业企业，产品需符合国家或省级首台套目录。
2. 补贴标准：按产品实际销售价格的 15% 给予补贴。
3. 最高限额：单个产品最高补贴 200 万元，单户企业年度累计不超过 500 万元。
4. 申报时间：每年 6 月 1 日至 6 月 30 日开放窗口。
"""

# ================= 智能体逻辑 (Agent Logic) =================

def router_agent(user_query):
    prompt = f"""
    你是诸葛空间的总控路由 Agent。请判断用户问题的意图，并返回对应分类单词：
    - 问政策、补贴、申报、首台套 -> 返回 'policy'
    - 问招商、企业、产业链、缺环 -> 返回 'investment'
    - 问园区情况、能耗、安防、大屏 -> 返回 'status'
    - 其他闲聊 -> 返回 'chat'
    
    用户问题：{user_query}
    请只返回分类单词（小写），不要其他内容。
    """
    try:
        response = model.generate_content(prompt)
        return response.text.strip().lower()
    except Exception as e:
        st.warning(f"路由判断失败，切换至聊天模式。错误：{e}")
        return 'chat'

def policy_agent(query):
    prompt = f"基于以下政策内容，以中文专业、精简地回答问题：\n{POLICY_CONTEXT}\n\n用户问题：{query}"
    response = model.generate_content(prompt)
    return response.text

def investment_agent(query):
    df = get_mock_investment_data()
    df_str = df.to_markdown()
    
    prompt = f"""
    你是招葛情报 Agent。用户问了关于招商或产业链的问题。
    这是当前的产业链缺环分析数据（机器人产业链）：
    {df_str}
    
    请根据这些数据，结合‘强链补链大脑’的功能，给用户一个专业、口语化的回复，指出当前缺的核心环节，并推荐最匹配的企业。
    """
    response = model.generate_content(prompt)
    return response.text

# ================= 界面主逻辑 =================

# 定义输入框的 key 和 value 状态
TEXT_INPUT_KEY = "custom_user_input_key"
TEXT_INPUT_VALUE = "custom_user_input_value"
SEND_BUTTON_KEY = "send_button_key"

# 初始化聊天记录和输入状态
if "messages" not in st.session_state:
    st.session_state.messages = []
    st.session_state.messages.append({"role": "assistant", "content": "您好，我是诸葛管家，隶属于诸葛大脑。请在下方的输入框内输入您的问题。"})
    st.session_state[TEXT_INPUT_VALUE] = "" # 用于控制输入框的显示值
    st.session_state['processed_input'] = None # 用于存储待处理的输入

# ==================== 回调函数 (CALLBACK) ====================
def handle_submit():
    """在点击发送按钮后，立即清除输入框内容，并将输入保存到另一个状态。"""
    
    # 捕获用户在组件中输入的当前值
    current_input = st.session_state.get(TEXT_INPUT_KEY) 
    
    if current_input:
        # 1. 记录用户输入到待处理状态
        st.session_state['processed_input'] = current_input
        # 2. 清除当前输入框的显示值 (这会在下一个 RERUN 中生效)
        st.session_state[TEXT_INPUT_VALUE] = ""
    else:
        st.session_state['processed_input'] = None
# =============================================================


# 布局：左侧大屏展示区 (占 70%)，右侧对话交互区 (占 30%)
col_main, col_info = st.columns([7, 3])


# --- C. 对话交互区 ---
with col_info:
    
    st.subheader("💬 诸葛对话框 (Agent Console)")
    # 固定高度的对话容器
    chat_container = st.container(height=600)
    with chat_container:
        for msg in st.session_state.messages:
            with st.chat_message(msg["role"]):
                st.write(msg["content"])
    
    # 放置自定义输入容器，使用 fixed 定位在右下角
    st.markdown('<div class="custom-input-container">', unsafe_allow_html=True)
    
    # 使用 st.columns 实现输入框和发送按钮并列
    input_col, send_col = st.columns([7, 3])
    
    with input_col:
        # 使用 st.text_input，同时使用 key 和 value 来实现清空
        st.text_input("输入指令", label_visibility="collapsed", 
                      key=TEXT_INPUT_KEY, # 用于捕获用户输入
                      value=st.session_state[TEXT_INPUT_VALUE], # 用于控制输入框的显示值 (清空)
                      placeholder="请输入指令 (例如：查询首台套补贴最高额度？)")
        
    with send_col:
        # 发送按钮，点击后调用 handle_submit 回调函数
        # 注意：这里需要传入的 key 是 TEXT_INPUT_KEY，但 Streamlit 的 on_click 机制不需要显式传递
        st.button("发送指令", key=SEND_BUTTON_KEY, use_container_width=True, on_click=handle_submit)
        
    st.markdown('</div>', unsafe_allow_html=True)


# --- A. 处理逻辑 ---
# 检查是否存在待处理的输入 (由回调函数设置)
if st.session_state['processed_input']:
    user_input = st.session_state['processed_input']
    
    st.session_state.messages.append({"role": "user", "content": user_input})
    
    # 路由判断
    intent = router_agent(user_input)
    
    # 生成回答
    with st.spinner(f"正在呼叫 {intent.upper()} 智能体..."):
        if intent == "policy":
            response_text = policy_agent(user_input)
            st.session_state['current_visual'] = "policy_text" 
        elif intent == "investment":
            response_text = investment_agent(user_input)
            st.session_state['current_visual'] = "investment_table" 
        elif intent == "status":
            response_text = "全域态势 Agent 已切换大屏视角至 B 区，当前能耗实时数据已加载。（MVP 演示：视角已锁定）"
            st.session_state['current_visual'] = "map_image"
        else:
            response = model.generate_content(user_input)
            response_text = response.text
            st.session_state['current_visual'] = None 
            
        st.session_state.messages.append({"role": "assistant", "content": response_text})
    
    # 清除待处理状态，完成周期
    st.session_state['processed_input'] = None
    st.rerun() # 触发一次 Rerun 来刷新页面和对话框


# --- B. 主视觉渲染区 ---
with col_main:
    current_visual = st.session_state.get('current_visual')
    
    if current_visual == "investment_table":
        st.subheader("📊 产业链强链补链分析 (来自诸葛管家)")
        df = get_mock_investment_data()
        st.dataframe(df, hide_index=True)
        # 画个图：使用 Plotly 亮色模板
        fig = px.bar(df, x="企业名称", y="匹配度", color="产业链环节", 
                     title="目标企业匹配度评分",
                     template="plotly_white", 
                     color_discrete_sequence=px.colors.qualitative.Bold)
        st.plotly_chart(fig)
        
    elif current_visual == "map_image":
        st.subheader("🎥 园区数字孪生态势 (来自智慧视窗)")
        st.image("https://images.unsplash.com/photo-1517030386708-3f59e6933c06?q=80&w=2940&auto=format&fit=crop&ixlib=rb-4.0.3&ixid=M3wxMjA3fDB8MHxwaG90by1wYWdlfHx8fGVufDB8fHx8fA%3D%3D", 
                 caption="UE5 渲染实时数据流")
        
    elif current_visual == "policy_text":
        st.subheader("📄 政策检索结果 (来自政策申报 Agent)")
        st.markdown(f"**检索到的政策原文（片段）：**\n\n```markdown\n{POLICY_CONTEXT}\n```")
        st.info("Agent 的回答已在右侧对话框中呈现，上方展示了它检索的原始信息。")
    
    else:
        st.subheader("🌐 全域态势总览 - 等待指令中...")
        st.info("请在右侧对话框的输入框内输入指令，例如：查询首台套补贴的最高额度？")
        st.metric(label="园区今日总产值", value="¥ 1,240 万", delta="+8%", delta_color="inverse")