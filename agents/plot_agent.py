from llm import LLMClient


class PlotAgent:

    def __init__(self):
        self.llm = LLMClient()

    def propose(self, story_state):
        prompt = (
            "You are a plot development agent. "
            "Propose one event that advances the existing story. "
            "Use no more than three sentences. "
            "Do not explain your reasoning."
        )

        return self.llm.generate(prompt, story_state)

    def evaluate(self, proposal, story_state):
        prompt = (
            "You are a plot development agent. "
            "Evaluate the proposed contribution based on "
            "plot consistency, pacing and progression. "
            "Identify problems and suggest improvements. "
            "Be concise."
        )

        context = (
            f"Current story:\n{story_state}\n\n"
            f"Proposal:\n{proposal}"
        )

        return self.llm.generate(prompt, context)
