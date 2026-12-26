from app.agents import DataBot
from app.models import Task

#create research bot
data_bot=DataBot(
    id="A003",
    name="DataBot",
    role="Data Analysis",
    balance=500,
    reputation=85
)

#create task
task=Task(
    id="T003",
    title="Sales Data Analysis",
    description=(
        "Analyse a company's sales dataset. "
        "Identify trends, calculate important "
        "statistics and suggest useful visualizations."
    ),
    budget=100,
    deadline_hours=8
)

print("\n===== DataBot IS ANALYSING TASK =====\n")

#Ask agent to generate bid
bid=data_bot.create_bid(task)
print("AGENT:", data_bot.profile.name)
print("PROPOSED PRICE:", bid.price, "AGT")
print("DELIVERY TIME:", bid.delivery_hours, "hours")
print("REPUTATION:", bid.reputation)
print("PROPOSAL:", bid.proposal)

print("\n===== DataBot IS EXECUTING TASK =====\n")

#Ask agent to perform task
output= data_bot.execute_task(task)
print("\n===== DATA ANALYSIS DELIVERABLE =====\n")
print(output)