# AI Agent with Tool Use - Python Example

A simple, educational example of an AI agent that can use tools to accomplish tasks.

## Overview

This project demonstrates how to build an AI agent that:
- Accepts natural language input
- Decides which tools to use
- Executes tools with appropriate parameters
- Returns results to the user

## Architecture

- **`agent.py`**: Core agent implementation with tool registration and execution
- **`tools.py`**: Example tools (calculator, weather, file operations)
- **`main.py`**: Demonstration script and interactive mode
- **`openai_provider.py`**: OpenAI LLM provider implementation
- **`example_openai.py`**: Example script using OpenAI as LLM provider

## Features

The agent comes with several example tools:

1. **Calculator**: Evaluate mathematical expressions
2. **Weather**: Get weather information (mock implementation)
3. **File Operations**: Read and write files
4. **Directory Listing**: List files and directories

## Usage

### Basic Example

```python
from agent import Agent, Tool
from tools import calculator

# Create agent
agent = Agent()

# Register a tool
agent.register_tool(Tool(
    name="calculator",
    description="Evaluate mathematical expressions",
    func=calculator,
    parameters={
        "type": "object",
        "properties": {
            "expression": {"type": "string"}
        },
        "required": ["expression"]
    }
))

# Use the agent
response = agent.chat("What is 2 + 2?")
print(response)
```

### Run the Demo

**With Mock LLM (default):**
```bash
python main.py
```

**With OpenAI (requires API key):**
```bash
export OPENAI_API_KEY='your-api-key-here'
python main.py --openai
# or
python example_openai.py
```

This will run through example interactions and then enter interactive mode.

## Extending the Agent

### Adding a New Tool

1. Create a function in `tools.py`:

```python
def my_tool(param1: str, param2: int) -> Dict[str, Any]:
    # Your tool logic here
    return {"result": "success"}
```

2. Register it in `main.py`:

```python
agent.register_tool(Tool(
    name="my_tool",
    description="What your tool does",
    func=my_tool,
    parameters={
        "type": "object",
        "properties": {
            "param1": {"type": "string"},
            "param2": {"type": "integer"}
        },
        "required": ["param1", "param2"]
    }
))
```

### Using OpenAI as LLM Provider

The project includes a ready-to-use OpenAI provider. First, install dependencies:

```bash
pip install openai
```

Set your API key:
```bash
export OPENAI_API_KEY='your-api-key-here'
```

Then use it in your code:

```python
from agent import Agent
from openai_provider import create_openai_provider

# Create OpenAI provider
llm_provider = create_openai_provider(
    model="gpt-4o-mini",  # or "gpt-4", "gpt-3.5-turbo"
    temperature=0.7
)

# Create agent with OpenAI
agent = Agent(llm_provider=llm_provider)

# Register tools and use as normal
# ...
```

Or use the example script:
```bash
python example_openai.py
```

**Available Models:**
- `gpt-4o-mini` (recommended, cost-effective)
- `gpt-4o`
- `gpt-4`
- `gpt-3.5-turbo`

**Custom LLM Providers:**

You can also create your own LLM provider function. It should:
- Accept `(messages: List[Dict], tools: List[Dict])` as parameters
- Return a dict with `{"content": str | None, "tool_calls": List[Dict] | None}`

Example:
```python
def my_llm_provider(messages, tools):
    # Your LLM API call here
    return {
        "content": "Response text",
        "tool_calls": None  # or list of tool call dicts
    }

agent = Agent(llm_provider=my_llm_provider)
```

## How It Works

1. **User Input**: User sends a natural language message
2. **LLM Processing**: The LLM analyzes the message and available tools
3. **Tool Selection**: LLM decides which tool(s) to use and with what parameters
4. **Tool Execution**: Agent executes the selected tools (in parallel when multiple tools are called)
5. **Result Processing**: Tool results are fed back to the LLM
6. **Response Generation**: LLM generates a final response for the user

## Multiple Tool Use

The agent supports calling multiple tools simultaneously:

- **Parallel Execution**: When multiple tools are called, they execute in parallel by default for better performance
- **Sequential Execution**: Can be disabled by setting `parallel_tools=False` when creating the agent
- **Order Preservation**: Tool results are returned in the same order as requested, even when executed in parallel
- **Debug Output**: Shows clear indication when tools are executed in parallel vs sequentially

Example:
```python
agent = Agent(llm_provider=llm_provider, parallel_tools=True)
# Ask something that requires multiple tools:
# "What's the weather in San Francisco and calculate 15 * 23?"
# Both tools will execute in parallel!
```

## Installation

```bash
# Install dependencies
pip install -r requirements.txt
```

## Notes

- By default, the agent uses a simple mock LLM for demonstration
- For production use, use the OpenAI provider or create your own LLM provider
- Tools should return JSON-serializable results
- Error handling is included for tool execution failures
- OpenAI API usage will incur costs based on your usage

## License

This is an example project for educational purposes.

