from langchain_mcp_adapters.client import MultiServerMCPClient
from langchain.agents import create_agent
from langchain.chat_models import init_chat_model
import os
import asyncio
from pathlib import Path
from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parent.parent/".env")
async def main():
    current_dir = os.path.dirname(os.path.abspath(__file__))
    mcp_client = os.path.join(current_dir, "my_first_agent_mcp.py")

    client = MultiServerMCPClient(
        {
            "Math":{
                "command":"python",
                "args":[mcp_client],
                "transport":"stdio"
            },
        }
    )
    tools = await client.get_tools()
    print("="*50)
    print("Tools available:")
    for tool in tools:
        print(f"- {tool.name}: {tool.description}")
    print("="*50)

    model = init_chat_model("openai:gpt-5.4-mini")


    agent = create_agent(
        model = model,
        tools = tools, 
    )

    async def run_agent(question:str):
        print(f"Question: {question}")
        print("-"*50)

        result = await agent.ainvoke({
            "messages":[{"role":"user","content":question}]
        })
        for msg in result["messages"]:
            if msg.type == "human":
                continue
            elif msg.type == "ai":
                if msg.tool_calls:
                    for tc in msg.tool_calls:
                     print(f"Agent thinks + calling:{tc['name']}({tc['args']})")
                elif msg.content:
                    print(f"Agent answer: {msg.content}")
            elif msg.type == "tool":
                print(f"Tool result: {msg.content}")
        print("-"*50)   

    await run_agent("what is 42 + 58")
    await run_agent("what is area of a rectangle whos lenght is 20 amd breadth is 12.")
if __name__ == "__main__":
    asyncio.run(main())

