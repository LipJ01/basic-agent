"""
AI Agent with Tool Use - Example Implementation
"""
from typing import List, Dict, Any, Callable, Optional
import json
import concurrent.futures
from concurrent.futures import ThreadPoolExecutor, as_completed


class Tool:
    """Represents a tool that the agent can use."""
    
    def __init__(self, name: str, description: str, func: Callable, parameters: Dict[str, Any]):
        self.name = name
        self.description = description
        self.func = func
        self.parameters = parameters  # JSON schema for parameters
    
    def execute(self, **kwargs) -> Any:
        """Execute the tool with given arguments."""
        return self.func(**kwargs)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert tool to dictionary format for LLM."""
        return {
            "name": self.name,
            "description": self.description,
            "parameters": self.parameters
        }


class Agent:
    """AI Agent that can use tools to accomplish tasks."""
    
    def __init__(self, llm_provider: Optional[Callable] = None, debug: bool = False, parallel_tools: bool = True):
        """
        Initialize the agent.
        
        Args:
            llm_provider: Function that takes (messages, tools) and returns LLM response.
                          If None, uses a simple mock LLM for demonstration.
            debug: If True, print debug information about tool calls and execution flow.
            parallel_tools: If True, execute multiple tool calls in parallel when possible.
        """
        self.tools: Dict[str, Tool] = {}
        self.llm_provider = llm_provider or self._mock_llm
        self.conversation_history: List[Dict[str, Any]] = []
        self.debug = debug
        self.parallel_tools = parallel_tools
    
    def register_tool(self, tool: Tool):
        """Register a tool for the agent to use."""
        self.tools[tool.name] = tool
    
    def _mock_llm(self, messages: List[Dict], tools: List[Dict]) -> Dict[str, Any]:
        """
        Mock LLM for demonstration purposes.
        In production, replace with actual LLM API call.
        """
        if not messages:
            return {"content": "Hello! How can I help you?", "tool_calls": None}
        
        last_message = messages[-1]
        
        # Check if the last message is a tool result (need to generate final response)
        if last_message.get("role") == "tool":
            try:
                tool_result = json.loads(last_message.get("content", "{}"))
                
                if "result" in tool_result:
                    return {
                        "content": f"The result is {tool_result['result']}.",
                        "tool_calls": None
                    }
                elif "temp" in tool_result:
                    return {
                        "content": f"The weather in {tool_result.get('location', 'that location')} is {tool_result['temp']}°F, {tool_result.get('condition', 'unknown')}.",
                        "tool_calls": None
                    }
                elif "items" in tool_result:
                    items = tool_result.get("items", [])
                    item_list = ", ".join([item["name"] for item in items[:10]])
                    return {
                        "content": f"Found {tool_result.get('count', 0)} items: {item_list}.",
                        "tool_calls": None
                    }
                elif "content" in tool_result:
                    return {
                        "content": f"File contents:\n{tool_result['content'][:200]}",
                        "tool_calls": None
                    }
                else:
                    return {
                        "content": f"Tool executed successfully: {json.dumps(tool_result)}",
                        "tool_calls": None
                    }
            except:
                return {
                    "content": "Tool executed successfully.",
                    "tool_calls": None
                }
        
        # Extract user message content
        user_content = last_message.get("content", "").lower()
        
        # Simple pattern matching for demonstration
        if any(word in user_content for word in ["calculate", "math", "what is", "compute", "*", "+", "-", "/"]):
            # Try to extract expression from message
            import re
            # Look for patterns like "15 * 23" or "2 + 2"
            expr_match = re.search(r'(\d+\s*[\+\-\*/]\s*\d+)', last_message.get("content", ""))
            if expr_match:
                expression = expr_match.group(1)
            else:
                # Fallback: look for numbers
                numbers = re.findall(r'\d+', last_message.get("content", ""))
                if len(numbers) >= 2 and "*" in user_content:
                    expression = f"{numbers[0]} * {numbers[1]}"
                elif len(numbers) >= 2 and "+" in user_content:
                    expression = f"{numbers[0]} + {numbers[1]}"
                else:
                    expression = "2 + 2"
            
            return {
                "content": None,
                "tool_calls": [{
                    "id": "call_1",
                    "type": "function",
                    "function": {
                        "name": "calculator",
                        "arguments": json.dumps({"expression": expression})
                    }
                }]
            }
        elif "weather" in user_content or "temperature" in user_content:
            # Extract location
            import re
            # Look for location after "in", "at", "for"
            words = last_message.get("content", "").split()
            location = None
            for i, word in enumerate(words):
                if word.lower() in ["in", "at", "for"] and i + 1 < len(words):
                    # Try to get multi-word location (e.g., "San Francisco")
                    location_parts = [words[i + 1].strip(".,!?")]
                    j = i + 2
                    while j < len(words) and words[j][0].isupper():
                        location_parts.append(words[j].strip(".,!?"))
                        j += 1
                    location = " ".join(location_parts)
                    break
            # If no location found, try to find capitalized words
            if not location:
                caps_words = re.findall(r'\b[A-Z][a-z]+(?:\s+[A-Z][a-z]+)?\b', last_message.get("content", ""))
                if caps_words:
                    # Prefer multi-word locations
                    multi_word = [w for w in caps_words if " " in w]
                    location = multi_word[-1] if multi_word else caps_words[-1]
            if not location:
                location = "San Francisco"  # default
            
            return {
                "content": None,
                "tool_calls": [{
                    "id": "call_2",
                    "type": "function",
                    "function": {
                        "name": "get_weather",
                        "arguments": json.dumps({"location": location})
                    }
                }]
            }
        elif any(word in user_content for word in ["list", "files", "directory", "dir", "ls"]):
            return {
                "content": None,
                "tool_calls": [{
                    "id": "call_3",
                    "type": "function",
                    "function": {
                        "name": "list_directory",
                        "arguments": json.dumps({"directory": "."})
                    }
                }]
            }
        elif "file" in user_content or "read" in user_content:
            return {
                "content": None,
                "tool_calls": [{
                    "id": "call_4",
                    "type": "function",
                    "function": {
                        "name": "read_file",
                        "arguments": json.dumps({"filepath": "example.txt"})
                    }
                }]
            }
        else:
            return {
                "content": "I can help you with calculations, weather, and file operations. What would you like to do?",
                "tool_calls": None
            }
    
    def chat(self, user_message: str) -> str:
        """
        Process a user message and return agent response.
        
        Args:
            user_message: The user's input message
            
        Returns:
            The agent's response
        """
        # Add user message to conversation history
        self.conversation_history.append({
            "role": "user",
            "content": user_message
        })
        
        # Get available tools in LLM format
        available_tools = [tool.to_dict() for tool in self.tools.values()]
        
        if self.debug:
            print(f"\n🔍 [DEBUG] User message: {user_message}")
            print(f"🔍 [DEBUG] Available tools: {[t['name'] for t in available_tools]}")
        
        # Get LLM response
        llm_response = self.llm_provider(self.conversation_history, available_tools)
        
        if self.debug:
            if llm_response.get("tool_calls"):
                print(f"🔍 [DEBUG] LLM requested {len(llm_response['tool_calls'])} tool call(s)")
            else:
                print(f"🔍 [DEBUG] LLM response (no tools): {llm_response.get('content', 'None')[:100]}")
        
        # Handle tool calls
        if llm_response.get("tool_calls"):
            # First, add the assistant message with tool_calls to conversation history
            self.conversation_history.append({
                "role": "assistant",
                "content": llm_response.get("content"),
                "tool_calls": llm_response["tool_calls"]
            })
            
            tool_results = []
            
            # Execute tools - parallel if enabled and multiple tools
            if self.parallel_tools and len(llm_response["tool_calls"]) > 1:
                if self.debug:
                    print(f"\n⚡ Executing {len(llm_response['tool_calls'])} tools in parallel...")
                
                def execute_tool(tool_call):
                    """Execute a single tool call."""
                    function_name = tool_call["function"]["name"]
                    function_args = json.loads(tool_call["function"]["arguments"])
                    call_id = tool_call["id"]
                    
                    if self.debug:
                        print(f"\n🔧 [TOOL CALL] {function_name} (parallel)")
                        print(f"   📥 Arguments: {json.dumps(function_args, indent=2)}")
                        print(f"   🆔 Call ID: {call_id}")
                    
                    if function_name in self.tools:
                        try:
                            result = self.tools[function_name].execute(**function_args)
                            if self.debug:
                                result_preview = json.dumps(result)
                                if len(result_preview) > 200:
                                    result_preview = result_preview[:200] + "..."
                                print(f"   ✅ Result: {result_preview}")
                            
                            return {
                                "role": "tool",
                                "content": json.dumps(result),
                                "tool_call_id": call_id
                            }
                        except Exception as e:
                            if self.debug:
                                print(f"   ❌ Error: {str(e)}")
                            return {
                                "role": "tool",
                                "content": json.dumps({"error": str(e)}),
                                "tool_call_id": call_id
                            }
                    else:
                        if self.debug:
                            print(f"   ❌ Tool '{function_name}' not found")
                        return {
                            "role": "tool",
                            "content": json.dumps({"error": f"Tool '{function_name}' not found"}),
                            "tool_call_id": call_id
                        }
                
                # Execute tools in parallel
                with ThreadPoolExecutor(max_workers=len(llm_response["tool_calls"])) as executor:
                    future_to_call = {
                        executor.submit(execute_tool, tool_call): tool_call 
                        for tool_call in llm_response["tool_calls"]
                    }
                    
                    # Collect results in order
                    results_by_id = {}
                    for future in as_completed(future_to_call):
                        result = future.result()
                        results_by_id[result["tool_call_id"]] = result
                    
                    # Maintain order of tool calls
                    tool_results = [
                        results_by_id[tc["id"]] 
                        for tc in llm_response["tool_calls"]
                    ]
            else:
                # Sequential execution (original behavior)
                if self.debug and len(llm_response["tool_calls"]) > 1:
                    print(f"\n🔄 Executing {len(llm_response['tool_calls'])} tools sequentially...")
                
                for tool_call in llm_response["tool_calls"]:
                    function_name = tool_call["function"]["name"]
                    function_args = json.loads(tool_call["function"]["arguments"])
                    
                    if self.debug:
                        print(f"\n🔧 [TOOL CALL] {function_name}")
                        print(f"   📥 Arguments: {json.dumps(function_args, indent=2)}")
                        print(f"   🆔 Call ID: {tool_call['id']}")
                    
                    if function_name in self.tools:
                        try:
                            result = self.tools[function_name].execute(**function_args)
                            if self.debug:
                                result_preview = json.dumps(result)
                                if len(result_preview) > 200:
                                    result_preview = result_preview[:200] + "..."
                                print(f"   ✅ Result: {result_preview}")
                            
                            tool_results.append({
                                "role": "tool",
                                "content": json.dumps(result),
                                "tool_call_id": tool_call["id"]
                            })
                        except Exception as e:
                            if self.debug:
                                print(f"   ❌ Error: {str(e)}")
                            tool_results.append({
                                "role": "tool",
                                "content": json.dumps({"error": str(e)}),
                                "tool_call_id": tool_call["id"]
                            })
                    else:
                        if self.debug:
                            print(f"   ❌ Tool '{function_name}' not found")
                        tool_results.append({
                            "role": "tool",
                            "content": json.dumps({"error": f"Tool '{function_name}' not found"}),
                            "tool_call_id": tool_call["id"]
                        })
            
            # Add tool results to conversation (after assistant message with tool_calls)
            self.conversation_history.extend(tool_results)
            
            if self.debug:
                if len(tool_results) > 1:
                    print(f"\n✅ Completed {len(tool_results)} tool call(s)")
                print(f"🔍 [DEBUG] Getting final response from LLM with tool results...")
            
            # Get final response from LLM with tool results
            final_response = self.llm_provider(self.conversation_history, available_tools)
            agent_message = final_response.get("content", "Task completed.")
            
            if self.debug:
                print(f"🔍 [DEBUG] Final response: {agent_message[:200]}{'...' if len(agent_message) > 200 else ''}\n")
            
        else:
            agent_message = llm_response.get("content", "I'm not sure how to help with that.")
        
        # Add agent response to conversation history
        self.conversation_history.append({
            "role": "assistant",
            "content": agent_message
        })
        
        return agent_message

