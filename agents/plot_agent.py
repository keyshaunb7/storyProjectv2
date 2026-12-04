from llm import LLMClient

class PlotAgent :

    def __init__(self):
       self.proposal_prompt =(
       "You are a plot development agent. "
       "Propose one event for the story in no more than three sentences. "
       "Do not explain your reasoning")
       self.llm = LLMClient()

    def propose (self, story_state):
        return self.llm.generate(self.proposal_prompt, story_state)

    def evaluate(self,proposal,story_state):
        pass






    
    def initialise_plot(self):
        pass
    def summarise_plot(self):
        pass
    def get_storyState(self):
        pass



