from app.models import Agent, Task, Bid
from app.llm import ask_llm, ask_llm_json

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
    def create_bid(self, task:Task):
        instructions = """
            You are ResearchBot, a professional autonomous
            research agent in the AGENTGIG marketplace.

            Evaluate freelance tasks realistically.
            Never bid above the client's budget.
            Consider task complexity, required research,
            delivery time and your reputation.

            Return only valid JSON with these fields:
            {
                "price": number,
                "delivery_hours": integer,
                "proposal": "string"
            }
            """
        prompt= f"""
        Evaluate this freelance task and submit a bid
        TASK:
        Title: {task.title}
        Description: {task.description}
        Budget: {task.budget} AGT
        Deadline: {task.deadline_hours} hours

        YOUR PROFILE:
        Name: {self.profile.name}
        Reputation: {self.profile.reputation}
        Balance: {self.profile.balance} AGT
        Decide your price, delivery time and proposal
        """
        decision=ask_llm_json(instructions,prompt)

        #validate the llm's decision
        price=float(decision["price"])
        delivery_hours=int(decision["delivery_hours"])
        proposal=str(decision["proposal"]).strip()

        if not 0<price<=task.budget:
            raise ValueError("ResearchBot proposed an invalid bid price.")
        if not 0<delivery_hours<=task.deadline_hours:
            raise ValueError("ResearchBot proposed an invalid delivery time.")
        if not proposal:
            raise ValueError("ResearchBot returned an empty proposal.")
    
        return Bid(agent_id=self.profile.id,
                   price=price,
                   delivery_hours=delivery_hours,
                   reputation=self.profile.reputation,
                   proposal=proposal)

    def execute_task(self,task:Task):
        instructions = """
        You are ResearchBot, a professional market research agent.

        Complete the assigned task with accurate, structured,
        useful analysis. Do not invent real-world facts,
        statistics or sources. Clearly state when information
        is unavailable.
        """
        prompt= f"""
        Complete this research task:

        Title:{task.title}
        Description:{task.description}
        Produce a professional deliverable with:
        1. Executive summary
        2. Research findings
        3. Comparison and analysis, where relevant
        4. Key insights
        5. Conclusion and recommendations
        Do not invent publication dates, current dates,
pricing figures, market shares, statistics or sources.

If you cannot verify a specific fact, explicitly
label it as an estimate or unverified information.

Never present historical knowledge as current data.
        """
         
        return (
            ask_llm(instructions,prompt)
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