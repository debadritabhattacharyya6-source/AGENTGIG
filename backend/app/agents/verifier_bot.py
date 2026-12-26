
from app.agents.base import BaseAgent
from app.models import Task
from app.services.llm import ask_llm_json

class VerifierBot(BaseAgent):
    def verify_task_detailed(self,task,output):
        # STEP 1: Basic Python validation
        if not output or len(output.strip())<30:
            return {
                "approved":False,
                "score":0,
                "reason":"output is empty or too short",
                "issues":["insufficient output"]
            }
        # STEP 2: Task-specific mandatory checks
        task_type=task.title.lower()
        required_terms=[]

        if "competitor" in task_type:
            required_terms=[
                "market",
                "pricing",
                "features"
                ]
        missing_terms=[
            term for term in required_terms
            if term not in output.lower()
        ]
        if missing_terms:
            return{
                "approved":False,
                "score":0,
                "reason":"Mandatory task requirements are missing",
                "issues":[
                    f"Missing required term: {term}"
                    for term in missing_terms
                ]
            }

        # STEP 3: AI-powered quality evaluation
        instructions = """
        You are VerifierBot, the quality assurance agent
        of the AGENTGIG autonomous marketplace.

        Evaluate whether the submitted work fulfills the task.

        Consider:
        1. Relevance to the task
        2. Completeness
        3. Accuracy and logical consistency
        4. Depth of analysis
        5. Unsupported claims or fabricated information

        Do not assume that claims are true merely because
        they appear in the output.

        If information cannot be verified from the provided
        material, identify it as potentially unsupported.

        Return ONLY valid JSON in this format:

        {
            "approved": true,
            "score": 85,
            "reason": "Explanation of your decision",
            "issues": []
        }

        Score the work from 0 to 100.

        Approve only if the work is sufficiently relevant,
        complete and coherent.

        Reject clearly incomplete, irrelevant or misleading work.
        """
        prompt = f"""
        TASK TITLE:
        {task.title}

        TASK DESCRIPTION:
        {task.description}

        SUBMITTED OUTPUT:
        {output}

        Evaluate this submission.
        """
        try:
            result=ask_llm_json(instructions,prompt)
            approved=result["approved"]
            score=float(result["score"])
            reason=str(result["reason"])
            issues=result.get("issues",[])

            # STEP 4: Python-enforced validation
            if not isinstance(approved,bool):
                raise ValueError("Invalid approval value.")
            if not 0<=score<=100:
                raise ValueError("Invalid verification score.")
            if not isinstance(issues, list):
                raise ValueError("Invalid issues format.")
            # Minimum approval threshold
            approved=approved and score>=70
            return {
                "approved":approved,
                "score": score,
                "reason": reason,
                "issues":issues
            }
        except(RuntimeError, ValueError,KeyError,TypeError) as error:
            print(f"[VerifierBot] Verification failed: {error}")
            # Fail closed: never approve automatically
            # when AI verification fails.
            return {
                "approved": False,
                "score": 0,
                "reason": "AI verification failed. Manual review required.",
                "issues": ["VerifierBot could not complete evaluation."]
            }

    # Backward-compatible method for existing simulation
    def verify_task(self, task: Task, output: str) -> bool:
        result= self.verify_task_detailed(task,output)
        print("\n===== VERIFICATION REPORT =====")
        print("APPROVED:", result["approved"])
        print("SCORE:", result["score"])
        print("REASON:", result["reason"])
        print("ISSUES:", result["issues"])
        return result["approved"]

      