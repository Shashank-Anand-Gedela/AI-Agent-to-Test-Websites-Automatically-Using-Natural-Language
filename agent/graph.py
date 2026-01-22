from langgraph.graph import StateGraph
from agent.state import AgentState
from agent.parser import parse_instruction
from agent.code_generator import generate_playwright_code

def input_node(state: AgentState):
    return state

def parser_node(state: AgentState):
    state["actions"] = parse_instruction(state["instruction"])
    return state

def codegen_node(state: AgentState):
    state["code"] = generate_playwright_code(state["actions"])
    return state

from agent.reporter import TestReporter

def execute_node(state):
    try:
        local_env = {}
        exec(state["code"], local_env)
        
        execution_result = local_env["run_test"]()
        
        state["result"] = execution_result["status"]
        # New robust fields
        state["steps"] = execution_result.get("steps", [])
        state["screenshots"] = execution_result.get("screenshots", [])
        
        # Legacy support (optional, can be removed if not used elsewhere)
        state["logs"] = [s["log"] for s in state["steps"]]
        
        # Save Report to Disk
        reporter = TestReporter()
        reporter.save_report(state["actions"], state["steps"], state["result"], state["screenshots"])
        
    except Exception as e:
        state["result"] = f"Execution failed: {str(e)}"
        state["logs"] = [f"System Error: {str(e)}"]
        
    return state


graph = StateGraph(AgentState)

graph.add_node("input", input_node)
graph.add_node("parser", parser_node)
graph.add_node("codegen", codegen_node)
graph.add_node("execute", execute_node)

graph.add_edge("input", "parser")
graph.add_edge("parser", "codegen")
graph.add_edge("codegen", "execute")

graph.set_entry_point("input")
graph.set_finish_point("execute")

agent = graph.compile()
