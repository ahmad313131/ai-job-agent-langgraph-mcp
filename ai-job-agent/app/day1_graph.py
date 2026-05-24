from typing import TypedDict
from langgraph.graph import StateGraph , START , END

class JobState(TypedDict):
    job_description: str
    job_skills: list[str]
    match_score: int 
    decision: str
    final_message: str

def analyze_job(state: JobState):
    text = state['job_description'].lower()
    skills = []
    for skill in ["python", "fastapi", "sql", "postgresql", "rag", "langgraph", "mcp", "docker"]:
        if skill in text:
            skills.append(skill)
    return {"job_skills": skills}

def match_skills(state: JobState):
    my_skills = ["python", "fastapi", "sql", "docker" , "rag" , "postgresql"]

    matched = 0
    for skill in state['job_skills']:
        if skill in my_skills:
            matched += 1
    score = int((matched / len(state['job_skills'])) * 100) if state['job_skills'] else 0
    return {"match_score": score}

def decide(state: JobState):
    score = state['match_score']
    if score >= 70:
        decision = "apply"
    elif score >= 40:
        decision = "maybe"
    else:        decision = "skip"
    return {"decision": decision}

def route_by_desicion(state: JobState):
    return state['decision']

def generate_apply_message(state: JobState):
    return {"final_message": f"I will apply to this job. My match score is {state['match_score']}%."}

def generate_learning_plan(state: JobState):
    missing_skills = []
    for skill in state['job_skills']:
        if skill not in ["python", "fastapi", "sql", "docker" , "rag" , "postgresql"]:
            missing_skills.append(skill)
    return {
        "final_message": f"Maybe apply, but improve these skills first: {missing_skills}"
    }
def generate_skip_reason(state: JobState):
    return {
        "final_message": "Low match. Better skip this job for now."
    }

graph_builder = StateGraph(JobState)
graph_builder.add_node("analyze_job", analyze_job)
graph_builder.add_node("match_skills", match_skills)
graph_builder.add_node("decide", decide)
graph_builder.add_node("generate_apply_message", generate_apply_message)
graph_builder.add_node("generate_learning_plan", generate_learning_plan)
graph_builder.add_node("generate_skip_reason", generate_skip_reason)

graph_builder.add_edge(START, "analyze_job")
graph_builder.add_edge("analyze_job", "match_skills")
graph_builder.add_edge("match_skills", "decide")

graph_builder.add_conditional_edges("decide", route_by_desicion, {
    "apply": "generate_apply_message",
    "maybe": "generate_learning_plan",
    "skip": "generate_skip_reason"
})

graph_builder.add_edge("generate_apply_message", END)
graph_builder.add_edge("generate_learning_plan", END)
graph_builder.add_edge("generate_skip_reason", END)

graph = graph_builder.compile()


result = graph.invoke({
    "job_description": "We need an AI Engineer with Python, FastAPI, RAG, Docker, LangGraph and MCP experience.",
    "job_skills": [],
    "match_score": 0,
    "decision": "",
    "final_message": ""
})
print(result)