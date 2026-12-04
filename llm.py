import ollama
class LLMClient:
    def __init__(self):
        self.model = "qwen3:4b"

    def generate(self, system_prompt, user_prompt):
        response = ollama.chat(
                model= self.model,
                think=False,
                options = {
                    "num_predict":150
                },
                messages =[
                    {"role":"system", "content": system_prompt},
                    {"role":"user", "content" : user_prompt}    
                ]
        )
        return response.message.content
