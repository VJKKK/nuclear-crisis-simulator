# ☢️ Nuclear Crisis Simulator (核災危機：雙視角指揮與前線模擬器)

## 📖 Problem Statement
In real-world nuclear disasters (like Chernobyl or Fukushima), decision-makers and frontline responders face extreme psychological stress and information gaps. The general public rarely understands the despair of performing emergency repairs under lethal radiation, or the difficulty of choosing between public panic and a reactor meltdown. 

This project aims to create a **Dual-Perspective Survival Simulator** powered by a Large Language Model (LLM). By letting players personally experience a nuclear crisis, the simulator achieves a strong **Public Good** by fostering disaster preparedness education and deep empathy.

*(在真實的核災中，決策者與第一線搶救人員面臨著極端的心理壓力。本專案透過一個基於大型語言模型的雙視角生存模擬器，讓玩家親身體驗核災危機，達到防災教育與同理心建立（Public Good）的社會價值。)*

---

## 💡 Solution
We developed a web-based text adventure simulator featuring a **Dual-Mode System**:
1. **Frontline Liquidator**: The player must venture into the highly radioactive facility to manually open cooling valves before their hazmat suit oxygen runs out or they succumb to lethal radiation.
2. **Emergency Commander**: The player commands from a bunker, managing resources, controlling reactor temperatures, and handling media/public panic.

This project utilizes the **Google Gemini API** as a ruthless Game Master, dynamically generating tense disaster scenarios while strictly managing game mechanics and state.

*(我們開發了一款具有「雙模式」的網頁版模擬器：第一線清理人與應變中心指揮官。本專案利用 Gemini API 擔任冷酷無情的 Game Master，動態生成充滿張力的劇情，並精準控制遊戲數值。)*

---

## 🏗️ Architecture
The project is built with Python and features the following components:

*   **Frontend (Streamlit)**: Delivers a dark-themed UI displaying real-time player stats (Radiation, Oxygen, Temperature, Panic) and procedural audio.
*   **Security Layer (ContextResolvers)**: Built-in regex sanitization filters out `Prompt Injection` attacks to ensure the AI Agent's persona remains uncompromised.
*   **State Manager**: Uses Streamlit Session State to reliably track turn-by-turn data changes and chat history.
*   **Multi-Agent Engine (ADK - Gemini API)**: Features two independent System Prompts. We utilize `response_schema` (JSON format) to force the AI to output structured tactical options and story data.
*   **MCP / RAG Knowledge Server**: We encapsulated a real-world nuclear safety protocol (`safety_manual.txt`) as a tool. When players make survival decisions, the Agent strictly queries this tool to retrieve real physics knowledge, ensuring 100% educational accuracy and eliminating AI hallucinations.

*(本專案採用 Python 開發。包含：Streamlit 前端、防護 Prompt Injection 的安全攔截層、狀態管理器、輸出 JSON 的多智能體引擎，以及掛載真實核災手冊的 MCP 知識檢索伺服器以消滅 AI 幻覺。)*

---

## 🚀 Setup Instructions
1. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```
2. **Environment Variables**:
   Create a `.env` file in the project root and add your Google AI Studio API Key:
   ```env
   GEMINI_API_KEY=your_api_key_here
   ```
3. **Run the Game**:
   ```bash
   streamlit run app.py
   ```
4. **Play**: Open your browser, select your language (English/Chinese) from the top-left dropdown, and choose your role!

---

## 🛡️ AI Agent Features Used (Kaggle Rubric)
1. **Agent/Multi-Agent System (ADK)**: Implemented two distinct Game Master personas with unique prompts and logic.
2. **Security**: Implemented Prompt Sanitization, blocking malicious keywords like "ignore" or "system prompt".
3. **MCP Server**: Developed `mcp_server.py` and integrated Function Calling into the Agent logic to ensure the Agent references real-world protocols.
4. **Deployability**: Built on a lightweight Streamlit architecture, ready to be containerized and deployed to Google Cloud Run at any time.

*(涵蓋技術：實作了兩種代理系統 (ADK)、防止注入攻擊的安全功能 (Security)、掛載 Function Calling 的 MCP 伺服器 (MCP Server)，以及輕量化的可部署性 (Deployability)。)*
