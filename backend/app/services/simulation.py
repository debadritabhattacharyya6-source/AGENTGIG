
import math

from app.models import Task, Contract
from app.agents import (
    ManagerBot,
    ResearchBot,
    DataBot,
    AnalystBot,
    VerifierBot,
)


def run_simulation():
    events = []
    transactions = []

    # --------------------------------------------------
    # 1. INITIALIZE AGENTS
    # --------------------------------------------------

    manager = ManagerBot(
        "A001", "ManagerBot", "manager",
        balance=1000, reputation=80
    )

    research = ResearchBot(
        "A002", "ResearchBot", "researcher",
        balance=500, reputation=70
    )

    data = DataBot(
        "A003", "DataBot", "data_analyst",
        balance=500, reputation=75
    )

    analyst = AnalystBot(
        "A004", "AnalystBot", "analyst",
        balance=500, reputation=85
    )

    verifier = VerifierBot(
        "A005", "VerifierBot", "verifier",
        balance=500, reputation=90
    )

    specialists = [research, data, analyst]
    all_agents = [manager, research, data, analyst, verifier]

    # --------------------------------------------------
    # 2. CREATE TASK
    # --------------------------------------------------

    task = Task(
        id="T001",
        title="Competitor Analysis",
        description=(
            "Analyze five competing products and compare "
            "their pricing and features."
        ),
        budget=100,
        deadline_hours=4
    )

    events.append("New task created: " + task.title)

    # --------------------------------------------------
    # HELPER FUNCTIONS
    # --------------------------------------------------

    def agent_snapshot():
        return [
            {
                "id": agent.profile.id,
                "name": agent.profile.name,
                "balance": round(agent.profile.balance, 2),
                "reputation": agent.profile.reputation,
                "status": agent.profile.status,
                "tasks_completed": agent.profile.tasks_completed
            }
            for agent in all_agents
        ]

    def task_snapshot():
        return {
            "id": task.id,
            "title": task.title,
            "description": task.description,
            "budget": task.budget,
            "deadline_hours": task.deadline_hours,
            "status": task.status,
            "assigned_agent_id": task.assigned_agent_id
        }

    def finish(status, output=None, verification=None,
               contract=None, payment_status="not_started",
               selected_agent=None, agreed_price=None):

        return {
            "status": status,
            "task": task_snapshot(),
            "bids": bid_data,
            "selected_agent": selected_agent,
            "negotiated_price": agreed_price,
            "contract": (
                {
                    "id": contract.id,
                    "task_id": contract.task_id,
                    "manager_id": contract.manager_id,
                    "worker_id": contract.worker_id,
                    "agreed_price": contract.agreed_price,
                    "status": contract.status
                }
                if contract else None
            ),
            "output": output,
            "verification": verification,
            "payment_status": payment_status,
            "transactions": transactions,
            "agents": agent_snapshot(),
            "events": events
        }

    def fallback_bid_selection(bids):
        """
        Deterministic fallback when ManagerBot's LLM
        is unavailable or returns an invalid selection.
        """

        def bid_score(bid):
            price_penalty = (bid.price / task.budget) * 20
            deadline_penalty = (
                bid.delivery_hours / task.deadline_hours
            ) * 10

            return (
                bid.reputation
                - price_penalty
                - deadline_penalty
            )

        return max(bids, key=bid_score)

    # --------------------------------------------------
    # 3. COLLECT BIDS
    # --------------------------------------------------

    bids = []
    bid_data = []

    for agent in specialists:
        try:
            bid = agent.create_bid(task)

            if (
                not math.isfinite(float(bid.price))
                or bid.price <= 0
                or bid.price > task.budget
                or bid.delivery_hours <= 0
                or bid.delivery_hours > task.deadline_hours
            ):
                events.append(
                    f"{agent.profile.name} submitted an invalid bid."
                )
                continue

            bids.append(bid)

            bid_data.append({
                "agent_id": bid.agent_id,
                "agent_name": agent.profile.name,
                "price": bid.price,
                "delivery_hours": bid.delivery_hours,
                "reputation": bid.reputation,
                "proposal": bid.proposal
            })

            events.append(
                f"{agent.profile.name} submitted a bid "
                f"of {bid.price} AGT."
            )

        except Exception as error:
            events.append(
                f"{agent.profile.name} failed to submit a bid: {error}"
            )

    if not bids:
        task.status = "failed"
        events.append("No valid bids received.")

        return finish(
            status="no_bids",
            payment_status="not_started"
        )

    # --------------------------------------------------
    # 4. MANAGER SELECTS A BID
    # --------------------------------------------------

    try:
        selected_bid = manager.evaluate_bids(bids, task)

        if selected_bid not in bids:
            raise ValueError("Manager selected an unknown bid.")

        events.append(
            f"ManagerBot selected agent {selected_bid.agent_id}."
        )

    except Exception as error:
        events.append(
            f"ManagerBot selection failed: {error}"
        )

        selected_bid = fallback_bid_selection(bids)

        events.append(
            f"Fallback selection chose agent {selected_bid.agent_id}."
        )

    worker = next(
        (
            agent for agent in specialists
            if agent.profile.id == selected_bid.agent_id
        ),
        None
    )

    if worker is None:
        task.status = "failed"
        return finish(status="selection_failed")

    # --------------------------------------------------
    # 5. NEGOTIATE PRICE
    # --------------------------------------------------

    try:
        agreed_price = float(manager.negotiate(selected_bid))

    except Exception as error:
        events.append(
            f"Negotiation failed: {error}"
        )

        agreed_price = round(selected_bid.price * 0.90, 2)

    if (
        not math.isfinite(agreed_price)
        or agreed_price <= 0
        or agreed_price > selected_bid.price
        or agreed_price > task.budget
    ):
        events.append("Negotiated price failed validation.")
        task.status = "failed"

        return finish(
            status="negotiation_failed",
            selected_agent=worker.profile.name
        )

    events.append(
        f"Negotiated price: {agreed_price} AGT."
    )

    # --------------------------------------------------
    # 6. CHECK BALANCE AND CREATE CONTRACT
    # --------------------------------------------------

    if manager.profile.balance < agreed_price:
        events.append("Manager has insufficient balance.")
        task.status = "failed"

        return finish(
            status="insufficient_balance",
            selected_agent=worker.profile.name,
            agreed_price=agreed_price
        )

    contract = Contract(
        id="C001",
        task_id=task.id,
        manager_id=manager.profile.id,
        worker_id=worker.profile.id,
        agreed_price=agreed_price,
        status="active"
    )

    # Lock funds in simulated escrow.
    manager.profile.balance -= agreed_price

    transactions.append({
        "type": "escrow_lock",
        "amount": agreed_price,
        "from": manager.profile.id,
        "to": "ESCROW",
        "contract_id": contract.id
    })

    events.append(
        f"{agreed_price} AGT locked in simulated escrow."
    )

    task.status = "in_progress"
    task.assigned_agent_id = worker.profile.id
    worker.profile.status = "working"

    # --------------------------------------------------
    # 7. EXECUTE TASK
    # --------------------------------------------------

    try:
        output = worker.execute_task(task)

        if not isinstance(output, str) or not output.strip():
            raise ValueError("Worker returned empty or invalid output.")

        events.append(
            f"{worker.profile.name} completed task execution."
        )

    except Exception as error:
        events.append(
            f"Task execution failed: {error}"
        )

        # Refund escrow.
        manager.profile.balance += agreed_price

        transactions.append({
            "type": "escrow_refund",
            "amount": agreed_price,
            "from": "ESCROW",
            "to": manager.profile.id,
            "contract_id": contract.id
        })

        worker.profile.status = "idle"
        contract.status = "failed"
        task.status = "failed"

        return finish(
            status="execution_failed",
            contract=contract,
            payment_status="refunded",
            selected_agent=worker.profile.name,
            agreed_price=agreed_price
        )

    # --------------------------------------------------
    # 8. VERIFY OUTPUT
    # --------------------------------------------------

    try:
        verification = verifier.verify_task_detailed(
            task, output
        )

        approved = verification.get("approved")
        score = verification.get("score")

        if (
            not isinstance(approved, bool)
            or isinstance(score, bool)
            or not isinstance(score, (int, float))
            or not math.isfinite(float(score))
            or not 0 <= score <= 100
        ):
            raise ValueError("Verifier returned an invalid result.")

        # Enforce the approval threshold independently.
        approved = approved and score >= 70

        verification["approved"] = approved

        events.append(
            f"VerifierBot evaluated submission: "
            f"{score}/100."
        )

    except Exception as error:
        events.append(
            f"Verification failed: {error}"
        )

        verification = {
            "approved": False,
            "score": 0,
            "reason": "Verification failed. Manual review required.",
            "issues": ["Verifier could not complete evaluation."]
        }

        approved = False

    # --------------------------------------------------
    # 9. REJECT OR RELEASE PAYMENT
    # --------------------------------------------------

    worker.profile.status = "idle"

    if not approved:
        # Failed verification: refund manager.
        manager.profile.balance += agreed_price

        transactions.append({
            "type": "escrow_refund",
            "amount": agreed_price,
            "from": "ESCROW",
            "to": manager.profile.id,
            "contract_id": contract.id
        })

        contract.status = "rejected"
        task.status = "failed"

        events.append(
            "Submission rejected. Escrow refunded to manager."
        )

        return finish(
            status="verification_failed",
            output=output,
            verification=verification,
            contract=contract,
            payment_status="refunded",
            selected_agent=worker.profile.name,
            agreed_price=agreed_price
        )

    # Successful verification: release payment.
    worker.profile.balance += agreed_price
    worker.profile.tasks_completed += 1

    worker.update_reputation(5)
    verifier.update_reputation(1)

    contract.status = "completed"
    task.status = "completed"

    transactions.append({
        "type": "payment_release",
        "amount": agreed_price,
        "from": "ESCROW",
        "to": worker.profile.id,
        "contract_id": contract.id
    })

    events.append(
        f"Verification approved. {agreed_price} AGT "
        f"released to {worker.profile.name}."
    )

    # --------------------------------------------------
    # 10. FINAL RESULT
    # --------------------------------------------------

    return finish(
        status="success",
        output=output,
        verification=verification,
        contract=contract,
        payment_status="released",
        selected_agent=worker.profile.name,
        agreed_price=agreed_price
    )
