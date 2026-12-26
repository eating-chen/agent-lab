import os
from openai import OpenAI
from dotenv import load_dotenv
from typing import List, Dict
from openai.types.chat import ChatCompletionMessage


load_dotenv()

class HelloAgentsLLM:
    """
    Hello LLM
    """
    def __init__(self, model: str = None, apiKey: str = None, baseUrl: str = None, timeout: int = None):
        self.model = model or os.getenv("LLM_MODEL_ID")
        apiKey = apiKey or os.getenv("LLM_API_KEY")
        baseUrl = baseUrl or os.getenv("LLM_BASE_URL")
        timeout = timeout or int(os.getenv("LLM_TIMEOUT"))

        if not all([self.model, apiKey, baseUrl]):
            raise ValueError("Missing required environment variables.")

        self.client = OpenAI(api_key=apiKey, base_url=baseUrl, timeout=timeout)

    def think(self, messages: List[Dict[str, str]], temperature: float = 0) -> str:
        print(f"🧠 use {self.model} model...")
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=temperature,
                stream=True,
            )

            print("✅ LLM reply:")
            collected_content = []
            for chunk in response:
                if not chunk.choices:
                    continue
                content = chunk.choices[0].delta.content or ""
                print(content, end="", flush=True)
                collected_content.append(content)
            print()
            return "".join(collected_content)

        except Exception as e:
            print(f"❌ error: {e}")
            return None

    def chat(self, messages: list[dict], tools: list[dict] | None = None, temperature: float = 0) -> ChatCompletionMessage:
        """
        Chat with LLM
        """
        print(f"🧠 use {self.model} model...")
        response = self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            tools=tools,
            temperature=temperature,
            stream=False,
        )
        return response.choices[0].message


if __name__ == '__main__':
    try:
        llm_client = HelloAgentsLLM()

        example_msg = [
            {"role": "system", "content": "You are a helpful assistant that writes Python code."},
            {"role": "user", "content": "寫一個quick sort的Python程式碼，並加上註解。"},
        ]

        print("--- 使用LLM ---")
        responseText = llm_client.think(example_msg)
        if responseText:
            print(responseText)

    except ValueError as e:
        print(e)
