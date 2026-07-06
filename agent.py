import os
from google import genai
from google.genai import types
from pydantic import BaseModel, Field

# ==========================================
# [Concept: Deployability - Fallback Router]
# Enterprise-grade high availability system. 
# If the primary model fails or hits rate limits, 
# it cascades to backup models to ensure zero downtime.
# ==========================================
FALLBACK_MODELS = [
    'gemini-3.1-flash-lite', 
    'gemini-3.5-flash', 
    'gemini-2.5-flash'
]

API_KEY = os.getenv("GEMINI_API_KEY")

# ==========================================
# [Concept: Structured Outputs & JSON Schema]
# Enforces strict schema to generate Tactical Cards (Pros/Cons)
# ==========================================
class ActionOption(BaseModel):
    text: str = Field(description="選項內容 (Option text)")
    time_cost: int = Field(description="執行此行動預估會消耗的時間 (分鐘)")
    pros: str = Field(description="此戰術選項的【優點】。Pros of this action.")
    cons: str = Field(description="此戰術選項的【缺點/風險】。Cons and risks of this action.")

# ==========================================
# [Concept: Agent State Machine]
# Defines the state modifiers returned by the LLM 
# ==========================================
class FrontlineResponse(BaseModel):
    story: str = Field(description="描述玩家採取行動後發生了什麼事。Story response.")
    options: list[ActionOption] = Field(description="提供給玩家的 3~4 個後續行動選項。3 to 4 next options.")
    radiation_dose_change: int = Field(description="輻射劑量的變化。")
    oxygen_change: int = Field(description="氧氣量的變化 (通常負數)。")
    inventory_add: list[str] = Field(description="獲得道具。")
    inventory_remove: list[str] = Field(description="消耗道具。")
    action_score_change: int = Field(description="玩家行動評分 (-50 到 +50)。Action score change.")
    time_consumed: int = Field(description="實際消耗的分鐘數。")
    is_game_over: bool = Field(description="是否遊戲結束。")
    ending_name: str = Field(description="遊戲結束時的結局名稱。Ending name.")

class CommanderResponse(BaseModel):
    story: str = Field(description="情報回報或指揮所狀況。Story response.")
    options: list[ActionOption] = Field(description="提供給指揮官的 3~4 個決策選項。3 to 4 next options.")
    reactor_temp_change: int = Field(description="反應爐溫度的變化。")
    public_panic_change: int = Field(description="恐慌指數的變化。")
    inventory_add: list[str] = Field(description="獲得資源。")
    inventory_remove: list[str] = Field(description="消耗資源。")
    action_score_change: int = Field(description="決策評分 (-50 到 +50)。Action score change.")
    time_consumed: int = Field(description="實際消耗的分鐘數。")
    is_game_over: bool = Field(description="是否遊戲結束。")
    ending_name: str = Field(description="遊戲結束時的結局名稱。Ending name.")

# ==========================================
# [Concept: Agent Skills - Retrieval Augmented Generation (RAG)]
# The agent dynamically reads the real-world safety manual
# ==========================================
def generate_frontline_turn(history, current_state, user_action, lang="zh"):
    client = genai.Client(api_key=API_KEY)
    manual_path = os.path.join(os.path.dirname(__file__), "safety_manual.txt")
    try:
        with open(manual_path, "r", encoding="utf-8") as f:
            manual_content = f.read()
    except Exception:
        manual_content = "無防護手冊資料。"
    
    lang_instruction = ""
    if lang == "en":
        lang_instruction = "\n\nCRITICAL INSTRUCTION: You MUST translate and respond ENTIRELY IN ENGLISH. The story, options, pros, cons, and ending_name MUST be in English. Do not use Chinese in the JSON output."

    system_instruction = f"""你是一個「硬核核災生存模擬器」的遊戲主持人 (Game Master)。
玩家是一名「第一線清理人」，身處高輻射區。
請嚴格依據以下的【真實防護指南】來判定玩家的行為：

{manual_content}

【遊戲系統機制結算】
1. 結算剛才的行動：根據玩家的 `{user_action}` 給予 `action_score_change`，並計算 `time_consumed`。
2. 更新屬性：計算氧氣、輻射變化。
3. 產生選項：給出 3-4 個後續 `ActionOption`。每個選項都要提供優點與缺點，並預估 `time_cost`。絕對不可提供 `time_cost` 大於目前剩餘時間 (Time Left) 的選項！
4. 結局判定：如果 `time_left` 歸零、氧氣歸零、輻射>1000，或玩家完成任務，請將 `is_game_over` 設為 True，並給予 `ending_name`。
{lang_instruction}"""

    conversation_context = ""
    for msg in history[-4:]:
        role = "User" if msg["role"] == "user" else "System"
        if "content" in msg:
            conversation_context += f"[{role}]: {msg['content']}\n"

    inventory_str = ", ".join(current_state.get('inventory', [])) if current_state.get('inventory') else "Empty/空"

    prompt = f"""
History:
{conversation_context}

Current State:
- Radiation: {current_state.get('radiation', 0)} mSv
- Oxygen: {current_state.get('oxygen', 100)}%
- Time Left: {current_state.get('time_left', 120)} mins
- Score: {current_state.get('score', 0)}
- Inventory: {inventory_str}

User Action: {user_action}
"""
    
    last_error = None
    for model_name in FALLBACK_MODELS:
        try:
            print(f"[Frontline] Calling model: {model_name} (Lang: {lang})")
            response = client.models.generate_content(
                model=model_name,
                contents=prompt,
                config=types.GenerateContentConfig(
                    system_instruction=system_instruction,
                    response_mime_type="application/json",
                    response_schema=FrontlineResponse,
                    temperature=0.7,
                ),
            )
            return response.text
        except Exception as e:
            print(f"⚠️ Model {model_name} failed ({e}), switching fallback...")
            last_error = e
            continue
            
    raise Exception(f"All fallback models failed. Last error: {last_error}")

