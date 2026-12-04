class NarrativeDirector:
    def __init__(self,story_state, agents):
        self.story_state = story_state
        self.agents = agents

    def collect_proposals(self):
        proposals = []

        for agent in self.agents:
            proposals.append(agent.propose(self.story_state))
        return proposals


    def check_coherency(self, proposal):
        pass
    def refine_plot():
        pass
    def validate_event(self):
        pass
    def progress_story(self):
        for agent in self.agents:
            proposal = agent.propose(str(self.story_state))
            self.story_state.events.append(proposal)
            self.story_state.version += 1
        


