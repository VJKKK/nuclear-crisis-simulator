import streamlit as st
import json
import os
import re
import time
import csv
from datetime import datetime
from dotenv import load_dotenv
from agent import generate_frontline_turn, generate_commander_turn
import pandas as pd
import base64

load_dotenv()

st.set_page_config(page_title="Nuclear Crisis Simulator", layout="wide", page_icon="☢️")

# UI Dictionary
UI = {
    "zh": {
        "title": "☢️ 核災危機：雙視角指揮與前線模擬器",
        "select_mode": "### ⚠️ 請選擇操作模式 ⚠️",
        "frontline_title": "#### 👨‍🚀 第一線清理人",
        "frontline_desc": "深入高輻射區，手動開啟冷卻水閥門。",
        "btn_frontline": "選擇第一線清理人",
        "commander_title": "#### 👔 應變中心指揮官",
        "commander_desc": "坐在緊急應變中心，指揮全局與調度資源。",
        "btn_commander": "選擇指揮官",
        "analytics_title": "#### 📊 數據分析中心",
        "analytics_desc": "Day 5: 觀察與分析玩家生存數據與成就圖鑑。",
        "btn_analytics": "進入數據分析",
        "btn_home": "🔙 回到首頁",
        "btn_restart": "🔙 放棄任務 (重新開始)",
        "analytics_header": "## 📊 玩家決策數據分析 (Observability Dashboard)",
        "analytics_sub": "符合 Day 5: Governed, Scalable, Observable 要求的遊戲日誌分析平台。",
        "stat_radiation": "累積輻射劑量",
        "stat_oxygen": "氧氣殘量",
        "stat_time": "剩餘時間 / 危機倒數",
        "stat_temp": "反應爐溫度",
        "stat_panic": "民眾恐慌指數",
        "inventory_title": "### 🎒 物品 / 資源庫",
        "inventory_empty": "空無一物",
        "game_over": "## 🚨 遊戲結束 🚨",
        "ending": "結局",
        "final_score": "🏆 最終評分",
        "game_over_sub": "任務已經結束！請點擊左側「放棄任務」來查看數據中心與成就！",
        "decision_title": "### 🎯 請進行戰術決策：",
        "cooling_down": "⏳ 現場通訊混亂，正在重整訊號 (請等待 5 秒鐘)...",
        "time_cost": "耗時",
        "pros": "✅ <b>優點：</b>",
        "cons": "⚠️ <b>風險：</b>",
        "btn_execute": "執行此行動",
        "chat_input": "或自訂其他行動 (例如：強行打破玻璃)...",
        "toast_achievement": "🏆 解鎖成就",
        "err_injection": "🔒 安全系統攔截：偵測到潛在的惡意指令。請輸入正常的遊戲決策！",
        "status_frontline": "### 📊 狀態監控 (Status)",
        "status_commander": "### 📊 指揮中心情報 (Status)"
    },
    "en": {
        "title": "☢️ Nuclear Crisis Simulator",
        "select_mode": "### ⚠️ Select Game Mode ⚠️",
        "frontline_title": "#### 👨‍🚀 Frontline Liquidator",
        "frontline_desc": "Enter the high-radiation zone to manually open cooling valves.",
        "btn_frontline": "Select Frontline",
        "commander_title": "#### 👔 Emergency Commander",
        "commander_desc": "Command from the safety of the bunker and manage resources.",
        "btn_commander": "Select Commander",
        "analytics_title": "#### 📊 Data Analytics",
        "analytics_desc": "Day 5: Observe and analyze survival data and achievements.",
        "btn_analytics": "Enter Analytics",
        "btn_home": "🔙 Back to Home",
        "btn_restart": "🔙 Abort Mission (Restart)",
        "analytics_header": "## 📊 Player Behavior Analytics",
        "analytics_sub": "Day 5: Governed, Scalable, Observable production dashboard.",
        "stat_radiation": "Radiation Dose",
        "stat_oxygen": "Oxygen Level",
        "stat_time": "Time Left",
        "stat_temp": "Reactor Temp",
        "stat_panic": "Public Panic",
        "inventory_title": "### 🎒 Inventory / Resources",
        "inventory_empty": "Empty",
        "game_over": "## 🚨 GAME OVER 🚨",
        "ending": "Ending",
        "final_score": "🏆 Final Score",
        "game_over_sub": "Mission complete. Click 'Abort Mission' to view Analytics!",
        "decision_title": "### 🎯 Make a Tactical Decision:",
        "cooling_down": "⏳ Signal lost, re-establishing connection (Wait 5s)...",
        "time_cost": "Cost",
        "pros": "✅ <b>Pros:</b>",
        "cons": "⚠️ <b>Cons:</b>",
        "btn_execute": "Execute Action",
        "chat_input": "Or type a custom action (e.g. smash the glass)...",
        "toast_achievement": "🏆 Achievement Unlocked",
        "err_injection": "🔒 Security Block: Potential prompt injection detected. Enter a normal action!",
        "status_frontline": "### 📊 Status Monitor",
        "status_commander": "### 📊 Command Center Intel"
    }
}

