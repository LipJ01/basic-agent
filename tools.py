"""
Example tools for the AI agent.
"""
from typing import Dict, Any
import os
import json
from datetime import datetime


def calculator(expression: str) -> Dict[str, Any]:
    """
    Evaluate a mathematical expression.
    
    Args:
        expression: Mathematical expression as string (e.g., "2 + 2", "10 * 5")
    
    Returns:
        Dictionary with result
    """
    try:
        # Safe evaluation - only allow basic math operations
        allowed_chars = set("0123456789+-*/.() ")
        if not all(c in allowed_chars for c in expression):
            raise ValueError("Expression contains invalid characters")
        
        result = eval(expression)
        return {
            "expression": expression,
            "result": result,
            "success": True
        }
    except Exception as e:
        return {
            "expression": expression,
            "error": str(e),
            "success": False
        }


def get_weather(location: str) -> Dict[str, Any]:
    """
    Get weather information for a location (mock implementation).
    
    Args:
        location: City name or location
    
    Returns:
        Dictionary with weather information
    """
    # Mock weather data - in production, call actual weather API
    mock_weather = {
        "San Francisco": {"temp": 65, "condition": "Sunny", "humidity": 60},
        "New York": {"temp": 72, "condition": "Cloudy", "humidity": 55},
        "London": {"temp": 50, "condition": "Rainy", "humidity": 80},
    }
    
    location_key = location.title()
    if location_key in mock_weather:
        return {
            "location": location,
            **mock_weather[location_key],
            "timestamp": datetime.now().isoformat()
        }
    else:
        return {
            "location": location,
            "temp": 70,
            "condition": "Unknown",
            "humidity": 50,
            "note": "Mock data - location not in database"
        }


def read_file(filepath: str) -> Dict[str, Any]:
    """
    Read contents of a file.
    
    Args:
        filepath: Path to the file to read
    
    Returns:
        Dictionary with file contents
    """
    try:
        if not os.path.exists(filepath):
            return {
                "filepath": filepath,
                "error": "File not found",
                "success": False
            }
        
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
        
        return {
            "filepath": filepath,
            "content": content,
            "success": True,
            "size": len(content)
        }
    except Exception as e:
        return {
            "filepath": filepath,
            "error": str(e),
            "success": False
        }


def write_file(filepath: str, content: str) -> Dict[str, Any]:
    """
    Write content to a file.
    
    Args:
        filepath: Path to the file to write
        content: Content to write to the file
    
    Returns:
        Dictionary with operation result
    """
    try:
        os.makedirs(os.path.dirname(filepath) if os.path.dirname(filepath) else '.', exist_ok=True)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(content)
        
        return {
            "filepath": filepath,
            "success": True,
            "bytes_written": len(content.encode('utf-8'))
        }
    except Exception as e:
        return {
            "filepath": filepath,
            "error": str(e),
            "success": False
        }


def list_directory(directory: str = ".") -> Dict[str, Any]:
    """
    List files and directories in a given path.
    
    Args:
        directory: Path to directory (default: current directory)
    
    Returns:
        Dictionary with directory listing
    """
    try:
        if not os.path.exists(directory):
            return {
                "directory": directory,
                "error": "Directory not found",
                "success": False
            }
        
        if not os.path.isdir(directory):
            return {
                "directory": directory,
                "error": "Path is not a directory",
                "success": False
            }
        
        items = []
        for item in os.listdir(directory):
            item_path = os.path.join(directory, item)
            items.append({
                "name": item,
                "type": "directory" if os.path.isdir(item_path) else "file",
                "size": os.path.getsize(item_path) if os.path.isfile(item_path) else None
            })
        
        return {
            "directory": directory,
            "items": items,
            "count": len(items),
            "success": True
        }
    except Exception as e:
        return {
            "directory": directory,
            "error": str(e),
            "success": False
        }

