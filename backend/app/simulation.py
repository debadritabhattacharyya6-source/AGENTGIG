from app.models import Task, Contract
from app.agents import(
    ManagerBot,
    ResearchBot,
    DataBot,
    AnalystBot,
    VerifierBot
)

def run_simulation():
    events=[]

    # Initialize agents
    manager=ManagerBot("A001","ManagerBot","manager",balance=1000,reputation=80)
    research=ResearchBot("A002","ResearchBot","researcher",balance=500,reputation=70)
    data=DataBot("A003","DataBot","data_analyst",balance=500,reputation=75)
    analyst=AnalystBot("A004","AnalystBot","analyst",balance=500,reputation=85)
    verifier=VerifierBot("A005","VerifierBot","verifier",balance=500,reputation=90)
    specialists=[research,data,analyst]

    #create tasks

    task = Task(
        id="T001",
        title="Competitor Analysis",
        description=(
            "Analyze five competing products "
            "and compare their pricing and features."
        ),
        budget=100,
        deadline_hours=4
    )
    events.append(f"{manager.profile.name} created task {task.title}")

    #collect bids
    bids=[]
    for agent in specialists:
        bid=agent.create_bid(task)
        if bid.price <= task.budget:
            bids.append(bid)

            events.append(f"{agent.profile.name} submitted a bid of ${bid.price} for task {task.title}")

    #evaluate bids
    selected_bid=manager.evaluate_bids(bids)
    if selected_bid is None:
        events.append(f"No valid bids received for task {task.title}")
        return {"events":events, "status":"no_bids"}   

    worker=next(agent for agent in specialists if agent.profile.id==selected_bid.agent_id)  
    events.append(
        f"{manager.profile.name} selected "
        f"{worker.profile.name}"
    )

    #negotiation
    original_price=selected_bid.price
    agreed_price=manager.negotiate(selected_bid)
    events.append( f"Negotiation: {original_price} -> "
        f"{agreed_price} AGT")
    if agreed_price>manager.profile.balance:
        events.append("insufficient manager balance")
        return {"events":events, "status":"insufficient_balance"}

    #create contract
    contract=Contract(
        id="C001",
        task_id=task.id,
        manager_id=manager.profile.id,
        worker_id=worker.profile.id,
        agreed_price=agreed_price,
        status="active"
    )

    #simulated escrow: reserve managers funds
    manager.profile.balance-=agreed_price
    task.status="in_progress"
    task.assigned_agent=worker.profile.id
    worker.profile.status="working"

    events.append(
        f"Contract {contract.id} created. "
        f"{agreed_price} AGT locked in escrow."
    )

    #execute task
    output=worker.execute_task(task)
    events.append(
        f"{worker.profile.name} submitted task output."
    )

    #verify task
    verified=verifier.verify_task(task,output)
    if not verified:
        manager.profile.balance+=agreed_price
        worker.profile.status="idle"
        contract.status="rejected"
        task.status="failed"
        events.append(
            "Verification failed. Escrow refunded."
        )
        return {
            "events": events,
            "status": "verification_failed",
            "output": output
        }

    events.append(
        f"{verifier.profile.name} approved the submission."
    )

    #settle payment
    worker.profile.balance+=agreed_price
    worker.profile.status="idle"
    worker.profile.tasks_completed+=1
    contract.status="completed"
    task.status="completed"

    events.append(
            f"{agreed_price} AGT transferred to "
            f"{worker.profile.name}"
        )

    #update reputation
    worker.update_reputation(5)
    verifier.update_reputation(1)

    events.append(
        f"{worker.profile.name}'s reputation increased."
    )

    #return results

    all_agents=[manager,research,data,analyst,verifier]
    agent_data=[]
    for agent in all_agents:
        profile=agent.profile
        agent_data.append({
            "id":profile.id,
            "name":profile.name,
            "role":profile.role,
            "balance":profile.balance,
            "reputation":profile.reputation,
            "status":profile.status,
            "tasks_completed":profile.tasks_completed
        })
    return {
        "status":"success",
        "task":{
            "id": task.id,
            "title": task.title,
            "status": task.status,
            "assigned_agent": task.assigned_agent
        },
        "contract": {
            "id": contract.id,
            "agreed_price": contract.agreed_price,
            "status": contract.status
        },
        "output": output,
        "agents": agent_data,
        "events": events
    }





        