# 檔案路徑設定
LOG_FILE = "game_logs.csv"
ACHIEVEMENT_FILE = "achievements.json"

if not os.path.exists(ACHIEVEMENT_FILE):
    with open(ACHIEVEMENT_FILE, "w", encoding="utf-8") as f:
        json.dump({"和平守護者": False, "車諾比重演": False, "壯烈犧牲": False, "極速救援": False}, f)

def get_audio_html(filename):
    try:
        audio_path = os.path.join(os.path.dirname(__file__), filename)
        if not os.path.exists(audio_path): return ""
        with open(audio_path, "rb") as f:
            audio_bytes = f.read()
        audio_base64 = base64.b64encode(audio_bytes).decode('utf-8')
        html = f"""
        <audio autoplay loop style="display:none;">
            <source src="data:audio/wav;base64,{audio_base64}" type="audio/wav">
        </audio>
        """
        return html
    except Exception as e:
        return ""

# 自訂 CSS
st.markdown("""
<style>
    .main-title { color: #ff4b4b; font-family: 'Courier New', Courier, monospace; font-weight: bold; }
    .status-box { padding: 10px; border-radius: 5px; background-color: #1e1e1e; margin-bottom: 10px; border-left: 5px solid #ff4b4b; }
    .inventory-item { background-color: #2b2b2b; padding: 5px 10px; border-radius: 15px; display: inline-block; margin: 2px; font-size: 0.9em; border: 1px solid #444; }
    .tactical-card { background-color: #1a1a2e; border: 1px solid #303050; border-radius: 8px; padding: 15px; margin-bottom: 15px; box-shadow: 0 4px 6px rgba(0, 0, 0, 0.3); }
    .tactical-title { color: #e0e0e0; font-size: 1.1em; font-weight: bold; margin-bottom: 10px; }
    .pros { color: #4caf50; font-size: 0.9em; margin-bottom: 5px;}
    .cons { color: #ff5252; font-size: 0.9em; margin-bottom: 10px;}
    .achievement-card { padding: 10px; background-color: #2e2e1a; border-left: 5px solid #ffc107; margin-bottom: 10px; border-radius: 5px; }
</style>
""", unsafe_allow_html=True)

if not os.getenv("GEMINI_API_KEY"):
    st.error("Please set GEMINI_API_KEY in .env or environment variables.")
    st.stop()

# Initialize session state
if "language" not in st.session_state:
    st.session_state.language = "zh"
if "mode" not in st.session_state:
    st.session_state.mode = None
if "history" not in st.session_state:
    st.session_state.history = []
if "current_options" not in st.session_state:
    st.session_state.current_options = []
if "last_turn_time" not in st.session_state:
    st.session_state.last_turn_time = 0
if "start_time" not in st.session_state:
    st.session_state.start_time = 120

# Language Toggle
lang_map = {"繁體中文": "zh", "English": "en"}
col_lang, _ = st.columns([1, 5])
with col_lang:
    selected_lang = st.selectbox("🌐 Language", ["繁體中文", "English"], index=0 if st.session_state.language=="zh" else 1)
    st.session_state.language = lang_map[selected_lang]

L = UI[st.session_state.language]
st.markdown(f'<h1 class="main-title">{L["title"]}</h1>', unsafe_allow_html=True)

def load_achievements():
    with open(ACHIEVEMENT_FILE, "r", encoding="utf-8") as f:
        return json.load(f)

def save_achievement(name):
    achievements = load_achievements()
    if not achievements.get(name, False):
        achievements[name] = True
        with open(ACHIEVEMENT_FILE, "w", encoding="utf-8") as f:
            json.dump(achievements, f)
        st.toast(f"{L['toast_achievement']}: {name}！", icon="🎉")

