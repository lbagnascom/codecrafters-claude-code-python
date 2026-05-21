import argparse
import json
import os
import sys

from openai import OpenAI

API_KEY = os.getenv("OPENROUTER_API_KEY")
BASE_URL = os.getenv("OPENROUTER_BASE_URL", default="https://openrouter.ai/api/v1")

def main():
    p = argparse.ArgumentParser()
    p.add_argument("-p", required=True)
    args = p.parse_args()

    if not API_KEY:
        raise RuntimeError("OPENROUTER_API_KEY is not set")

    client = OpenAI(api_key=API_KEY, base_url=BASE_URL)

    chat = client.chat.completions.create(
        model="anthropic/claude-haiku-4.5",
        messages=[{"role": "user", "content": args.p}],
        tools=[{
            "type": "function",
            "function": {
              "name": "Read",
              "description": "Read and return the contents of a file",
              "parameters": {
                "type": "object",
                "properties": {
                  "file_path": {
                    "type": "string",
                    "description": "The path to the file to read"
                  }
                },
                "required": ["file_path"]
              }
            }
        }]
    )

    if not chat.choices or len(chat.choices) == 0:
        raise RuntimeError("no choices in response")

    choice_msg = chat.choices[0].message

    if not choice_msg.tool_calls or len(choice_msg.tool_calls) == 0:
        print(choice_msg.content)
        return

    tool_call = choice_msg.tool_calls[0]
    fn_name, fn_args = tool_call.function.name, json.loads(tool_call.function.arguments)

    if fn_name == "Read":
      with open(fn_args["file_path"], 'r') as f:
        print(f.read())





if __name__ == "__main__":
    main()
