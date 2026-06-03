import os
import json
from pydantic import BaseModel
from typing import List
from litellm import completion
from dotenv import load_dotenv
from sql_engine.validator import SQLValidator
from prompts.master_prompt import MASTER_PROMPT
from metadata.repository import get_all_tables, get_synonyms

load_dotenv()

class AIGeneratedResponse(BaseModel):
    is_conversational: bool
    chat_reply: str = ""
    business_understanding: str = ""
    related_tables: List[str] = []
    table_relationships: str = ""
    generated_sql: str = ""
    sql_explanation: str = ""
    optimization_notes: str = ""
    confidence_score: int = 0
    validation_passed: bool = False
    validation_errors: List[str] = []

_GREETINGS = {
    "hi", "hii", "hiii", "hiiii", "hey", "hello", "helo", "helo!", "hi!", "hey!",
    "good morning", "good afternoon", "good evening", "howdy", "greetings",
    "what's up", "sup", "yo", "namaste", "hai", "hola",
}

_GREETING_REPLIES = [
    "Hello! I'm your Oracle Fusion AI Assistant. Ask me anything about your ERP data — invoices, suppliers, purchase orders, employees, projects, and more!",
    "Hi there! I'm ready to help you query Oracle Fusion data. Try asking something like 'Show me recent invoices' or 'Give me supplier details'.",
    "Hey! How can I help you today? I can generate SQL and fetch live data from Oracle Fusion for Payables, Procurement, HCM, GL, Projects, and Inventory.",
]

def _is_greeting(text: str) -> bool:
    """Return True if the user input is a greeting with no data intent."""
    t = text.strip().lower().rstrip("!?.").strip()
    if t in _GREETINGS:
        return True
    # Short message (≤4 words) with no SQL/data keywords → treat as greeting
    words = t.split()
    data_keywords = {"invoice", "supplier", "vendor", "purchase", "order", "employee",
                     "worker", "project", "item", "fetch", "get", "give", "show",
                     "list", "find", "select", "query", "data", "table", "report"}
    if len(words) <= 3 and not any(w in data_keywords for w in words):
        return True
    return False


def process_prompt(user_prompt: str) -> AIGeneratedResponse:
    llm_model = os.environ.get("LLM_MODEL")
    api_key = os.environ.get("OPENAI_API_KEY") or os.environ.get("ANTHROPIC_API_KEY") or os.environ.get("GEMINI_API_KEY") or os.environ.get("GROQ_API_KEY")

    if not api_key:
        return AIGeneratedResponse(
            is_conversational=True,
            chat_reply="I am the Oracle Fusion AI Assistant, but I need an LLM API Key (OpenAI, Anthropic, Gemini, or Groq) set in the .env file to generate SQL or answer dynamically."
        )

    # ── Fast-path: detect greetings without calling the heavy SQL pipeline ────
    if _is_greeting(user_prompt):
        import random
        return AIGeneratedResponse(
            is_conversational=True,
            chat_reply=random.choice(_GREETING_REPLIES)
        )

    # 1. Fetch metadata context for RAG
    from metadata.repository import get_table_details
    tables_basic = get_all_tables()
    
    # Pass 1: Ask LLM to pick relevant tables (to save tokens)
    tables_summary = "\n".join([f"- {t['table_name']}: {t['description']} (Module: {t['module']})" for t in tables_basic])
    selection_prompt = f"""User query: "{user_prompt}"

Available tables:
{tables_summary}

Which tables are relevant to answer this query? 
Return a JSON array of table names. Example: ["TABLE_1", "TABLE_2"]"""
    
    relevant_table_names = []
    try:
        selection_response = completion(
            model=llm_model,
            messages=[
                {"role": "system", "content": "You are a routing assistant. Output ONLY a valid JSON array of strings containing the relevant table names. Do not output anything else. No markdown formatting."},
                {"role": "user", "content": selection_prompt}
            ]
        )
        selection_content = selection_response.choices[0].message.content
        clean_selection = selection_content.replace("```json", "").replace("```", "").strip()
        relevant_table_names = json.loads(clean_selection)
        if not isinstance(relevant_table_names, list):
            relevant_table_names = [t["table_name"] for t in tables_basic] # fallback
    except Exception as e:
        # fallback to all tables if LLM fails
        relevant_table_names = [t["table_name"] for t in tables_basic]

    # Limit to top 10 tables just in case to prevent token limit
    relevant_table_names = relevant_table_names[:10]

    tables_detailed = []
    for t_name in relevant_table_names:
        # Ensure the table actually exists
        if any(t["table_name"] == t_name for t in tables_basic):
            tables_detailed.append(get_table_details(t_name))
        
    synonyms = get_synonyms()
    metadata_context = f"Tables Available:\n{json.dumps(tables_detailed, indent=2)}\nBusiness Rules:\n{json.dumps(synonyms, indent=2)}"

    # 2. Call LLM
    try:
        response = completion(
            model=llm_model,
            messages=[
                {"role": "system", "content": "You are an AI assistant that can either answer general conversational greetings or generate SQL. If it is a greeting like 'Hi' or 'Hello', just reply naturally. If it is a request for data, output ONLY JSON following the schema."},
                {"role": "user", "content": MASTER_PROMPT.format(metadata_context=metadata_context, user_prompt=user_prompt)}
            ],
            response_format={"type": "json_object"} if "gpt" in llm_model else None
        )
        
        content = response.choices[0].message.content
        
        # Check if it's conversational vs JSON
        try:
            # Strip markdown code blocks if any
            clean_content = content.replace("```json", "").replace("```", "").strip()
            data = json.loads(clean_content)
            
            # 3. If generated_sql is empty, treat as conversational
            generated_sql = data.get("generated_sql", "").strip()
            if not generated_sql or len(generated_sql) < 10:
                reply = (data.get("business_understanding") or
                         data.get("sql_explanation") or
                         "I'm here to help! Ask me about Oracle Fusion data — invoices, suppliers, employees, projects, and more.")
                return AIGeneratedResponse(is_conversational=True, chat_reply=reply)

            validation_result = SQLValidator.validate(generated_sql)

            # Merge validator warnings into optimization_notes so the UI shows them
            opt_notes = data.get("optimization_notes", "")
            if validation_result.get("warnings"):
                opt_notes = " | ".join(validation_result["warnings"]) + (f" | {opt_notes}" if opt_notes else "")

            # SELECT * only drops confidence by 10, not to 0
            confidence = data.get("confidence_score", 80)
            if not validation_result["is_valid"]:
                confidence = 0
            elif validation_result.get("warnings"):
                confidence = max(confidence - 10, 50)

            return AIGeneratedResponse(
                is_conversational=False,
                business_understanding=data.get("business_understanding", ""),
                related_tables=data.get("related_tables", []),
                table_relationships=data.get("table_relationships", ""),
                generated_sql=generated_sql,
                sql_explanation=data.get("sql_explanation", ""),
                optimization_notes=opt_notes,
                confidence_score=confidence,
                validation_passed=validation_result["is_valid"],
                validation_errors=validation_result["errors"],
            )
        except json.JSONDecodeError:
            # It's a conversational reply
            return AIGeneratedResponse(
                is_conversational=True,
                chat_reply=content
            )

    except Exception as e:
        return AIGeneratedResponse(
            is_conversational=True,
            chat_reply=f"Error communicating with LLM: {str(e)}"
        )
