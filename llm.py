import os
from ollama import Client

class LLMClient:
    def __init__(self):
        self.model = os.getenv("LLM_MODEL", "qwen3:1.7b")

        self.client = Client(
            host=os.getenv(
                "OLLAMA_HOST",
                "http://localhost:11434"
            )
        )

    def generate(self, system_prompt, user_prompt):
        response = self.client.chat(
            model=self.model,
            think=False,
            options={
                "num_predict": 150
            },
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ]
        )

        return response.message.content
