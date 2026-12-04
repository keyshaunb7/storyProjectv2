from llm import LLMClient


class NarrativeDirector:

    def __init__(self, story_state, agents):
        self.story_state = story_state
        self.agents = agents
        self.llm = LLMClient()

    def collect_proposals(self):
        proposals = []

        for agent in self.agents:
            name = type(agent).__name__

            print(f"{name} generating proposal", flush=True)

            proposal = agent.propose(str(self.story_state))

            if proposal and proposal.strip():
                proposals.append((agent, proposal))

                print(f"{name} proposal: {proposal}", flush=True)

        return proposals

    def evaluate_proposals(self, proposals):
        evaluations = []

        for proposer, proposal in proposals:
            for agent in self.agents:

                if agent is not proposer:

                    evaluator = type(agent).__name__
                    author = type(proposer).__name__

                    print(
                        f"{evaluator} evaluating {author}",
                        flush=True
                    )

                    evaluation = agent.evaluate(
                        proposal,
                        str(self.story_state)
                    )

                    if evaluation and evaluation.strip():
                        evaluations.append(
                            f"{evaluator} evaluating {author}: "
                            f"{evaluation}"
                        )

                        print(
                            f"{evaluator} feedback: {evaluation}",
                            flush=True
                        )

        return evaluations

    def refine_plot(self, proposals, evaluations):
        prompt = (
            "You are a narrative director. "
            "Combine the proposed contributions into one "
            "coherent continuation of the existing story. "
            "Consider the evaluations and resolve inconsistencies. "
            "Return only the story continuation."
        )

        context = f"Current story:\n{self.story_state}\n\n"

        for agent, proposal in proposals:
            context += (
                f"{type(agent).__name__} proposal:\n"
                f"{proposal}\n\n"
            )

        context += "Evaluations:\n"

        for evaluation in evaluations:
            context += f"{evaluation}\n"

        print("NarrativeDirector refining story", flush=True)

        return self.llm.generate(prompt, context)

    def progress_story(self):
        proposals = self.collect_proposals()

        if not proposals:
            return

        evaluations = self.evaluate_proposals(proposals)

        event = self.refine_plot(proposals, evaluations)

        if event and event.strip():
            self.story_state.events.append(event)

            print(f"Final contribution: {event}", flush=True)
