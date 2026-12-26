
from app.agents import VerifierBot
from app.models import Task

verifier = VerifierBot(
    id="A005",
    name="VerifierBot",
    role="Quality Assurance",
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

good_output = """
COMPETITOR ANALYSIS

Market Overview:
The CRM market contains several competing products.

Pricing:
Products offer different subscription tiers.

Features:
CRM platforms provide contact management,
sales tracking and reporting capabilities.

Conclusion:
The products should be compared based on
pricing, features and target customers.
"""

bad_output = "This is a very short and incomplete report."

print("\n===== TEST 1: GOOD OUTPUT =====")
print(verifier.verify_task(task, good_output))

print("\n===== TEST 2: BAD OUTPUT =====")
print(verifier.verify_task(task, bad_output))
