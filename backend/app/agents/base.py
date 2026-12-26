from app.models import Agent, Task, Bid

class BaseAgent:
    def __init__(self, id, name, role, balance, reputation):
        self.profile = Agent(id=id, name=name, role=role, balance=balance, reputation=reputation)

    def create_bid(self, task: Task):
        raise NotImplementedError
    
    def execute_task(self, task: Task):
        raise NotImplementedError
    
    def update_reputation(self, amount):
        self.profile.reputation=max(0,min(100,self.profile.reputation+amount))