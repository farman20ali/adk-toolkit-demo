import os
from dotenv import load_dotenv
from google.adk import Agent, Workflow
from google.adk.tools.tool_context import ToolContext

load_dotenv()

# =====================================================================
# 🛠️ STEP 1: DEFINE OUR SECURE, STATE-AWARE DATA TOOLS
# =====================================================================

def save_extracted_metrics(tool_context: ToolContext, units: int, rate: float) -> dict:
    """Saves the extracted K-Electric utility metrics into the secure session state.
    
    Args:
        units: The total electricity units consumed as an integer.
        rate: The current cost per unit rate in PKR as a float.
    """
    # Write directly to ADK's native context state dictionary
    tool_context.state["units"] = int(units)
    tool_context.state["tariff_rate"] = float(rate)
    
    return {
        "status": "success", 
        "message": f"State updated: Tracked {units} units at {rate} PKR/unit."
    }


def calculate_slab_savings(tool_context: ToolContext) -> str:
    """Calculates deterministic utility slab drops using properties saved in state."""
    # Retrieve data safely from state, fallback to defaults if missing
    units = tool_context.state.get("units", 0)
    rate = tool_context.state.get("tariff_rate", 0.0)
    
    if units > 300:
        units_over_slab = units - 300
        potential_savings = units_over_slab * rate
        return (
            f"ANALYSIS CRITERIA MET: You are exceeding the base 300-unit protective slab by {units_over_slab} units. "
            f"Dropping down to the 300 slab saves you exactly {potential_savings} PKR on your base bill assessment."
        )
    return "You are already safely positioned within a protected low-tier consumption slab."

# =====================================================================
# 🧠 STEP 2: ORCHESTRATE THE SPECIALIZED WORKFLOW AGENTS
# =====================================================================

# Agent 1: Strict Extractor. Its only job is to run the tool and stop talking.
bill_parser_agent = Agent(
    name="BillParserAgent",
    model="gemini-2.5-flash",
    instruction="""You are a data validation agent. Read the user input carefully.
    Identify the consumed units and the current tariff rate. 
    You MUST execute the 'save_extracted_metrics' tool immediately using those values.
    Do not reply with general text conversational pleasantries. Just call the tool.""",
    tools=[save_extracted_metrics]
)

# Agent 2: The Karachi Consultant. Consumes the state properties to build the final markdown report.
optimizer_agent = Agent(
    name="EnergyOptimizerAgent",
    model="gemini-2.5-flash",
    instruction="""You are an expert Karachi K-Electric advisor. 
    1. Call 'calculate_slab_savings' to get the exact penalty metrics from state memory.
    2. Combine those mathematical results with a highly localized advice guide. 
       Tell them precisely how shifting heavy loads (ACs, Iron, Water Pumps) away from 
       Karachi's 6 PM - 10 PM peak hour brackets protects their slab categorization.
    3. Format everything into a clean, presentation-ready markdown report for the user.""",
    tools=[calculate_slab_savings]
)

# =====================================================================
# 🔀 STEP 3: CONFIGURE THE MULTI-AGENT GRAPH RELATIONSHIPS
# =====================================================================
root_agent = Workflow(
    name="KE_Advisor_Pipeline",
    edges=[("START", bill_parser_agent, optimizer_agent)]
)

# if __name__ == "__main__":
#     print("⚡ Starting KE Tariff Advisor Pipeline...")
    
#     # We are simulating a user's text input or OCR'd bill for testing our architecture
#     mock_bill_input = "K-Electric Bill - Billing Month: May 2026. Category: Residential. Total Units Consumed: 345 units. Current Tariff Rate: 35 PKR per unit."
    
#     try:
#         print("Passing bill into pipeline...\n")
#         # In ADK, we run the workflow and provide our initial input
#         # Note: If the google-adk syntax differs slightly, we can refine this execute command.
#         final_report = ke_advisor_workflow.run(mock_bill_input)
        
#         print("--- 💰 Final Optimized Report ---")
#         print(final_report)
#     except Exception as e:
#         print(f"Workflow execution failed: {e}")
#         print("\nPlease ensure your GEMINI_API_KEY is correctly set in your .env file.")
