from langgraph.graph import StateGraph,START,add_messages
from langgraph.prebuilt import ToolNode,tools_condition
from typing_extensions import TypedDict
from typing import Annotated
import asyncio
from langchain_groq import ChatGroq
from langchain_mcp_adapters.client import MultiServerMCPClient
import os
from dotenv import load_dotenv
load_dotenv()


server_config = {
    "my_tools": {
        "url": "http://127.0.0.1:8001/mcp",
        "transport": "streamable_http"
    }
}

mcp_client = MultiServerMCPClient(server_config)


class State(TypedDict):
    messages:Annotated[list,add_messages]

llm = ChatGroq(
    model=os.getenv("GROQ_MODEL_NAME"),
    api_key=os.getenv("GROQ_API_KEY")
)

async def main():
    tools =await mcp_client.get_tools()
    llm_with_tools = llm.bind_tools(tools)

    def tool_calling_llm(state: State):
        return {"messages": [llm_with_tools.invoke(state["messages"])]}
    
    builder = StateGraph(State)

    builder.add_node("tool_calling_llm",tool_calling_llm)
    builder.add_node("tools",ToolNode(tools))

    builder.add_edge(START,"tool_calling_llm")
    builder.add_conditional_edges("tool_calling_llm",tools_condition)
    builder.add_edge("tools","tool_calling_llm")

    graph = builder.compile()

    response = await graph.ainvoke({"messages": input("Enter the goal for the agent:  ")})
    for m in response["messages"]:
        m.pretty_print()

asyncio.run(main())