# main.py
from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import InMemorySaver
from typing import TypedDict, Annotated
from operator import add


# ----- STATE -----
class State(TypedDict):
    tasks: Annotated[list[dict], add]
    action: str
    input: str
    output: str


# ----- NODES -----
def parse_input(state: State):
    user_input = state["input"].lower()
    if "add" in user_input:
        action = "add"
    elif "complete" in user_input or "done" in user_input:
        action = "complete"
    elif "view" in user_input or "show" in user_input:
        action = "view"
    else:
        action = "unknown"
    return {"action": action}


def update_tasks(state: State):
    tasks = state.get("tasks", [])
    action = state["action"]
    user_input = state["input"].lower()

    if action == "add":
        task_text = user_input.replace("add", "").strip()
        if task_text:
            tasks.append({"task": task_text, "done": False})
    elif action == "complete":
        task_text = user_input.replace("complete", "").strip()
        for t in tasks:
            if task_text in t["task"].lower():
                t["done"] = True
    return {"tasks": tasks}


def summarize_tasks(state: State):
    tasks = state.get("tasks", [])
    action = state.get("action", "")
    summary = ""

    if action == "add":
        summary += "✅ Task added!\n\n"
    elif action == "complete":
        summary += "🎉 Task marked as complete!\n\n"

    if not tasks:
        summary += "You have no tasks yet."
    else:
        summary += "### ✅ Your Current Tasks\n\n"
        for i, t in enumerate(tasks, 1):
            status = "🟢 Done" if t["done"] else "🔴 Pending"
            summary += f"{i}. **{t['task']}** - {status}\n"

    return {"output": summary}


# ----- GRAPH -----
workflow = StateGraph(State)
workflow.add_node(parse_input)
workflow.add_node(update_tasks)
workflow.add_node(summarize_tasks)

workflow.add_edge(START, "parse_input")
workflow.add_edge("parse_input", "update_tasks")
workflow.add_edge("update_tasks", "summarize_tasks")
workflow.add_edge("summarize_tasks", END)

checkpointer = InMemorySaver()
graph = workflow.compile(checkpointer=checkpointer)
