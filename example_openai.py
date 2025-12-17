 p"""
Example of using the AI agent with OpenAI as the LLM provider.
"""
import os
from agent import Agent, Tool
from tools import calculator, get_weather, read_file, write_file, list_directory
from openai_provider import create_openai_provider


def main():
    """Example using OpenAI as LLM provider."""
    print("🤖 AI Agent with OpenAI - Example\n")
    print("=" * 50)
    
    # Check for API key
    if not os.getenv("OPENAI_API_KEY"):
        print("❌ Error: OPENAI_API_KEY environment variable not set")
        print("\nTo use OpenAI:")
        print("1. Get an API key from https://platform.openai.com/api-keys")
        print("2. Set it as an environment variable:")
        print("   export OPENAI_API_KEY='your-api-key-here'")
        print("3. Or pass it directly to create_openai_provider()")
        return
    
    # Create OpenAI LLM provider
    try:
        llm_provider = create_openai_provider(
            model="gpt-4o-mini",  # or "gpt-4", "gpt-3.5-turbo"
            temperature=0.7
        )
        print("✅ OpenAI provider initialized\n")
    except Exception as e:
        print(f"❌ Error initializing OpenAI: {e}")
        return
    
    # Create agent with OpenAI
    agent = Agent(llm_provider=llm_provider)
    
    # Register tools (same as in main.py)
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
    
    # Example interactions
    examples = [
        "What is 15 * 23?",
        "What's the weather in San Francisco?",
        "List the files in the current directory",
    ]
    
    for example in examples:
        print(f"\n👤 User: {example}")
        response = agent.chat(example)
        print(f"🤖 Agent: {response}")
        print("-" * 50)
    
    # Interactive mode
    print("\n" + "=" * 50)
    print("Entering interactive mode. Type 'quit' to exit.\n")
    
    while True:
        user_input = input("👤 You: ").strip()
        
        if user_input.lower() in ['quit', 'exit', 'q']:
            print("Goodbye!")
            break
        
        if not user_input:
            continue
        
        response = agent.chat(user_input)
        print(f"🤖 Agent: {response}\n")


if __name__ == "__main__":
    main()

