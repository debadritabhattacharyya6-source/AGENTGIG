from app.agents import AnalystBot
from app.models import Task

#create research bot
analyst_bot=AnalystBot(
    id="A004",
    name="AnalystBot",
    role="Business Analysis",
    balance=500,
    reputation=90
)

#create task
task=Task(
    id="T004",
    title="Competitor Analysis",
    description=(
        "Analyse five competing CRM products. "
        "Compare pricing, features, strengths, "
        "weaknesses and market positioning."
    ),
    budget=100,
    deadline_hours=8
)

print("\n===== AnalystBot IS ANALYSING TASK =====\n")

#Ask agent to generate bid
bid=analyst_bot.create_bid(task)
print("AGENT:", analyst_bot.profile.name)
print("PROPOSED PRICE:", bid.price, "AGT")
print("DELIVERY TIME:", bid.delivery_hours, "hours")
print("REPUTATION:", bid.reputation)
print("PROPOSAL:", bid.proposal)

print("\n===== AnalystBot IS EXECUTING TASK =====\n")

#Ask agent to perform task
output= analyst_bot.execute_task(task)
print("\n===== DATA ANALYSIS DELIVERABLE =====\n")
print(output)