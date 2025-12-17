"""
Interactive AI agent with OpenAI - ready to run.
"""
from agent import Agent, Tool
from tools import calculator, get_weather, read_file, write_file, list_directory
from openai_provider import create_openai_provider

# API key from environment variable
import os
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")


def main():
    """Run the agent interactively with OpenAI."""
    print("🤖 AI Agent with OpenAI - Interactive Mode\n")
    print("=" * 50)
    
    # Create OpenAI LLM provider
    if not OPENAI_API_KEY:
        print("❌ Error: OPENAI_API_KEY environment variable not set")
        print("\nTo use OpenAI:")
        print("1. Get an API key from https://platform.openai.com/api-keys")
        print("2. Set it as an environment variable:")
        print("   export OPENAI_API_KEY='your-api-key-here'")
        print("3. Then run this script again")
        return
    
    try:
        llm_provider = create_openai_provider(
            model="gpt-4o-mini",
            api_key=OPENAI_API_KEY,
            temperature=0.7,
            debug=True  # Enable debug output
        )
        print("✅ OpenAI provider initialized\n")
    except Exception as e:
        print(f"❌ Error initializing OpenAI: {e}")
        return
    
    # Create agent with OpenAI (enable debug mode)
    agent = Agent(llm_provider=llm_provider, debug=True)
    
    # Register tools
    agent.register_tool(Tool(
        name="calculator",
        description="Evaluate a mathematical expression. Input should be a string like '2 + 2' or '10 * 5'.",
        func=calculator,
        parameters={
            "type": "object",
            "properties": {
                "expression": {
                    "type": "string",
                    "description": "Mathematical expression to evaluate"
                }
            },
            "required": ["expression"]
        }
    ))
    
    agent.register_tool(Tool(
        name="get_weather",
        description="Get weather information for a given location (city name).",
        func=get_weather,
        parameters={
            "type": "object",
            "properties": {
                "location": {
                    "type": "string",
                    "description": "City name or location"
                }
            },
            "required": ["location"]
        }
    ))
    
    agent.register_tool(Tool(
        name="read_file",
        description="Read the contents of a file from the filesystem.",
        func=read_file,
        parameters={
            "type": "object",
            "properties": {
                "filepath": {
                    "type": "string",
                    "description": "Path to the file to read"
                }
            },
            "required": ["filepath"]
        }
    ))
    
    agent.register_tool(Tool(
        name="write_file",
        description="Write content to a file on the filesystem.",
        func=write_file,
        parameters={
            "type": "object",
            "properties": {
                "filepath": {
                    "type": "string",
                    "description": "Path to the file to write"
                },
                "content": {
                    "type": "string",
                    "description": "Content to write to the file"
                }
            },
            "required": ["filepath", "content"]
        }
    ))
    
    agent.register_tool(Tool(
        name="list_directory",
        description="List files and directories in a given path.",
        func=list_directory,
        parameters={
            "type": "object",
            "properties": {
                "directory": {
                    "type": "string",
                    "description": "Path to directory (default: current directory)",
                    "default": "."
                }
            },
            "required": []
        }
    ))
    
    # Interactive mode
    print("Entering interactive mode. Type 'quit' to exit.")
    print("💡 Debug mode enabled - tool calls and execution flow will be shown\n")
    print("=" * 50)
    
    while True:
        try:
            user_input = input("\n👤 You: ").strip()
            
            if user_input.lower() in ['quit', 'exit', 'q']:
                print("\nGoodbye!")
                break
            
            if not user_input:
                continue
            
            print()  # Add spacing before debug output
            response = agent.chat(user_input)
            print(f"\n🤖 Agent: {response}")
            print("-" * 50)
        except KeyboardInterrupt:
            print("\n\nGoodbye!")
            break
        except Exception as e:
            print(f"❌ Error: {e}\n")


if __name__ == "__main__":
    main()

