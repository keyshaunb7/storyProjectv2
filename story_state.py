from dataclasses import dataclass, field

@dataclass
class StoryState:
    premise : str
    events : list[str] = field(default_factory=list)
    version: int = 0


