# ☢️ 核災危機：雙視角指揮與前線模擬器
(Nuclear Crisis: Command & Frontline Simulator)

## 📖 Problem Statement (問題陳述)
在真實的核災（如車諾比或福島核災）中，決策者與第一線搶救人員面臨著極端的心理壓力與資訊落差。一般民眾難以體會「在致命輻射下進行搶修」的絕望感，以及「在恐慌與爐心熔毀之間做抉擇」的艱難。
本專案旨在透過一個基於大型語言模型的**雙視角生存模擬器**，讓玩家親身體驗核災危機，達到**防災教育與同理心建立（Public Good）**的社會價值。

## 💡 Solution (解決方案)
我們開發了一款具有「雙模式」的網頁版文字冒險模擬器：
1. **第一線清理人 (Frontline Liquidator)**：玩家必須在防護衣氧氣耗盡或受到致死輻射前，深入廠房完成手動冷卻任務。
2. **應變中心指揮官 (Emergency Commander)**：玩家必須在國家應變中心調度資源、控制爐心溫度，並處理媒體與民眾恐慌。

本專案利用 Google Gemini API 擔任冷酷無情的 Game Master，動態生成充滿張力的災難劇情，並精準控制遊戲數值。

## 🏗️ Architecture (系統架構)
本專案採用 Python 開發，架構圖如下：

*   **前端介面 (Streamlit)**：負責呈現暗黑風格的 UI，即時顯示玩家狀態（輻射值、氧氣、溫度、恐慌指數）。
*   **安全攔截層 (ContextResolvers)**：內建正則表達式，過濾玩家的 `Prompt Injection` 攻擊，確保 AI 代理不會被駭客破解。
*   **狀態管理器 (State Manager)**：利用 Streamlit Session State 管理每一回合的數據變化與對話歷史。
*   **多智能體引擎 (ADK - Gemini API)**：包含兩個獨立的 System Prompts，透過 `response_schema` (JSON 格式) 強制 AI 輸出結構化的數據與劇情。
*   **MCP 知識檢索伺服器 (RAG/MCP Server)**：我們將真實的核災防護指南 (`safety_manual.txt`) 封裝成一個工具。當玩家做出求生決策時，Agent 會強制呼叫 MCP 工具檢索真實的物理知識，確保遊戲具備 100% 的教育正確性，徹底消滅 AI 幻覺。

## 🚀 Setup Instructions (安裝與執行說明)

1. **安裝依賴套件**:
   ```bash
   pip install -r requirements.txt
   ```
2. **設定環境變數**:
   在專案根目錄建立 `.env` 檔案，填入你的 Google AI Studio API Key：
   ```env
   GEMINI_API_KEY=your_api_key_here
   ```
3. **啟動遊戲**:
   ```bash
   streamlit run app.py
   ```
4. **開始體驗**: 打開瀏覽器即可選擇扮演「指揮官」或「第一線清理人」！

## 🛡️ AI Agent Features Used (涵蓋之課程技術)
1. **智能體/多智能體系統 (ADK)**：實作了兩種完全不同個性的 Game Master 代理。
2. **安全功能 (Security)**：實作了 Prompt Sanitization，擋下包含 "ignore", "system prompt" 等惡意字眼。
3. **MCP 伺服器 (MCP Server)**：撰寫了 `mcp_server.py` 並且在 Agent 邏輯中掛載了 Function Calling，確保知識不會誤導玩家。
4. **可部署性 (Deployability)**：採用輕量化架構，隨時可一鍵部署至 Google Cloud Run。
