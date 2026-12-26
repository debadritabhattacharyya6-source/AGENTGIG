from app.agents.base import BaseAgent
from app.models import Task,Bid
from app.services.llm import ask_llm, ask_llm_json



class DataBot(BaseAgent):

    def create_bid(self, task: Task):

        instructions = """
        You are DataBot, an autonomous data analysis
        specialist in the AGENTGIG marketplace.

        Evaluate tasks based on:
        - Data complexity
        - Cleaning requirements
        - Statistical analysis
        - Visualization requirements
        - Delivery deadline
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
        Evaluate this data-related freelance task and submit a bid.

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
            raise ValueError("DataBot proposed an invalid bid price.")

        if not 0 < delivery_hours <= task.deadline_hours:
            raise ValueError("DataBot proposed an invalid delivery time.")

        if not proposal:
            raise ValueError("DataBot returned an empty proposal.")

        return Bid(
            agent_id=self.profile.id,
            price=price,
            delivery_hours=delivery_hours,
            reputation=self.profile.reputation,
            proposal=proposal
        )

    def execute_task(self, task: Task):

        instructions = """
         You are DataBot, a professional autonomous
        data analyst working in AGENTGIG.

        Your responsibilities include:
        - Data cleaning
        - Exploratory data analysis
        - Statistical analysis
        - Identifying trends and patterns
        - Explaining findings
        - Recommending useful visualizations

        Important rules:

        Never claim to have processed a dataset
        unless the dataset has actually been supplied.

        Never invent numerical results, statistics
        or observations.

        Clearly distinguish actual findings from
        proposed analysis methods.
        Never generate a publication date or claim
that a report was prepared on a particular date.

Only include a date if it is explicitly
provided in the task.
        """

        prompt = f"""
        Execute this data analysis task.

        Title: {task.title}
        Description: {task.description}

        Produce a professional deliverable with:

         1. Objective
        2. Data requirements
        3. Data cleaning approach
        4. Exploratory analysis
        5. Statistical methods
        6. Expected visualizations
        7. Insights and recommendations

        If no actual dataset is supplied, explain
        what data is needed and provide an analysis plan.
        Do not fabricate results.
        """

        return ask_llm(instructions, prompt)