from fastapi import FastAPI
from pydantic import BaseModel
from langchain.prompts import PromptTemplate
from langchain.tools import tool
import requests
import chromadb
import os
from typing import TypedDict
from langgraph.graph import StateGraph, END

app = FastAPI()

# -----------------------------------
# GEMINI CONFIG
# -----------------------------------
API_KEY =  os.getenv("GEMINI_API_KEY")

URL = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={API_KEY}"

# -----------------------------------
# CHROMADB SETUP
# -----------------------------------
client = chromadb.Client()

collection = client.get_or_create_collection("incident_logs")

# -----------------------------------
# SAMPLE INCIDENTS
# -----------------------------------
sample_logs = [
    "Database timeout in payment-service due to JDBC pool exhaustion.",
    "Kafka consumer lag detected in order-service.",
    "Redis connection failure in session-service.",
    "CPU spike detected in notification-service.",
    "MySQL deadlock issue in billing-service."
]

# -----------------------------------
# STORE SAMPLE LOGS
# -----------------------------------
for index, log in enumerate(sample_logs):

    try:
        collection.add(
            ids=[str(index)],
            documents=[log]
        )
    except:
        pass

# -----------------------------------
# REQUEST DTO
# -----------------------------------
class IncidentRequest(BaseModel):
    logs: str

# -----------------------------------
# LANGGRAPH STATE
# -----------------------------------
class IncidentState(TypedDict):
    logs: str
    retrieved_logs: list
    analysis: str

# -----------------------------------
# LANGCHAIN TOOL
# -----------------------------------
@tool
def search_logs(log_query: str):
    """
    Search similar historical incident logs.
    """

    results = collection.query(
        query_texts=[log_query],
        n_results=2
    )

    return results["documents"][0]

# -----------------------------------
# LOG RETRIEVAL AGENT
# -----------------------------------
def log_retrieval_agent(state):

    retrieved_logs = search_logs.invoke(state["logs"])

    state["retrieved_logs"] = retrieved_logs

    return state

# -----------------------------------
# RCA ANALYZER AGENT
# -----------------------------------
def rca_agent(state):

    template = """
    You are an AI-powered Production Incident Root Cause Analyzer.

    Similar Previous Incidents:
    {similar_logs}

    Analyze the following logs and provide:

    1. Root Cause
    2. Affected Service
    3. Severity
    4. Recommended Fix

    Logs:
    {logs}
    """

    prompt_template = PromptTemplate(
        input_variables=["similar_logs", "logs"],
        template=template
    )

    prompt = prompt_template.format(
        similar_logs=state["retrieved_logs"],
        logs=state["logs"]
    )

    payload = {
        "contents": [
            {
                "parts": [
                    {
                        "text": prompt
                    }
                ]
            }
        ]
    }

    headers = {
        "Content-Type": "application/json"
    }

    response = requests.post(URL, json=payload, headers=headers)

    result = response.json()

    state["analysis"] = result["candidates"][0]["content"]["parts"][0]["text"]

    return state

# -----------------------------------
# LANGGRAPH WORKFLOW
# -----------------------------------
workflow = StateGraph(IncidentState)

workflow.add_node("LogRetriever", log_retrieval_agent)
workflow.add_node("RCAAnalyzer", rca_agent)

workflow.set_entry_point("LogRetriever")

workflow.add_edge("LogRetriever", "RCAAnalyzer")
workflow.add_edge("RCAAnalyzer", END)

app_graph = workflow.compile()

# -----------------------------------
# HOME API
# -----------------------------------
@app.get("/")
def home():
    return {
        "message": "AI Incident Root Cause Analyzer Running"
    }

# -----------------------------------
# INCIDENT ANALYSIS API
# -----------------------------------
@app.post("/analyze")
def analyze_incident(request: IncidentRequest):

    initial_state = {
        "logs": request.logs,
        "retrieved_logs": [],
        "analysis": ""
    }

    final_state = app_graph.invoke(initial_state)

    return {
        "retrieved_logs": final_state["retrieved_logs"],
        "analysis": final_state["analysis"]
    }