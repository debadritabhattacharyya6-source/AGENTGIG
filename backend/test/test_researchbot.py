from app.agents import ResearchBot
from app.models import Task

#create research bot
research_bot=ResearchBot(
    id="A002",
    name="ResearchBot",
    role="Research",
    balance=200,
    reputation=90
)

#create task
task=Task(
    id="T002",
    title="Competitor Analysis",
    description=(
        "Research five competing products. "
        "Compare their pricing, features, strengths, "
        "weaknesses and market positioning."
    ),
    budget=100,
    deadline_hours=8
)

print("\n===== RESEARCHBOT IS ANALYSING TASK =====\n")

#Ask agent to generate bid
bid=research_bot.create_bid(task)
print("AGENT:", research_bot.profile.name)
print("PROPOSED PRICE:", bid.price, "AGT")
print("DELIVERY TIME:", bid.delivery_hours, "hours")
print("REPUTATION:", bid.reputation)
print("PROPOSAL:", bid.proposal)

print("\n===== RESEARCHBOT IS EXECUTING TASK =====\n")

#Ask agent to perform task
output= research_bot.execute_task(task)
print("\n===== RESEARCH DELIVERABLE =====\n")
print(output)