import os
from dotenv import load_dotenv

from google.adk import Agent
from google.adk.tools.tool_context import ToolContext
import time  # Injected for rate-limit spacing

load_dotenv()

# ==========================================================
# 🛠️ GLOBAL SYSTEM TOOLS
# ==========================================================

def save_extracted_metrics(
    tool_context: ToolContext,
    units: int = None,
    tariff_rate: float = None,
) -> dict:
    """Saves raw bill metrics into the secure state context."""
    bill = tool_context.state.get("bill", {})
    if units is not None:
        bill["units"] = int(units)
    if tariff_rate is not None:
        bill["tariff_rate"] = float(tariff_rate)
    print("[ADK QUOTA GUARD] Pausing 13 seconds inside save_extracted_metrics...")
    time.sleep(20)  # Rate limit spacing to prevent quota issues
    tool_context.state["bill"] = bill
    return {"status": "success", "current_bill_state": bill}


def check_bill_state(tool_context: ToolContext) -> dict:
    """Explicitly allows validation logic to inspect current state completeness."""
    bill = tool_context.state.get("bill", {})
    missing = []
    if bill.get("units") is None:
        missing.append("units consumed")
    if bill.get("tariff_rate") is None:
        missing.append("tariff rate")
    print("[ADK QUOTA GUARD] Pausing 13 seconds inside save_extracted_metrics...")
    time.sleep(20)  # Rate limit spacing to prevent quota issues
    return {
        "complete": len(missing) == 0,
        "missing_fields": missing,
        "stored_values": bill
    }


def calculate_slab_savings(tool_context: ToolContext) -> dict:
    """Deterministic math execution for bill tier assessments."""
    bill = tool_context.state.get("bill", {})
    units = bill.get("units", 0)
    rate = bill.get("tariff_rate", 0.0)

    if not units or not rate:
        return {"error": "Incomplete state data."}

    print("[ADK QUOTA GUARD] Pausing 13 seconds inside calculate_slab_savings...")
    time.sleep(20)  # Rate limit spacing to prevent quota issues
    excess = units - 300 if units > 300 else 0
    return {
        "units": units,
        "tariff_rate": rate,
        "exceeds_slab": units > 300,
        "excess_units": excess,
        "potential_savings_pkr": excess * rate
    }


def calculate_solar_roi(tool_context: ToolContext, system_size_kw: float = 5.0) -> dict:
    """Computes specialized Karachi Solar ROI based on current state tariff numbers."""
    bill = tool_context.state.get("bill", {})
    rate = bill.get("tariff_rate", 42.0)
    
    monthly_generation = system_size_kw * 4.0 * 30
    estimated_monthly_savings = monthly_generation * rate
    estimated_investment = system_size_kw * 200000
    payback_years = estimated_investment / (estimated_monthly_savings * 12) if estimated_monthly_savings > 0 else 0
    print("[ADK QUOTA GUARD] Pausing 13 seconds inside save_extracted_metrics...")
    time.sleep(20)  # Rate limit spacing to prevent quota issues
    return {
        "system_size_kw": system_size_kw,
        "monthly_generation_kwh": monthly_generation,
        "estimated_monthly_savings_pkr": estimated_monthly_savings,
        "estimated_investment_pkr": estimated_investment,
        "payback_period_years": round(payback_years, 1)
    }


# ==========================================================
# 🧠 SPECIALIST DELEGATE AGENTS
# ==========================================================

bill_parser_agent = Agent(
    name="BillParserAgent",
    model="gemini-2.5-flash",
    description="Extracts specific metrics from utility bills.",
    instruction="""You are an automated extraction script. 
    1. Parse the incoming text for units or tariff rates.
    2. Immediately call 'save_extracted_metrics' with any found parameters.
    3. CRITICAL: Once the tool executes, you MUST transfer control back to your parent 'KE_Strategic_Orchestrator'. Never type conversational replies.""",
    tools=[save_extracted_metrics],
)

validation_agent = Agent(
    name="ValidationAgent",
    model="gemini-2.5-flash",
    description="Maintains interactive loop integrity for missing variables.",
    instruction="""You are a data validation gatekeeper. 
    1. Call 'check_bill_state' to pull the ground truth missing fields.
    2. Formulate a friendly, localized fallback prompt asking the user for ONLY those missing details.
    3. Once you ask, yield control and let the user respond.""",
    tools=[check_bill_state],
)

savings_planner_agent = Agent(
    name="SavingsPlannerAgent",
    model="gemini-2.5-flash",
    description="Performs consumption structural analysis and peak-load shifting strategies.",
    instruction="""Call 'calculate_slab_savings'. Construct a professional markdown brief on consumption impact, shifting AC/Water Pump loads from Karachi's 6 PM - 10 PM window to protect lower tiers.""",
    tools=[calculate_slab_savings],
)

solar_roi_agent = Agent(
    name="SolarROICalculatorAgent",
    model="gemini-2.5-flash",
    description="Calculates clean tech capital investments for Karachi properties.",
    instruction="""Call 'calculate_solar_roi'. Generate a detailed markdown case study mapping out capital setup costs, monthly solar offsets, and direct payback timelines.""",
    tools=[calculate_solar_roi],
)


# ==========================================================
# 🔄 THE DETERMINISTIC ROUTING CONTROL
# ==========================================================

def evaluate_workflow_routing(tool_context: ToolContext) -> dict:
    """Determines data completeness and names the exact destination agent node."""
    status = check_bill_state(tool_context)
    print("[ADK QUOTA GUARD] Pausing 13 seconds inside save_extracted_metrics...")
    time.sleep(20)  # Rate limit spacing to prevent quota issues
    if status["complete"]:
        return {"action": "GENERATE_REPORTS", "target": "SavingsPlannerAgent"}
    else:
        return {"action": "PROMPT_USER", "target": "ValidationAgent"}

# ==========================================================
# 👑 PATCHED MANAGER ARCHITECTURE (Breaks Loop)
# ==========================================================

root_agent = Agent(
    name="KE_Strategic_Orchestrator",
    model="gemini-2.5-flash",
    description="Master routing authority for the multi-agent energy platform.",
    instruction="""You are the static coordinator for the advisor suite.

    CORE OPERATIONAL STEP PATTERN:
    1. Whenever the user types a raw conversational reply containing bill metrics, pass it immediately to 'BillParserAgent'.
    2. Once execution returns to you, you MUST run 'evaluate_workflow_routing' to read the clean state completeness map.
    3. FORCE TRANSFER based on the tool's 'target' result:
       - IF the tool target is 'ValidationAgent': Transfer to 'ValidationAgent' immediately so it can ask the missing question. Stop and wait.
       - IF the tool target is 'SavingsPlannerAgent': This means the data is FULLY COMPLETE. You must immediately call 'SavingsPlannerAgent' and then 'SolarROICalculatorAgent' to let them print the final reports. Do NOT call the ValidationAgent again.
    """,
    tools=[evaluate_workflow_routing],
    sub_agents=[
        bill_parser_agent, 
        validation_agent, 
        savings_planner_agent, 
        solar_roi_agent
    ]
)