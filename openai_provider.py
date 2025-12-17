"""
OpenAI LLM provider for the AI agent.
"""
from typing import List, Dict, Any, Optional
import os
import json


def create_openai_provider(
    model: str = "gpt-4o-mini",
    api_key: Optional[str] = None,
    temperature: float = 0.7,
    debug: bool = False
) -> callable:
    """
    Create an OpenAI LLM provider function.
    
    Args:
        model: OpenAI model to use (e.g., "gpt-4o-mini", "gpt-4", "gpt-3.5-turbo")
        api_key: OpenAI API key. If None, uses OPENAI_API_KEY environment variable.
        temperature: Sampling temperature (0.0 to 2.0)
    
    Returns:
        LLM provider function compatible with Agent interface
    
    Example:
        from agent import Agent
        from openai_provider import create_openai_provider
        
        llm_provider = create_openai_provider(model="gpt-4o-mini")
        agent = Agent(llm_provider=llm_provider)
    """
    try:
        from openai import OpenAI
    except ImportError:
        raise ImportError(
            "OpenAI package not installed. Install it with: pip install openai"
        )
    
    # Get API key
    api_key = api_key or os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise ValueError(
            "OpenAI API key not provided. Set OPENAI_API_KEY environment variable "
            "or pass api_key parameter."
        )
    
    client = OpenAI(api_key=api_key)
    
    def openai_llm(messages: List[Dict], tools: List[Dict]) -> Dict[str, Any]:
        # Capture debug flag from closure
        _debug = debug
        """
        OpenAI LLM provider function.
        
        Args:
            messages: List of message dicts with 'role' and 'content'
            tools: List of tool definitions in OpenAI function calling format
        
        Returns:
            Dict with 'content' and 'tool_calls' keys
        """
        # Convert tools to OpenAI format
        functions = []
        for tool in tools:
            functions.append({
                "type": "function",
                "function": {
                    "name": tool["name"],
                    "description": tool["description"],
                    "parameters": tool["parameters"]
                }
            })
        
        # Prepare messages for OpenAI (ensure proper format)
        openai_messages = []
        for msg in messages:
            openai_msg = {"role": msg["role"], "content": msg["content"]}
            
            # Handle tool calls in assistant messages
            if msg.get("tool_calls"):
                openai_msg["tool_calls"] = [
                    {
                        "id": tc["id"],
                        "type": "function",
                        "function": {
                            "name": tc["function"]["name"],
                            "arguments": tc["function"]["arguments"]
                        }
                    }
                    for tc in msg["tool_calls"]
                ]
            
            # Handle tool call IDs in tool messages
            if msg.get("tool_call_id"):
                openai_msg["tool_call_id"] = msg["tool_call_id"]
            
            openai_messages.append(openai_msg)
        
        # Make API call
        try:
            if _debug:
                print(f"🔍 [DEBUG] Calling OpenAI API (model: {model})")
                print(f"   📨 Messages: {len(openai_messages)} message(s)")
                print(f"   🔧 Tools: {len(functions)} tool(s) available")
            
            response = client.chat.completions.create(
                model=model,
                messages=openai_messages,
                tools=functions if functions else None,
                tool_choice="auto",
                temperature=temperature
            )
            
            message = response.choices[0].message
            
            if _debug:
                usage = response.usage
                if usage:
                    print(f"   📊 Tokens: {usage.prompt_tokens} prompt + {usage.completion_tokens} completion = {usage.total_tokens} total")
            
            # Convert OpenAI response to agent format
            result = {
                "content": message.content,
                "tool_calls": None
            }
            
            # Handle tool calls
            if message.tool_calls:
                result["tool_calls"] = [
                    {
                        "id": tc.id,
                        "type": "function",
                        "function": {
                            "name": tc.function.name,
                            "arguments": tc.function.arguments
                        }
                    }
                    for tc in message.tool_calls
                ]
            
            return result
            
        except Exception as e:
            return {
                "content": f"Error calling OpenAI API: {str(e)}",
                "tool_calls": None
            }
    
    return openai_llm

