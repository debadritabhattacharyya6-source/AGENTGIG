from app.agents.base import BaseAgent
from app.models import Task,Bid
from app.services.llm import ask_llm_json

class ManagerBot(BaseAgent):
    def evaluate_bids(self,bids, task=None):
        if not bids:
            return None

        bid_details=[]
        for bid in bids:
            bid_details.append({
                "agent_id":bid.agent_id,
                "price":bid.price,
                "delivery_hours":bid.delivery_hours,
                "reputation":bid.reputation,
                "proposal":bid.proposal
            })

        instructions="""
        You are ManagerBot, the autonomous task
        manager of the AGENTGIG marketplace.

        Your responsibility is to select the best
        freelancer for each task.

        Evaluate:
        1. Suitability of the proposal
        2. Price and budget efficiency
        3. Reputation
        4. Delivery speed

        Do not automatically select the cheapest bid.
        Select the bid offering the best overall value.

        You may only select an agent_id present
        in the submitted bids.

        Return valid JSON:
        {
            "selected_agent_id": "string",
            "reason": "string"
        }
        """
        prompt=f"""
        TASK:
        {task.title if task else "Not specified"}

        DESCRIPTION:
        {task.description if task else "Not specified"}

        BUDGET:
        {task.budget if task else "Not specified"} AGT

        AVAILABLE BIDS:
        {bid_details}

        Select the best bid.
        """

        decision= ask_llm_json(instructions,prompt)
        selected_id=str(
            decision["selected_agent_id"]
        )
        selected_bid=next(
            (
                bid for bid in bids
                if bid.agent_id== selected_id
            ),
            None
        )
        if selected_bid is None:
            raise ValueError(
                "ManagerBot selected an invalid agent."
            )
        return selected_bid

    def negotiate(self, bid:Bid):
        instructions = """
        You are ManagerBot negotiating contracts
        in the AGENTGIG marketplace.

        Negotiate a fair price with the selected agent.

        You may offer a discount between 0% and 10%.

        Never increase the original bid price.

        Return valid JSON:
        {
            "agreed_price": number,
            "reason": "string"
        }
        """

        prompt = f"""
        ORIGINAL BID:
        {bid.price} AGT

        AGENT REPUTATION:
        {bid.reputation}/100

        DELIVERY TIME:
        {bid.delivery_hours} hours

        PROPOSAL:
        {bid.proposal}

        Decide on a fair counteroffer.
        """
        try:
            decision= ask_llm_json(instructions,prompt)
            agreed_price= float(decision["agreed_price"])
            minimum_price = bid.price * 0.90
            if not minimum_price <= agreed_price <= bid.price:
                raise ValueError(
                    "ManagerBot proposed an invalid negotiated price."
                )
            return round(agreed_price,2)
        except(RuntimeError, ValueError, KeyError, TypeError) as error:
            print(f"[ManagerBot] LLM negotiation failed: {error}")
            print("[ManagerBot] Using deterministic fallback.")
            return round(bid.price * 0.90, 2)
