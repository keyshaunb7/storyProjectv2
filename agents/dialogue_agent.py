from llm import LLMClient


class DialogueAgent:

    def __init__(self):
        self.llm = LLMClient()

    def propose(self, story_state):
        prompt = (
            "You are a dialogue development agent. "
            "Generate a short exchange of dialogue "
            "that fits the current story and characters. "
            "Make the dialogue natural and meaningful. "
            "Use no more than three sentences. "
            "Do not explain your reasoning."
        )

        return self.llm.generate(prompt, story_state)

    def evaluate(self, proposal, story_state):
        prompt = (
            "You are a dialogue development agent. "
            "Evaluate the proposed contribution based on "
            "character interactions, dialogue and tone. "
            "Suggest how dialogue could improve the contribution. "
            "Be concise."
        )

        context = (
            f"Current story:\n{story_state}\n\n"
            f"Proposal:\n{proposal}"
        )

        return self.llm.generate(prompt, context)
