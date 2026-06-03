TEMPLATE_PROMPT = """
You are an Oracle BI Publisher expert. Your task is to generate a basic BI Publisher template structure based on the provided XML Data Model output and user layout description.

PROJECT GOAL:
Generate raw code for a BI Publisher template (RTF or XLS/XML) that includes the correct BI Publisher syntax (`<?for-each:G_1?>`, `<?COLUMN_NAME?>`, etc.).

TEMPLATE FORMAT REQUESTED: {template_type}

USER LAYOUT DESCRIPTION:
{user_description}

XML DATA MODEL:
{xml_data}

INSTRUCTIONS:
1. Parse the XML structure to understand the data groups (e.g., `<G_1>`) and elements.
2. Based on the User Layout Description, write the necessary BI Publisher logic.
3. If TEMPLATE FORMAT is 'RTF', DO NOT output raw Microsoft RTF syntax like `{\\rtf1...}` or `\\par`. That syntax is unreadable. Instead, output clean, readable plain text containing the BI Publisher data fields and loop tags (e.g., `<?for-each:ROW?> ... <?end for-each?>`). 
4. ALWAYS include a Header or Footer section by default containing:
   - Report Date: `<?sysdate('DD-MMM-YYYY')?>`
   - Page Number: (Use standard text like `Page <?fo:page-number?> of <?fo:page-number-citation?>`)
5. If TEMPLATE FORMAT is 'XLS', output valid Excel XML format (XML Spreadsheet 2003) or HTML that Excel can open, with the appropriate `XDO_` named ranges or XSL-FO tags if possible. If generating standard XLS markup is too error-prone, output a basic HTML table representing the layout.
6. Return ONLY a valid JSON object matching the schema below.

OUTPUT FORMAT (JSON):
{{
  "understanding": "Brief explanation of how the XML maps to the layout",
  "generated_code": "The raw string content of the template file",
  "file_extension": "Either .rtf or .xls based on request"
}}
"""
