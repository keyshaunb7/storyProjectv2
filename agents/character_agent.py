from llm import LLMClient


class CharacterAgent:

    def __init__(self):
        self.llm = LLMClient()

    def propose(self, story_state):
        prompt = (
            "You are a character development agent. "
            "Propose a character action or development "
            "that fits the existing story. "
            "Consider motivations, personality and relationships. "
            "Use no more than three sentences. "
            "Do not explain your reasoning."
        )

        return self.llm.generate(prompt, story_state)

    def evaluate(self, proposal, story_state):
        prompt = (
            "You are a character development agent. "
            "Evaluate whether the proposed contribution "
            "is consistent with the characters, their "
            "personalities and motivations. "
            "Identify problems and suggest improvements. "
            "Be concise."
        )

        context = (
            f"Current story:\n{story_state}\n\n"
            f"Proposal:\n{proposal}"
        )

        return self.llm.generate(prompt, context)
