import os
import json
from pydantic import BaseModel
from litellm import completion
from prompts.template_prompt import TEMPLATE_PROMPT

class TemplateResponse(BaseModel):
    success: bool
    understanding: str = ""
    generated_code: str = ""
    file_extension: str = ""
    error_message: str = ""

def generate_template(xml_data: str, description: str, template_type: str) -> TemplateResponse:
    llm_model = os.environ.get("LLM_MODEL")
    api_key = os.environ.get("OPENAI_API_KEY") or os.environ.get("ANTHROPIC_API_KEY") or os.environ.get("GEMINI_API_KEY") or os.environ.get("GROQ_API_KEY")

    if not api_key:
        return TemplateResponse(
            success=False,
            error_message="LLM API Key is missing in the .env file."
        )

    try:
        response = completion(
            model=llm_model,
            messages=[
                {"role": "system", "content": "You are a BI Publisher expert. Output ONLY valid JSON matching the schema."},
                {"role": "user", "content": TEMPLATE_PROMPT.format(
                    template_type=template_type,
                    user_description=description,
                    xml_data=xml_data
                )}
            ],
            response_format={"type": "json_object"} if "gpt" in llm_model else None
        )
        
        content = response.choices[0].message.content
        
        # Strip markdown code blocks if any
        clean_content = content.replace("```json", "").replace("```", "").strip()
        data = json.loads(clean_content)
        
        return TemplateResponse(
            success=True,
            understanding=data.get("understanding", ""),
            generated_code=data.get("generated_code", ""),
            file_extension=data.get("file_extension", ".rtf" if template_type == "RTF" else ".xls")
        )

    except Exception as e:
        return TemplateResponse(
            success=False,
            error_message=f"Error communicating with LLM: {str(e)}"
        )
