
from app.agents.base import BaseAgent
from app.models import Task, Bid
from app.services.llm import ask_llm, ask_llm_json


class ResearchBot(BaseAgent):

    def create_bid(self, task: Task):

        instructions = """
        You are ResearchBot, a professional autonomous
        research agent in the AGENTGIG marketplace.

        Evaluate freelance tasks realistically.
        Never bid above the client's budget.
        Consider task complexity, research requirements,
        delivery time and your reputation.

        Return only valid JSON:
        {
            "price": number,
            "delivery_hours": integer,
            "proposal": "string"
        }
        """

        prompt = f"""
        Evaluate this freelance task and submit a bid.

        TASK:
        Title: {task.title}
        Description: {task.description}
        Budget: {task.budget} AGT
        Deadline: {task.deadline_hours} hours

        YOUR PROFILE:
        Name: {self.profile.name}
        Reputation: {self.profile.reputation}
        Balance: {self.profile.balance} AGT
        """

        decision = ask_llm_json(instructions, prompt)

        price = float(decision["price"])
        delivery_hours = int(decision["delivery_hours"])
        proposal = str(decision["proposal"]).strip()

        if not 0 < price <= task.budget:
            raise ValueError("ResearchBot proposed an invalid bid price.")

        if not 0 < delivery_hours <= task.deadline_hours:
            raise ValueError("ResearchBot proposed an invalid delivery time.")

        if not proposal:
            raise ValueError("ResearchBot returned an empty proposal.")

        return Bid(
            agent_id=self.profile.id,
            price=price,
            delivery_hours=delivery_hours,
            reputation=self.profile.reputation,
            proposal=proposal
        )

    def execute_task(self, task: Task):

        instructions = """
        You are ResearchBot, a professional market research agent.

        Complete the assigned task with accurate, structured,
        useful analysis.

        Do not invent real-world facts, statistics or sources.
        Do not invent publication dates or current pricing.

        Clearly identify information that is estimated,
        unverified or unavailable.
        Never present historical knowledge as current data.
        """

        prompt = f"""
        Complete this research task.

        Title: {task.title}
        Description: {task.description}

        Produce a professional deliverable with:

        1. Executive summary
        2. Research findings
        3. Comparison and analysis
        4. Key insights
        5. Conclusion and recommendations
        """

        return ask_llm(instructions, prompt)
