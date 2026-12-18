
from typing import Literal

from langgraph.graph import StateGraph, START, END

from agent.state import TripState

from agent.nodes import (
    retrieve_context,
    planner_node,
    budget_auditor_node
)


# STEP 1: Routing after context retrieval

def route_after_context(
    state: TripState
) -> Literal["planner", "end"]:

    if state.get("error"):
        return "end"

    return "planner"


# STEP 2: Routing after itinerary generation

def route_after_planner(
    state: TripState
) -> Literal["auditor", "end"]:

    if state.get("error"):
        return "end"

    if not state.get("itinerary"):
        return "end"

    return "auditor"


# STEP 3: Routing after budget verification

def route_after_auditor(
    state: TripState
) -> Literal["planner", "end"]:

    print("\n[ROUTER] Evaluating next action")

    # Stop if an error occurred

    if state.get("error"):

        print("Stopping due to an error.")

        return "end"

    # Stop if itinerary is approved

    if state.get("within_budget", False):

        print("Budget satisfied. Ending workflow.")

        return "end"

    # Check iteration limit

    iteration = state.get("iteration", 0)

    max_iterations = state.get(
        "max_iterations", 2
    )

    if iteration >= max_iterations:

        print("Maximum iterations reached.")

        print("No verified affordable itinerary found.")

        return "end"

    # Send feedback to Planner

    print("Budget exceeded. Re-planning required.")

    return "planner"


# STEP 4: Build the LangGraph workflow

def build_graph():

    workflow = StateGraph(TripState)

    # Register all nodes

    workflow.add_node(
        "context",
        retrieve_context
    )

    workflow.add_node(
        "planner",
        planner_node
    )

    workflow.add_node(
        "auditor",
        budget_auditor_node
    )

    # Define starting point

    workflow.add_edge(
        START,
        "context"
    )

    # Conditional routing after context retrieval

    workflow.add_conditional_edges(
        "context",
        route_after_context,
        {
            "planner": "planner",
            "end": END
        }
    )

    # Conditional routing after Planner

    workflow.add_conditional_edges(
        "planner",
        route_after_planner,
        {
            "auditor": "auditor",
            "end": END
        }
    )

    # Conditional routing after Budget Auditor

    workflow.add_conditional_edges(
        "auditor",
        route_after_auditor,
        {
            "planner": "planner",
            "end": END
        }
    )

    # Compile the workflow

    return workflow.compile()


# Create the executable agent

trip_agent = build_graph()
