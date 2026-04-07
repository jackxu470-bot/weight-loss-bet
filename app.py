import streamlit as st
import pandas as pd
import datetime
import os
import random

# --- 1. 用户名单与话术库 ---
# --- 1. 用户名单与话术库 ---
# 初始密码我统一设为了 8888，你可以通知大家登录后找你修改，或者直接用这个
USER_DB = {
    "小花": "8888",
    "松松": "8888",
    "雅洁": "8888",
    "梅林": "8888",
    "黄金": "8888",
    "康康": "8888",
    "霹雳": "8888",
    "静静": "8888"
}

QUOTES = {
    "A": ["干得漂亮！脂肪正在你的身体里集体‘败诉’！", "你是减重界的律政先锋，连卡路里都要绕道而行！"],
    "B": ["积跬步以至千里，每一克脂肪的流失都是奖金的脚步。", "稳扎稳打才是王道，方向正确就不怕路远。"],
    "C": ["监测到数据陷入‘僵局’。请立即自查是否有违规进食行为！", "天平陷入了沉思，它在等你给它一个下降的理由。"],
    "D": ["严重警告！你的体重正在违约边缘试探，奖金正在离你远去！", "你在给对手送钱！请立即停止你的增产行为！"]
}

# --- 2. 数据存储逻辑 ---
DB_FILE = "weight_records.csv"

def load_data():
    if os.path.exists(DB_FILE):
        return pd.read_csv(DB_FILE)
    return pd.DataFrame(columns=["date", "user", "weight"])

def save_weight(user, weight):
    df = load_data()
    new_entry = pd.DataFrame([[str(datetime.date.today()), user, weight]], columns=["date", "user", "weight"])
    df = pd.concat([df, new_entry], ignore_index=True)
    df.to_csv(DB_FILE, index=False)

# --- 3. UI 界面 ---
st.set_page_config(page_title="减重对赌指挥部", layout="centered")
st.title("🏆 减重对赌生存赛")

# 登录逻辑
st.sidebar.header("🔒 成员登录")
selected_user = st.sidebar.selectbox("选择你的姓名", ["请选择"] + list(USER_DB.keys()))
password = st.sidebar.text_input("个人口令", type="password")

if selected_user != "请选择" and password == USER_DB[selected_user]:
    st.sidebar.success(f"已认证：{selected_user}")
    
    st.subheader(f"📍 今日打卡：{selected_user}")
    weight_input = st.number_input("请输入称重数据 (kg)", min_value=30.0, max_value=200.0, step=0.1, format="%.1f")
    
    if st.button("🚀 提交今日数据"):
        df_history = load_data()
        user_history = df_history[df_history['user'] == selected_user]
        
        if not user_history.empty:
            last_w = user_history.iloc[-1]['weight']
            diff = weight_input - last_w
            cat = "A" if diff < -0.5 else ("B" if diff < 0 else ("C" if diff == 0 else "D"))
            save_weight(selected_user, weight_input)
            msg = random.choice(QUOTES[cat])
            if cat in ["A", "B"]:
                st.balloons()
                st.success(f"打卡成功！减重 {abs(diff):.1f}kg。{msg}")
            elif cat == "C":
                st.warning(f"数据录入成功。{msg}")
            else:
                st.error(f"反弹警告！增加了 {diff:.1f}kg。{msg}")
        else:
            save_weight(selected_user, weight_input)
            st.success("初始体重录入成功！")

    st.divider()
    st.subheader("📊 实时减重排行榜")
    all_data = load_data()
    if not all_data.empty:
        rank_list = []
        for name in USER_DB.keys():
            personal = all_data[all_data['user'] == name]
            if not personal.empty:
                start = personal.iloc[0]['weight']
                current = personal.iloc[-1]['weight']
                change = (current - start) / start
                rank_list.append({"成员": name, "起始(kg)": start, "当前(kg)": current, "总减重比": f"{change:.2%}"})
        if rank_list:
            st.table(pd.DataFrame(rank_list).sort_values(by="总减重比"))
else:
    st.warning("请在左侧侧边栏输入正确口令。")
