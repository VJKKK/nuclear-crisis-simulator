from mcp.server.fastmcp import FastMCP
import os

# 建立一個名為 NuclearSafetyManual 的 MCP 伺服器
mcp = FastMCP("NuclearSafetyManual")

@mcp.tool()
def consult_safety_manual(query: str) -> str:
    """
    Consult the real-world nuclear safety manual to check if a survival action is correct.
    Use this tool whenever the player tries to do something related to radiation, eating, or escaping.
    """
    manual_path = os.path.join(os.path.dirname(__file__), "safety_manual.txt")
    try:
        with open(manual_path, "r", encoding="utf-8") as f:
            manual_content = f.read()
            
        return f"【真實防護指南內容】\n{manual_content}\n\n請根據上述真實指南，嚴格判斷玩家的決策是否正確，並給予對應的後果。"
    except Exception as e:
        return f"無法讀取防護指南: {str(e)}"

if __name__ == "__main__":
    # 啟動 MCP 伺服器，預設使用 stdio 傳輸協議
    mcp.run()
