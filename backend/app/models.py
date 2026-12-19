from dataclasses import dataclass,field
from typing import Optional

@dataclass
class Agent:
    id:str
    name: str
    role: str
    balance: float
    reputation: float
    status: str ="idle"
    tasks_completed: int = 0
    history: list =field(default_factory=list)

@dataclass
class Task:
    id: str
    title: str
    description: str
    budget: float
    deadline_hours:str
    status: str = "open"
    assigned_agent_id: Optional[str] = None

@dataclass
class Bid:
    agent_id:str
    price: float
    delivery_hours: int
    reputation: float
    proposal: str

@dataclass
class Contract:
    id: str
    task_id: str
    manager_id: str
    worker_id: str
    agreed_price: float
    status: str = "pending"