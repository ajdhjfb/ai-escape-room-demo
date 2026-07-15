import streamlit as st
import requests
import os

# ===================== 1. 页面基础配置 =====================
st.set_page_config(page_title="AI密室逃脱Demo", layout="centered")
st.title("🔍 AI密室逃脱：复古书房")
st.caption("输入你的行动指令，和AI互动解谜逃出房间")

# ===================== 2. 大模型调用封装函数 =====================
def ai_reply(user_action):
    # 游戏系统设定：约束AI的行为，防止答非所问
    system_prompt = """
    你是密室逃脱游戏的主持人，全程保持游戏系统角色，不许跳出。
    【场景】玩家被困在复古书房里，房间有：书桌、书架、台灯、挂画。
    【解谜逻辑】
    1. 书桌抽屉里有一张纸条，写着密码3687
    2. 挂画后面有一个保险箱，输入正确密码能拿到钥匙
    3. 拿到钥匙后，玩家说「开门」则游戏胜利
    【回复规则】
    - 只描述玩家行动对应的场景结果，语言简洁，控制在80字内
    - 不许主动提示答案，不许剧透
    - 玩家行动不合理时，给出合理的失败反馈
    """

    # 拼接完整请求内容
    full_prompt = system_prompt + f"\n玩家行动：{user_action}\n场景结果："

    # ========== 这里替换成你自己的 API_KEY 和接口地址 ==========
    api_key = os.environ.get("ARK_API_KEY", "请在此处填入你的火山方舟API Key")
    model_endpoint = os.environ.get("ARK_ENDPOINT", "请在此处填入ep-开头的模型接入点ID")
    url = "https://ark.cn-beijing.volces.com/api/v3/chat/completions"

    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }
    data = {
        "model": model_endpoint,
        "temperature": 0.7,
        "messages": [{"role": "user", "content": full_prompt}]
    }

    try:
        res = requests.post(url, headers=headers, json=data, timeout=30)
        # 加上下面这行，终端会打印接口的完整返回内容
        print("接口完整返回：", res.text)
        return res.json()["choices"][0]["message"]["content"]
    except Exception as e:
        return f"网络异常，请重试。错误信息：{str(e)}"

# ===================== 3. 游戏状态管理（核心：页面刷新不丢数据） =====================
# 初始化对话历史和游戏状态
if "chat_log" not in st.session_state:
    st.session_state.chat_log = [
        {"role": "system", "content": "你醒来发现自己被困在一间复古书房里，大门紧锁。房间里有书桌、书架、台灯和一幅挂画。试着探索房间，找到钥匙逃出去吧！"}
    ]
    st.session_state.is_win = False  # 通关标记

# ===================== 4. 渲染对话界面 =====================
# 遍历展示所有对话记录
# 遍历展示所有对话记录
for msg in st.session_state.chat_log:
    if msg["role"] == "system":
        st.markdown(f"🏠 **系统**：{msg['content']}")
    else:
        st.markdown(f"🧑 **你**：{msg['content']}")

# ===================== 5. 处理玩家输入 =====================
if not st.session_state.is_win:
    user_input = st.text_input("输入你的行动，比如：打开书桌抽屉、检查挂画")
    if st.button("发送行动") and user_input:
        # 1. 保存玩家输入
        st.session_state.chat_log.append({"role": "user", "content": user_input})

        # 2. 判定通关条件
        has_key = any("钥匙" in msg["content"] for msg in st.session_state.chat_log)
        if "开门" in user_input and has_key:
            result = "🎉 恭喜你！用钥匙打开了房门，成功逃出书房！游戏通关！"
            st.session_state.is_win = True
        else:
            # 3. 调用AI生成场景回复
            result = ai_reply(user_input)

        # 4. 保存AI回复
        st.session_state.chat_log.append({"role": "system", "content": result})

        # 刷新页面
        st.experimental_rerun()
else:
    if st.button("🔄 重新开始游戏"):
        st.session_state.clear()
        st.experimental_rerun()
