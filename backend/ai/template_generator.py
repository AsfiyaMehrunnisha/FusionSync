import os
import re
import json
from pydantic import BaseModel
from litellm import completion
from prompts.template_prompt import TEMPLATE_PROMPT, REFINE_TEMPLATE_PROMPT

class TemplateResponse(BaseModel):
    success: bool
    understanding: str = ""
    template_state: dict = {}
    error_message: str = ""

def _sanitize_json_string(raw: str) -> str:
    cleaned = re.sub(r"```(?:json)?", "", raw, flags=re.IGNORECASE)
    cleaned = cleaned.replace("```", "").strip()
    brace_start = cleaned.find("{")
    brace_end   = cleaned.rfind("}")
    if brace_start != -1 and brace_end != -1:
        cleaned = cleaned[brace_start: brace_end + 1]
    return cleaned

def _extract_fields_from_xml(xml_data: str) -> list:
    tags = re.findall(r"<([A-Z][A-Z0-9_]{2,})>", xml_data)
    fields = [t for t in tags if not t.startswith(("LIST_", "G_", "XX_", "DATA"))]
    return list(dict.fromkeys(fields))

def generate_template(xml_data: str, description: str) -> TemplateResponse:
    llm_model = os.environ.get("LLM_MODEL", "")
    api_key = (
        os.environ.get("OPENAI_API_KEY")
        or os.environ.get("ANTHROPIC_API_KEY")
        or os.environ.get("GEMINI_API_KEY")
        or os.environ.get("GROQ_API_KEY")
    )

    if not api_key:
        return TemplateResponse(
            success=False,
            error_message="LLM API Key is missing in the .env file."
        )

    detected_fields = _extract_fields_from_xml(xml_data)
    field_hint = ""
    if detected_fields:
        field_hint = f"\n\nDetected data fields in the XML: {', '.join(detected_fields)}"

    try:
        use_json_mode = "gpt" in llm_model.lower()
        response = completion(
            model=llm_model,
            messages=[
                {
                    "role": "system",
                    "content": "You are a BI Publisher expert. Output ONLY a valid JSON object conforming to the requested schema. No markdown."
                },
                {
                    "role": "user",
                    "content": TEMPLATE_PROMPT.format(
                        user_description=description,
                        xml_data=xml_data,
                    ) + field_hint
                }
            ],
            response_format={"type": "json_object"} if use_json_mode else None
        )

        content = response.choices[0].message.content
        clean_content = _sanitize_json_string(content)

        try:
            data = json.loads(clean_content)
        except json.JSONDecodeError:
            rescued = re.sub(r'\\(?!["\\/bfnrtu])', r'\\\\', clean_content)
            data = json.loads(rescued)

        return TemplateResponse(
            success=True,
            understanding=data.get("understanding", ""),
            template_state=data,
        )

    except Exception as e:
        return TemplateResponse(
            success=False,
            error_message=f"Error generating template: {str(e)}"
        )

def refine_template(xml_data: str, current_state: dict, user_message: str) -> TemplateResponse:
    llm_model = os.environ.get("LLM_MODEL", "")
    api_key = (
        os.environ.get("OPENAI_API_KEY")
        or os.environ.get("ANTHROPIC_API_KEY")
        or os.environ.get("GEMINI_API_KEY")
        or os.environ.get("GROQ_API_KEY")
    )

    if not api_key:
        return TemplateResponse(
            success=False,
            error_message="LLM API Key is missing in the .env file."
        )

    try:
        use_json_mode = "gpt" in llm_model.lower()
        response = completion(
            model=llm_model,
            messages=[
                {
                    "role": "system",
                    "content": "You are a BI Publisher expert layout designer. Output ONLY a valid JSON object representing the updated document state. No markdown."
                },
                {
                    "role": "user",
                    "content": REFINE_TEMPLATE_PROMPT.format(
                        user_message=user_message,
                        current_state=json.dumps(current_state, indent=2),
                        xml_data=xml_data,
                    )
                }
            ],
            response_format={"type": "json_object"} if use_json_mode else None
        )

        content = response.choices[0].message.content
        clean_content = _sanitize_json_string(content)

        try:
            data = json.loads(clean_content)
        except json.JSONDecodeError:
            rescued = re.sub(r'\\(?!["\\/bfnrtu])', r'\\\\', clean_content)
            data = json.loads(rescued)

        return TemplateResponse(
            success=True,
            understanding=data.get("understanding", ""),
            template_state=data,
        )

    except Exception as e:
        return TemplateResponse(
            success=False,
            error_message=f"Error refining template: {str(e)}"
        )
