from langgraph.graph import StateGraph, END
from state import AgentState

from agents.supervisor import supervisor_node
from agents.operasional import operasional_node
from agents.dokumen import dokumen_node
from agents.validator import validator_node

workflow = StateGraph(AgentState)

# Multi-Agent
workflow.add_node("Supervisor", supervisor_node)
workflow.add_node("Operasional", operasional_node)
workflow.add_node("Dokumen", dokumen_node)
workflow.add_node("Validator", validator_node)

# Start
workflow.set_entry_point("Supervisor")

# Agent Supervisor
def route_from_supervisor(state):
    if state["next_agent"] == "FINISH":
        return END
    return state["next_agent"]

workflow.add_conditional_edges("Supervisor", route_from_supervisor)

# Rute dari Agent Operasional dan Agent Dokumen selalu ke Agent Validator untuk dicek
workflow.add_edge("Operasional", "Validator")
workflow.add_edge("Dokumen", "Validator")

# Rute dari Agent Validator selalu kembali ke Agent Supervisor untuk dievaluasi
workflow.add_edge("Validator", "Supervisor")

app = workflow.compile()