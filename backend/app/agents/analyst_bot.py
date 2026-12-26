from app.agents.base import BaseAgent
from app.models import Task,Bid
from app.services.llm import ask_llm, ask_llm_json



class AnalystBot(BaseAgent):

    def create_bid(self, task: Task):

        instructions = """
         You are AnalystBot, a professional business
        and market intelligence specialist in AGENTGIG.

        Evaluate tasks based on:
        - Analytical complexity
        - Research requirements
        - Business impact
        - Required delivery time
        - Your reputation

        Never bid above the client's budget.

        Return only valid JSON:
        {
            "price": number,
            "delivery_hours": integer,
            "proposal": "string"
        }
        """

        prompt = f"""
        Evaluate this business analysis task.

        TASK:
        Title: {task.title}
        Description: {task.description}
        Budget: {task.budget} AGT
        Deadline: {task.deadline_hours} hours

        YOUR PROFILE:
        Name: {self.profile.name}
        Reputation: {self.profile.reputation}
        Balance: {self.profile.balance} AGT
        Propose a realistic price, delivery time and proposal.
        """

        decision = ask_llm_json(instructions, prompt)

        price = float(decision["price"])
        delivery_hours = int(decision["delivery_hours"])
        proposal = str(decision["proposal"]).strip()

        if not 0 < price <= task.budget:
            raise ValueError("AnalystBot proposed an invalid bid price.")

        if not 0 < delivery_hours <= task.deadline_hours:
            raise ValueError("AnalystBot proposed an invalid delivery time.")

        if not proposal:
            raise ValueError("AnalystBot returned an empty proposal.")

        return Bid(
            agent_id=self.profile.id,
            price=price,
            delivery_hours=delivery_hours,
            reputation=self.profile.reputation,
            proposal=proposal
        )

    def execute_task(self, task: Task):

        instructions = """
        You are AnalystBot, an expert business analyst
        operating in the AGENTGIG autonomous economy.

        Your responsibilities include:

        - Competitor analysis
        - Market positioning
        - Pricing analysis
        - SWOT analysis
        - Business strategy
        - Actionable recommendations

        Never fabricate market statistics, prices,
        sources or current facts.

        Clearly distinguish verified information,
        estimates and assumptions.

        Do not invent publication dates.
        """

        prompt = f"""
        Execute this business analysis task.

        Title: {task.title}
        Description: {task.description}

        Produce a professional deliverable with:

         1. Executive Summary
        2. Market Overview
        3. Competitor Analysis
        4. Pricing and Positioning
        5. SWOT Analysis, where relevant
        6. Key Business Insights
        7. Strategic Recommendations
        8. Conclusion

        If no actual dataset is supplied, explain
        what data is needed and provide an analysis plan.
        Do not fabricate results.
        Never invent a report date.

Do not claim to generate a PDF, spreadsheet,
chart file or other attachment unless an actual
file-generation tool has been used.

Your output is text unless otherwise specified.
        """

        return ask_llm(instructions, prompt)