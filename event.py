from dataclasses import dataclass

@dataclass
class Event:
    description :str
    characters : list[str]
    location:str