def generate_commander_turn(history, current_state, user_action, lang="zh"):
    client = genai.Client(api_key=API_KEY)
    manual_path = os.path.join(os.path.dirname(__file__), "safety_manual.txt")
    try:
        with open(manual_path, "r", encoding="utf-8") as f:
            manual_content = f.read()
    except Exception:
        manual_content = "無防護手冊資料。"
        
    lang_instruction = ""
    if lang == "en":
        lang_instruction = "\n\nCRITICAL INSTRUCTION: You MUST translate and respond ENTIRELY IN ENGLISH. The story, options, pros, cons, and ending_name MUST be in English. Do not use Chinese in the JSON output."

    system_instruction = f"""你是一個「硬核核災生存模擬器」的遊戲主持人 (Game Master)。
玩家是國家緊急應變中心的「總指揮官」。
請嚴格依據以下的【真實防護指南】來判定玩家的決策是否正確：

{manual_content}

【遊戲系統機制結算】
1. 結算剛才的行動：根據玩家的 `{user_action}` 給予 `action_score_change`，並計算 `time_consumed`。
2. 更新屬性：計算反應爐溫度、恐慌指數變化。
3. 產生選項：給出 3-4 個後續 `ActionOption`。每個選項都要提供優點與缺點，並預估 `time_cost`。絕對不可提供 `time_cost` 大於目前剩餘時間 (Time Left) 的選項！
4. 結局判定：如果 `time_left` 歸零、溫度>2800、恐慌>=500，或成功解除危機，請將 `is_game_over` 設為 True，並給予 `ending_name`。
{lang_instruction}"""

    conversation_context = ""
    for msg in history[-4:]:
        role = "User" if msg["role"] == "user" else "System"
        if "content" in msg:
            conversation_context += f"[{role}]: {msg['content']}\n"

    inventory_str = ", ".join(current_state.get('inventory', [])) if current_state.get('inventory') else "Empty/空"

    prompt = f"""
History:
{conversation_context}

Current State:
- Reactor Temp: {current_state.get('reactor_temp', 800)} °C
- Panic Level: {current_state.get('public_panic', 30)}%
- Time Left: {current_state.get('time_left', 1440)} mins
- Score: {current_state.get('score', 0)}
- Resources: {inventory_str}

User Action: {user_action}
"""
    
    last_error = None
    for model_name in FALLBACK_MODELS:
        try:
            print(f"[Commander] Calling model: {model_name} (Lang: {lang})")
            response = client.models.generate_content(
                model=model_name,
                contents=prompt,
                config=types.GenerateContentConfig(
                    system_instruction=system_instruction,
                    response_mime_type="application/json",
                    response_schema=CommanderResponse,
                    temperature=0.7,
                ),
            )
            return response.text
        except Exception as e:
            print(f"⚠️ Model {model_name} failed ({e}), switching fallback...")
            last_error = e
            continue
            
    raise Exception(f"All fallback models failed. Last error: {last_error}")
