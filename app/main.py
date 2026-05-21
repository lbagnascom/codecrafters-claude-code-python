import argparse
import json
import os
import subprocess
import sys

from openai import OpenAI

API_KEY = os.getenv("OPENROUTER_API_KEY")
BASE_URL = os.getenv("OPENROUTER_BASE_URL", default="https://openrouter.ai/api/v1")

ADVERTISED_TOOLS = [
  {
    "name": "Read",
    "description": "Read and return the contents of a file",
    "parameters": {
      "type": "object",
      "required": ["file_path"],
      "properties": {
        "file_path": {
          "type": "string",
          "description": "The path to the file to read"
        }
      }
    }
  },
  {
    "name": "Write",
    "description": "Write content to a file",
    "parameters": {
      "type": "object",
      "required": ["file_path", "content"],
      "properties": {
        "file_path": {
          "type": "string",
          "description": "The path of the file to write to"
        },
        "content": {
          "type": "string",
          "description": "The content to write to the file"
        }
      }
    }
  },
  {
    "name": "Bash",
    "description": "Execute a shell command",
    "parameters": {
      "type": "object",
      "required": ["command"],
      "properties": {
        "command": {
          "type": "string",
          "description": "The command to execute"
        }
      }
    }
  }
]

def get_create_chat():
  if not API_KEY:
      raise RuntimeError("OPENROUTER_API_KEY is not set")

  client = OpenAI(api_key=API_KEY, base_url=BASE_URL)

  def create_chat(messages):
    return client.chat.completions.create(
        model="anthropic/claude-haiku-4.5",
        messages=messages,
        tools=[{"type": "function", "function": tool} for tool in ADVERTISED_TOOLS]
    )
  return create_chat


def main():
    p = argparse.ArgumentParser()
    p.add_argument("-p", required=True)
    args = p.parse_args()

    create_chat = get_create_chat()
    messages = [{"role": "user", "content": args.p}]

    while True:
      chat = create_chat(messages)

      if not chat.choices or len(chat.choices) == 0:
          raise RuntimeError("no choices in response")

      choice_msg = chat.choices[0].message
      messages.append(choice_msg)

      if not choice_msg.tool_calls or len(choice_msg.tool_calls) == 0:
          print(choice_msg.content)
          break

      for tool_call in choice_msg.tool_calls:
        fn_args = json.loads(tool_call.function.arguments)

        match tool_call.function.name:
          case "Read":
            with open(fn_args["file_path"], 'r') as file:
              messages.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": file.read()
              })
          case "Write":
            content = fn_args["content"]
            with open(fn_args["file_path"], 'w') as file:
              file.write(content)
              messages.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": content
              })
          case "Bash":
            command = fn_args["command"].split()
            proc = subprocess.run(command, capture_output=True)
            binary_output = proc.stdout if proc.returncode == 0 else proc.stderr
            messages.append({
              "role": "tool",
              "tool_call_id": tool_call.id,
              "content": binary_output.decode('utf-8')
            })





if __name__ == "__main__":
    main()
