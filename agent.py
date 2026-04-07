from typing import Annotated
from typing_extensions import TypedDict

from dotenv import load_dotenv
from langchain_core.messages import SystemMessage
from langchain_openai import ChatOpenAI
from langgraph.graph import StateGraph, START
from langgraph.graph.message import add_messages
from langgraph.prebuilt import ToolNode, tools_condition

from tools import search_flights, search_hotels, calculate_budget

load_dotenv()

# ============================================================
# 1. Đọc System Prompt
# ============================================================

with open("system_prompt.txt", "r", encoding="utf-8") as f:
    SYSTEM_PROMPT = f.read()

# ============================================================
# 2. State của agent
# ============================================================

class AgentState(TypedDict):
    messages: Annotated[list, add_messages]

# ============================================================
# 3. Khởi tạo model + tools
# ============================================================

tools_list = [
    search_flights,
    search_hotels,
    calculate_budget,
]

llm = ChatOpenAI(
    model="gpt-4o-mini",
    temperature=0
)

llm_with_tools = llm.bind_tools(tools_list)

# ============================================================
# 4. Agent node
# ============================================================

def agent_node(state: AgentState):
    messages = state["messages"]

    # Luôn chỉ giữ đúng 1 system prompt ở đầu
    filtered_messages = [
        msg for msg in messages
        if not isinstance(msg, SystemMessage)
    ]

    messages_with_system = [
        SystemMessage(content=SYSTEM_PROMPT),
        *filtered_messages
    ]

    response = llm_with_tools.invoke(messages_with_system)

    # Logging dễ đọc
    if getattr(response, "tool_calls", None):
        for tc in response.tool_calls:
            args_str = ", ".join(
                f"{k}={v}" for k, v in tc["args"].items()
            )
            print(f"  🔧 Gọi tool: {tc['name']}({args_str})")
    else:
        print("  💬 Trả lời trực tiếp")

    return {
        "messages": [response]
    }

# ============================================================
# 5. Build graph
# ============================================================

builder = StateGraph(AgentState)

builder.add_node("agent", agent_node)

tool_node = ToolNode(tools_list)
builder.add_node("tools", tool_node)

builder.add_edge(START, "agent")
builder.add_conditional_edges("agent", tools_condition)
builder.add_edge("tools", "agent")

graph = builder.compile()

# ============================================================
# 6. CLI Chat Loop có nhớ lịch sử
# ============================================================

if __name__ == "__main__":
    print("=" * 60)
    print(" TravelBuddy – Trợ lý Du lịch Thông minh")
    print(" Gõ 'quit', 'exit' hoặc 'q' để thoát")
    print("=" * 60)

    # lưu toàn bộ hội thoại
    conversation_history = []

    while True:
        user_input = input("\nBạn: ").strip()

        # bỏ qua input rỗng
        if not user_input:
            continue

        # thoát chương trình
        if user_input.lower() in ("quit", "exit", "q"):
            print("\nTravelBuddy: Tạm biệt! Chúc bạn có chuyến đi vui vẻ ✈️")
            break

        # thêm câu mới của user vào lịch sử dưới dạng tuple
        conversation_history.append(("human", user_input))

        print("\nTravelBuddy đang suy nghĩ...\n")

        try:
            result = graph.invoke(
                {
                    "messages": conversation_history
                },
                config={
                    "recursion_limit": 10
                }
            )

            # message cuối cùng luôn là phản hồi cuối của AI
            final_message = result["messages"][-1]

            print(f"TravelBuddy: {final_message.content}")

            # cập nhật toàn bộ lịch sử để nhớ context
            conversation_history = result["messages"]

        except Exception as e:
            print(
                "\nTravelBuddy: Xin lỗi, đã xảy ra lỗi khi xử lý yêu cầu."
            )
            print(f"Chi tiết lỗi: {e}")

            # rollback câu vừa nhập để lịch sử không bị sai
            if conversation_history:
                conversation_history.pop()