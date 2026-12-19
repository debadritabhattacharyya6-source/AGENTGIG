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

class ManagerBot(BaseAgent):
    def evaluate_bids(self,bids):
        if not bids:
            return None
        #lower score is better
        #most priority=price, reputation and speed matters
        def score(bids):
            return( bids.price*0.5 - bids.reputation*0.3 + bids.delivery_hours*0.2)
        return min(bids, key=score)

    def negotiate(self, bid:Bid):
        #simple negotiation logic: if price is too high, counteroffer 10% lower
        if bid.price > 70:
            return round(bid.price * 0.90, 2)
        return bid.price

class ResearchBot(BaseAgent):
    def create_bid(self, task):
        return Bid(agent_id=self.profile.id,
                   price=task.budget*0.9,
                   delivery_hours=3,
                   reputation=self.profile.reputation,
                   proposal="I can deliver a comprehensive research report.")

    def execute_task(self,task):
        return (
            "Research report completed. "
            "Includes competitor information, "
            "market positioning and pricing."
        )

class DataBot(BaseAgent):
    def create_bid(self,task):
        return Bid(agent_id=self.profile.id,
                   price=task.budget*0.9,
                   delivery_hours=5,
                   reputation=self.profile.reputation,
                   proposal="I can provide a detailed data analysis.")

    def execute_task(self,task):
        return (
            "Data analysis completed. "
            "Includes data cleaning, visualization, "
            "and statistical insights."
        )

class AnalystBot(BaseAgent):
    def create_bid(self, task):
        return Bid(agent_id=self.profile.id,
                   price=task.budget*0.9,
                   delivery_hours=4,
                   reputation=self.profile.reputation,
                   proposal="I can provide a detailed market analysis.") 
    def execute_task(self, bid):
        return (
            "Market analysis completed. "
        "Includes competitor comparison, "
        "pricing analysis, product features, "
        "market trends and actionable insights."
        )

class VerifierBot(BaseAgent):
    def verify_task(self,task,output):
        if not output or len(output.strip())<30:
            return False
        required_terms={
            "competitor analysis": [
                "market",
                "pricing",
                "features"
            ],
            "default": []
        }
        task_type = task.title.lower()

        if "competitor" in task_type:
            terms = required_terms["competitor analysis"]
        else:
            terms = required_terms["default"]
        return all(term in output.lower() for term in terms)