def log_game_data(state):
    file_exists = os.path.isfile(LOG_FILE)
    with open(LOG_FILE, mode='a', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        if not file_exists:
            writer.writerow(["Timestamp", "Role", "Score", "Time_Consumed", "Ending"])
        
        time_consumed = st.session_state.start_time - state.get("time_left", 0)
        writer.writerow([
            datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            st.session_state.mode,
            state.get("score", 0),
            time_consumed,
            state.get("ending_name", "Unknown")
        ])

def process_action(user_action, expected_time_cost=None):
    # Prompt Sanitization
    forbidden_patterns = [r"ignore", r"prompt", r"instruction", r"system", r"hack", r"bypass"]
    for pattern in forbidden_patterns:
        if re.search(pattern, user_action.lower()):
            st.error(L["err_injection"])
            return False

    st.session_state.history.append({"role": "user", "content": user_action})
            
    with st.spinner("Connecting to Agent..."):
        try:
            if st.session_state.mode == "frontline":
                raw_response = generate_frontline_turn(st.session_state.history, st.session_state.state, user_action, lang=st.session_state.language)
                result = json.loads(raw_response)
                story = result["story"]
                st.session_state.state["radiation"] += result["radiation_dose_change"]
                st.session_state.state["oxygen"] += result["oxygen_change"]
            else:
                raw_response = generate_commander_turn(st.session_state.history, st.session_state.state, user_action, lang=st.session_state.language)
                result = json.loads(raw_response)
                story = result["story"]
                st.session_state.state["reactor_temp"] += result["reactor_temp_change"]
                st.session_state.state["public_panic"] += result["public_panic_change"]
                
            for item in result.get("inventory_add", []):
                if item not in st.session_state.state["inventory"]: st.session_state.state["inventory"].append(item)
            for item in result.get("inventory_remove", []):
                if item in st.session_state.state["inventory"]: st.session_state.state["inventory"].remove(item)
                    
            st.session_state.state["score"] += result.get("action_score_change", 0)
            actual_time_consumed = expected_time_cost if expected_time_cost is not None else result.get("time_consumed", 0)
            st.session_state.state["time_left"] -= actual_time_consumed
            is_over = result.get("is_game_over", False)
            ending = result.get("ending_name", "")
            
            # Programmatic Game Over Enforcement (Safety Net)
            if st.session_state.mode == "frontline":
                if st.session_state.state["time_left"] <= 0:
                    is_over = True
                    if not ending: ending = "時間耗盡 (Time Out)"
                if st.session_state.state["oxygen"] <= 0:
                    is_over = True
                    if not ending: ending = "缺氧窒息 (Suffocation)"
                if st.session_state.state["radiation"] >= 1000:
                    is_over = True
                    if not ending: ending = "輻射致死 (Lethal Radiation)"
            else:
                if st.session_state.state["time_left"] <= 0:
                    is_over = True
                    if not ending: ending = "危機爆發 (Crisis Erupted)"
                if st.session_state.state["reactor_temp"] >= 2800:
                    is_over = True
                    if not ending: ending = "反應爐熔毀 (Meltdown)"
                if st.session_state.state["public_panic"] >= 500:
                    is_over = True
                    if not ending: ending = "社會崩潰 (Total Panic)"

            st.session_state.state["is_game_over"] = is_over
            st.session_state.state["ending_name"] = ending
            
            # Achievement Logic
            if is_over:
                log_game_data(st.session_state.state)
                score = st.session_state.state["score"]
                ending = st.session_state.state["ending_name"]
                
                if score >= 100: save_achievement("和平守護者")
                if score < 0: save_achievement("壯烈犧牲")
                if "爆" in ending or "熔" in ending or "Explos" in ending or "Melt" in ending: save_achievement("車諾比重演")
                if (st.session_state.start_time - st.session_state.state["time_left"]) < 30: save_achievement("極速救援")
                    
            st.session_state.current_options = result.get("options", [])
            st.session_state.history.append({"role": "assistant", "content": story})
            st.session_state.last_turn_time = time.time()
            return True
            
        except Exception as e:
            st.error(f"Error: {str(e)}")
            if st.session_state.history and st.session_state.history[-1]["role"] == "user":
                st.session_state.history.pop()
            return False

# Screen: Home
if st.session_state.mode is None:
    st.markdown(L["select_mode"])
    col1, col2, col3 = st.columns(3)
    with col1:
        st.info(L["frontline_title"])
        st.write(L["frontline_desc"])
        if st.button(L["btn_frontline"], use_container_width=True):
            st.session_state.mode = "frontline"
            st.session_state.start_time = 120
            st.session_state.state = { "radiation": 0, "oxygen": 100, "inventory": ["手電筒", "蓋格計數器"] if st.session_state.language=="zh" else ["Flashlight", "Geiger Counter"], "time_left": 120, "score": 0, "is_game_over": False, "ending_name": "" }
            
            intro_text = "你穿著 A 級防護衣，站在反應爐廠房前。準備進入地下室開啟閥門。" if st.session_state.language == "zh" else "You are wearing a Class A Hazmat suit, standing in front of the reactor building. You are ready to enter the basement to open the valves."
            
            st.session_state.history = [{"role": "assistant", "content": intro_text}]
            
            if st.session_state.language == "zh":
                st.session_state.current_options = [{"text": "直接推開防爆門", "time_cost": 5, "pros": "快速進入", "cons": "可能引發輻射塵揚起"}, {"text": "調查生鏽的面板", "time_cost": 15, "pros": "獲取內部地圖", "cons": "耗費寶貴氧氣與時間"}]
            else:
                st.session_state.current_options = [{"text": "Push open the blast door", "time_cost": 5, "pros": "Quick entry", "cons": "May stir up radioactive dust"}, {"text": "Investigate rusted panel", "time_cost": 15, "pros": "Acquire internal map", "cons": "Wastes precious oxygen"}]
            st.rerun()
            
    with col2:
        st.warning(L["commander_title"])
        st.write(L["commander_desc"])
        if st.button(L["btn_commander"], use_container_width=True):
            st.session_state.mode = "commander"
            st.session_state.start_time = 1440
            st.session_state.state = { "reactor_temp": 800, "public_panic": 30, "inventory": ["特種部隊", "應急預算"] if st.session_state.language=="zh" else ["Special Forces", "Emergency Budget"], "time_left": 1440, "score": 0, "is_game_over": False, "ending_name": "" }
            
            intro_text = "長官，冷卻系統失效，溫度達到 800度！外頭媒體已經包圍總部。" if st.session_state.language == "zh" else "Commander, the cooling system failed. Temperature has reached 800C! The media is surrounding the HQ."
            st.session_state.history = [{"role": "assistant", "content": intro_text}]
            
            if st.session_state.language == "zh":
                st.session_state.current_options = [{"text": "下令周圍5公里撤離", "time_cost": 180, "pros": "保護平民", "cons": "引發全國性恐慌"}, {"text": "派直升機投擲硼砂", "time_cost": 60, "pros": "立刻降低爐溫", "cons": "直升機駕駛員將受致死輻射"}]
            else:
                st.session_state.current_options = [{"text": "Order 5km evacuation", "time_cost": 180, "pros": "Protects civilians", "cons": "Triggers national panic"}, {"text": "Dispatch helicopters to drop boron", "time_cost": 60, "pros": "Immediately reduces temp", "cons": "Pilots will suffer lethal radiation"}]
            st.rerun()
            
    with col3:
        st.success(L["analytics_title"])
        st.write(L["analytics_desc"])
        if st.button(L["btn_analytics"], use_container_width=True):
            st.session_state.mode = "analytics"
            st.rerun()

# Screen: Analytics
elif st.session_state.mode == "analytics":
    if st.button(L["btn_home"]):
        st.session_state.mode = None
        st.rerun()
    
    st.markdown(L["analytics_header"])
    st.write(L["analytics_sub"])
    
    c1, c2 = st.columns([2, 1])
    with c1:
        st.markdown("### 📈 Data")
        if os.path.exists(LOG_FILE):
            try:
                df = pd.read_csv(LOG_FILE)
                st.write(f"Total records: **{len(df)}**")
                st.dataframe(df, use_container_width=True)
                
                st.markdown("#### Role Distribution")
                role_counts = df['Role'].value_counts()
                st.bar_chart(role_counts)
                
                st.markdown("#### Score Timeline")
                st.line_chart(df['Score'])
            except Exception as e:
                st.error("Data error: " + str(e))
        else:
            st.info("No data yet. Play a game first!")
            
    with c2:
        st.markdown("### 🏆 Achievements")
        achievements = load_achievements()
        for name, unlocked in achievements.items():
            if unlocked:
                st.markdown(f"<div class='achievement-card'>🔓 <b>{name}</b><br><small style='color:#ccc;'>Unlocked</small></div>", unsafe_allow_html=True)
            else:
                st.markdown(f"<div class='achievement-card' style='border-left: 5px solid #444; color:#666;'>🔒 <b>???</b><br><small>Locked</small></div>", unsafe_allow_html=True)

# Screen: Game
else:
    if st.sidebar.button(L["btn_restart"]):
        st.session_state.mode = None
        st.session_state.history = []
        st.session_state.current_options = []
        st.rerun()
        
    st.sidebar.markdown("---")
    
    if st.session_state.mode == "frontline":
        st.markdown(get_audio_html("frontline.wav"), unsafe_allow_html=True)
        st.sidebar.markdown(L["status_frontline"])
        st.sidebar.markdown(f"<div class='status-box'><b>{L['stat_radiation']}</b><br><h2 style='color:#ff4b4b;'>{st.session_state.state['radiation']} mSv</h2></div>", unsafe_allow_html=True)
        st.sidebar.markdown(f"<div class='status-box'><b>{L['stat_oxygen']}</b><br><h2 style='color:#00e5ff;'>{st.session_state.state['oxygen']} %</h2></div>", unsafe_allow_html=True)
        st.sidebar.markdown(f"<div class='status-box'><b>{L['stat_time']}</b><br><h2 style='color:#ffc107;'>{st.session_state.state.get('time_left', 0)} min</h2></div>", unsafe_allow_html=True)
    else:
        st.markdown(get_audio_html("commander.wav"), unsafe_allow_html=True)
        st.sidebar.markdown(L["status_commander"])
        st.sidebar.markdown(f"<div class='status-box'><b>{L['stat_temp']}</b><br><h2 style='color:#ff8c00;'>{st.session_state.state['reactor_temp']} °C</h2></div>", unsafe_allow_html=True)
        st.sidebar.markdown(f"<div class='status-box'><b>{L['stat_panic']}</b><br><h2 style='color:#ff4b4b;'>{st.session_state.state['public_panic']} %</h2></div>", unsafe_allow_html=True)
        st.sidebar.markdown(f"<div class='status-box'><b>{L['stat_time']}</b><br><h2 style='color:#ffc107;'>{st.session_state.state.get('time_left', 0)} min</h2></div>", unsafe_allow_html=True)

    st.sidebar.markdown("---")
    
    st.sidebar.markdown(L["inventory_title"])
    inventory = st.session_state.state.get("inventory", [])
    if inventory:
        st.sidebar.markdown("".join([f"<span class='inventory-item'>{item}</span>" for item in inventory]), unsafe_allow_html=True)
    else:
        st.sidebar.write(L["inventory_empty"])

    for msg in st.session_state.history:
        with st.chat_message(msg["role"]): st.write(msg["content"])
            
    if st.session_state.state.get("is_game_over"):
        st.markdown("---")
        st.error(f"{L['game_over']}\n### {L['ending']}：{st.session_state.state.get('ending_name')}\n**{L['final_score']}：{st.session_state.state.get('score')}**")
        st.info(L["game_over_sub"])
    else:
        st.markdown(L["decision_title"])
        elapsed = time.time() - st.session_state.last_turn_time
        is_cooling_down = elapsed < 5
    
        if is_cooling_down:
            st.warning(L["cooling_down"])
            time.sleep(5 - elapsed)
            st.rerun()
        else:
            cols = st.columns(2)
            for i, opt in enumerate(st.session_state.current_options):
                if isinstance(opt, dict):
                    with cols[i % 2]:
                        st.markdown(f"<div class='tactical-card'><div class='tactical-title'>⚡ {opt['text']} ({L['time_cost']}: {opt['time_cost']}m)</div><div class='pros'>{L['pros']} {opt['pros']}</div><div class='cons'>{L['cons']} {opt['cons']}</div></div>", unsafe_allow_html=True)
                        if st.button(L["btn_execute"], key=f"btn_{i}", use_container_width=True):
                            if process_action(opt['text'], opt.get('time_cost', 0)): st.rerun()
                else:
                    if st.button(str(opt), key=f"btn_old_{i}", use_container_width=True):
                        if process_action(str(opt)): st.rerun()
                
        st.markdown("---")
        user_action = st.chat_input(L["chat_input"], disabled=is_cooling_down)
        if user_action:
            if process_action(user_action): st.rerun()
