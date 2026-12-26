
from app.agents import ManagerBot
from app.models import Bid, Task


manager = ManagerBot(
    id="A001",
    name="ManagerBot",
    role="Task Manager",
    balance=1000,
    reputation=95
)

task = Task(
    id="T005",
    title="Competitor Analysis",
    description=(
        "Compare five CRM products based on "
        "pricing, features and market positioning."
    ),
    budget=100,
    deadline_hours=8
)

bids = [
    Bid(
        agent_id="A002",
        price=90,
        delivery_hours=6,
        reputation=90,
        proposal="I will conduct detailed market research."
    ),
    Bid(
        agent_id="A003",
        price=75,
        delivery_hours=4,
        reputation=85,
        proposal="I will clean and analyse sales datasets."
    ),
    Bid(
        agent_id="A004",
        price=85,
        delivery_hours=5,
        reputation=90,
        proposal="I will compare competitors and analyse pricing."
    )
]

print("\n===== MANAGERBOT EVALUATING BIDS =====\n")

selected = manager.evaluate_bids(bids, task)

print("SELECTED AGENT:", selected.agent_id)
print("ORIGINAL BID:", selected.price, "AGT")

print("\n===== MANAGERBOT NEGOTIATING =====\n")

agreed_price = manager.negotiate(selected)

print("AGREED PRICE:", agreed_price, "AGT")
print("DISCOUNT:", round(selected.price - agreed_price, 2), "AGT")
