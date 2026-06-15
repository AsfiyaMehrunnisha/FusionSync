import io
import re
import os
import docx
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.section import WD_ORIENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
import xlsxwriter

# Helper to hex-to-RGB conversion for python-docx
def hex_to_rgb(hex_str):
    hex_str = hex_str.lstrip('#')
    if len(hex_str) == 3:
        hex_str = ''.join([c*2 for c in hex_str])
    if len(hex_str) != 6:
        return RGBColor(30, 41, 59) # default dark slate
    return RGBColor(int(hex_str[0:2], 16), int(hex_str[2:4], 16), int(hex_str[4:6], 16))

# Helper to set cell background shading in python-docx
def set_cell_background(cell, hex_color):
    try:
        tcPr = cell._tc.get_or_add_tcPr()
        shd = OxmlElement('w:shd')
        shd.set(qn('w:val'), 'clear')
        shd.set(qn('w:color'), 'auto')
        shd.set(qn('w:fill'), hex_color.lstrip('#'))
        tcPr.append(shd)
    except Exception as e:
        print(f"Error setting background color: {e}")

# Helper to set cell borders in python-docx
def set_cell_borders(cell):
    try:
        tcPr = cell._tc.get_or_add_tcPr()
        tcBorders = OxmlElement('w:tcBorders')
        for border_name in ['top', 'left', 'bottom', 'right']:
            border = OxmlElement(f'w:{border_name}')
            border.set(qn('w:val'), 'single')
            border.set(qn('w:sz'), '4')  # 0.5 pt
            border.set(qn('w:space'), '0')
            border.set(qn('w:color'), 'D1D5DB')  # light gray
            tcBorders.append(border)
        tcPr.append(tcBorders)
    except Exception as e:
        print(f"Error setting borders: {e}")

# ── 1. RTF Compiler ────────────────────────────────────────────────────────────
def compile_to_rtf(state: dict) -> str:
    """
    Compile CurrentTemplateState JSON into a valid, standard-compliant RTF string.
    """
    layout = state.get("layout", {})
    orientation = layout.get("pageOrientation", "portrait")
    theme_color = layout.get("themeColor", "#1e3a8a")
    font_family = layout.get("fontFamily", "Arial")
    
    # Simple color palette parsing for RTF colortbl
    # Default color table: index 0 (auto), index 1 (black), index 2 (theme_color), index 3 (light_gray)
    r, g, b = 30, 58, 138  # default theme
    hex_clean = theme_color.lstrip('#')
    if len(hex_clean) == 6:
        r = int(hex_clean[0:2], 16)
        g = int(hex_clean[2:4], 16)
        b = int(hex_clean[4:6], 16)
        
    color_tbl = f";\\red0\\green0\\blue0;\\red{r}\\green{g}\\blue{b};\\red243\\green244\\blue246;\\red255\\green255\\blue255;"
    
    # Page setup
    # Twips: 1 inch = 1440 twips. Letter = 8.5 x 11 inches.
    if orientation == "landscape":
        paper_w = 15840
        paper_h = 12240
        landscape_str = "\\landscape"
    else:
        paper_w = 12240
        paper_h = 15840
        landscape_str = ""
        
    rtf = []
    # Header
    rtf.append("{\\rtf1\\ansi\\deff0")
    # Font Table
    rtf.append(f"{{\\fonttbl{{\\f0\\fnil\\fcharset0 {font_family};}}}}")
    # Color Table
    rtf.append(f"{{\\colortbl {color_tbl};}}")
    # Document Page size and Margins
    rtf.append(f"\\paperw{paper_w}\\paperh{paper_h}\\margl1440\\margr1440\\margt1440\\margb1440{landscape_str}\\sectd\\sbknone")
    
    # Header Text
    header_state = state.get("header", {})
    header_title = header_state.get("title", "Report")
    header_subtitle = header_state.get("subtitle", "")
    show_date = header_state.get("showDate", True)
    
    rtf.append("{\\header \\pard\\qr\\f0\\fs16 ")
    if show_date:
        rtf.append("Date: <?xdofx:to_char(sysdate,'DD-MON-YYYY')?>")
    rtf.append("\\par\\pard\\ql\\par}")
    
    # Footer Setup
    footer_state = state.get("footer", {})
    footer_text = footer_state.get("text", "")
    show_page_num = footer_state.get("showPageNumbers", True)
    
    rtf.append("{\\footer \\pard\\plain\\f0\\fs16\\cf1 ")
    if footer_text:
        rtf.append(f"{footer_text}  |  ")
    if show_page_num:
        rtf.append("Page {\\field{\\*\\fldinst PAGE}} of {\\field{\\*\\fldinst NUMPAGES}}")
    rtf.append("\\par}")
    
    # Document Body Title
    logo = layout.get("logo", {})
    if logo.get("enabled"):
        logo_pos = logo.get("position", "left")
        align_str = "\\ql" if logo_pos == "left" else ("\\qc" if logo_pos == "center" else "\\qr")
        rtf.append(f"\\pard{align_str}\\cf2\\b\\fs24 [ COMPANY LOGO ]\\b0\\par\\pard\\ql\\par")
        
    rtf.append(f"\\pard\\ql\\f0\\fs28\\cf2\\b {header_title}\\b0\\par")
    if header_subtitle:
        rtf.append(f"\\pard\\ql\\f0\\fs18\\cf1 {header_subtitle}\\par")
    rtf.append("\\pard\\ql\\par")
    
    # Render sections (Tables)
    for sec in state.get("sections", []):
        sec_type = sec.get("type", "table")
        sec_title = sec.get("title", "")
        group_path = sec.get("groupPath", "G_1")
        columns = sec.get("columns", [])
        
        if sec_title:
            rtf.append(f"\\pard\\ql\\f0\\fs20\\cf2\\b {sec_title}\\b0\\par\\par")
            
        if sec_type == "summary":
            for item in sec.get("items", []):
                lbl = item.get("label", "")
                val = item.get("value", "")
                rtf.append(f"\\pard\\ql\\f0\\fs20\\b {lbl}:\\b0  {val}\\par")
            rtf.append("\\par")
            
        if sec_type == "table" and columns:
            # We construct a table
            total_width_twips = paper_w - 2880  # paper width minus margins
            
            # Let's parse columns and calculate cell boundaries
            # Columns list holds width: "20%" or "150px" etc. Let's assign relative proportions
            widths = []
            for col in columns:
                w_str = str(col.get("width", ""))
                match = re.match(r"(\d+)", w_str)
                if match:
                    widths.append(int(match.group(1)))
                else:
                    widths.append(100) # fallback
            
            total_prop = sum(widths) if widths else 1
            scaled_widths = [int((w / total_prop) * total_width_twips) for w in widths]
            
            # Row 1: Header row setup
            rtf.append("\\trowd\\trgaph108\\trleft0")
            current_x = 0
            for w in scaled_widths:
                current_x += w
                # Set cell background to theme color (\clcbpat2) and cell borders
                rtf.append(f"\\clvertalt\\clshdng10000\\clcbpat2\\clbrdrt\\brdrs\\brdrw10\\clbrdrb\\brdrs\\brdrw10\\clbrdrl\\brdrs\\brdrw10\\clbrdrr\\brdrs\\brdrw10\\cellx{current_x}")
            
            # Header content
            for col in columns:
                label = col.get("label", "Field")
                rtf.append(f"\\pard\\intbl\\plain\\f0\\fs18\\b\\cf4\\qc {label}\\cell")
            rtf.append("\\row")
            
            # Row 2: Data Row Loop Setup
            rtf.append("\\trowd\\trgaph108\\trleft0")
            current_x = 0
            for w in scaled_widths:
                current_x += w
                rtf.append(f"\\clvertalt\\clbrdrt\\brdrs\\brdrw10\\clbrdrb\\brdrs\\brdrw10\\clbrdrl\\brdrs\\brdrw10\\clbrdrr\\brdrs\\brdrw10\\cellx{current_x}")
            
            # Data cells
            for i, col in enumerate(columns):
                field = col.get("fieldPath", "")
                bold = "\\b" if col.get("bold") else ""
                bold_end = "\\b0" if col.get("bold") else ""
                
                cell_content = f"<?{field}?>"
                # Oracle BI Publisher loop wraps the first field and the last field in the table row
                if i == 0:
                    cell_content = f"<?for-each:{group_path}?>{cell_content}"
                if i == len(columns) - 1:
                    cell_content = f"{cell_content}<?end for-each?>"
                    
                align = "\\qr" if col.get("isTotal") else "\\ql"
                rtf.append(f"\\pard\\intbl\\plain\\f0\\fs18{bold}\\cf1{align} {cell_content}{bold_end}\\cell")
            rtf.append("\\row")
            
            # Check if any columns are marked as total. If so, render a total row
            has_totals = any(col.get("isTotal") for col in columns)
            if has_totals:
                rtf.append("\\trowd\\trgaph108\\trleft0")
                current_x = 0
                for w in scaled_widths:
                    current_x += w
                    rtf.append(f"\\clvertalt\\clshdng10000\\clcbpat3\\clbrdrt\\brdrs\\brdrw10\\clbrdrb\\brdrs\\brdrw10\\cellx{current_x}")
                
                for i, col in enumerate(columns):
                    if i == 0:
                        rtf.append("\\pard\\intbl\\plain\\f0\\fs18\\b\\cf1\\ql Total\\cell")
                    elif col.get("isTotal"):
                        field = col.get("fieldPath", "")
                        # BIP sum expression e.g. <?sum(INVOICE_AMOUNT)?>
                        rtf.append(f"\\pard\\intbl\\plain\\f0\\fs18\\b\\cf1\\qr <?sum({field})?>\\cell")
                    else:
                        rtf.append("\\pard\\intbl\\plain\\f0\\fs18\\b\\cf1\\cell")
                rtf.append("\\row")
            
            rtf.append("\\pard\\ql\\par")
            
    rtf.append("}")
    return "".join(rtf)

# ── 2. DOCX Compiler ───────────────────────────────────────────────────────────
def compile_to_docx(state: dict) -> bytes:
    """
    Compile CurrentTemplateState JSON into a fully styled native DOCX byte stream.
    """
    doc = Document()
    
    layout = state.get("layout", {})
    orientation = layout.get("pageOrientation", "portrait")
    theme_color = layout.get("themeColor", "#1e3a8a")
    font_family = layout.get("fontFamily", "Arial")
    
    # Configure document fonts
    style = doc.styles['Normal']
    font = style.font
    font.name = font_family
    font.size = Pt(10.5)
    
    # Theme color RGB object
    theme_rgb = hex_to_rgb(theme_color)
    
    # Set Orientation
    section = doc.sections[-1]
    if orientation == "landscape":
        new_width, new_height = section.page_height, section.page_width
        section.page_width = new_width
        section.page_height = new_height
        section.orientation = WD_ORIENT.LANDSCAPE
        
    # Configure margins (1 inch)
    section.top_margin = Inches(1)
    section.bottom_margin = Inches(1)
    section.left_margin = Inches(1)
    section.right_margin = Inches(1)
    
    # Header Setup
    header_state = state.get("header", {})
    header_title = header_state.get("title", "Report")
    header_subtitle = header_state.get("subtitle", "")
    show_date = header_state.get("showDate", True)
    
    doc_header = section.header
    header_para = doc_header.paragraphs[0]
    header_para.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    if show_date:
        run = header_para.add_run("Date: <?xdofx:to_char(sysdate,'DD-MON-YYYY')?>")
        run.font.size = Pt(8.5)
        run.font.color.rgb = RGBColor(148, 163, 184) # slate secondary
        
    # Footer Setup
    footer_state = state.get("footer", {})
    footer_text = footer_state.get("text", "")
    show_page_num = footer_state.get("showPageNumbers", True)
    
    doc_footer = section.footer
    footer_para = doc_footer.paragraphs[0]
    footer_para.alignment = WD_ALIGN_PARAGRAPH.LEFT
    
    footer_run = footer_para.add_run()
    footer_run.font.size = Pt(8.5)
    footer_run.font.color.rgb = RGBColor(148, 163, 184)
    
    footer_parts = []
    if footer_text:
        footer_parts.append(footer_text)
    if show_page_num:
        footer_parts.append("Page <?fo:page-number?> of <?fo:page-number-citation:xdofo:last-page-sequence?>")
        
    footer_run.text = "  |  ".join(footer_parts)
    
    # Logo
    logo = layout.get("logo", {})
    if logo.get("enabled"):
        logo_pos = logo.get("position", "left")
        logo_para = doc.add_paragraph()
        if logo_pos == "left":
            logo_para.alignment = WD_ALIGN_PARAGRAPH.LEFT
        elif logo_pos == "center":
            logo_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
        else:
            logo_para.alignment = WD_ALIGN_PARAGRAPH.RIGHT
            
        logo_run = logo_para.add_run("[ COMPANY LOGO ]")
        logo_run.bold = True
        logo_run.font.size = Pt(12)
        logo_run.font.color.rgb = theme_rgb
        
    # Title
    title_para = doc.add_paragraph()
    title_para.paragraph_format.space_before = Pt(10)
    title_para.paragraph_format.space_after = Pt(4)
    title_run = title_para.add_run(header_title)
    title_run.bold = True
    title_run.font.size = Pt(16)
    title_run.font.color.rgb = theme_rgb
    
    if header_subtitle:
        sub_para = doc.add_paragraph()
        sub_para.paragraph_format.space_after = Pt(15)
        sub_run = sub_para.add_run(header_subtitle)
        sub_run.font.size = Pt(10)
        sub_run.font.color.rgb = RGBColor(100, 116, 139)
        
    # Render sections (Tables)
    for sec in state.get("sections", []):
        sec_type = sec.get("type", "table")
        sec_title = sec.get("title", "")
        group_path = sec.get("groupPath", "G_1")
        columns = sec.get("columns", [])
        
        if sec_title:
            sec_title_para = doc.add_paragraph()
            sec_title_para.paragraph_format.space_before = Pt(15)
            sec_title_para.paragraph_format.space_after = Pt(6)
            sec_title_run = sec_title_para.add_run(sec_title)
            sec_title_run.bold = True
            sec_title_run.font.size = Pt(12)
            sec_title_run.font.color.rgb = theme_rgb
            
        if sec_type == "summary":
            for item in sec.get("items", []):
                p = doc.add_paragraph()
                p.paragraph_format.space_after = Pt(2)
                r1 = p.add_run(f"{item.get('label', '')}: ")
                r1.bold = True
                r1.font.size = Pt(10)
                r2 = p.add_run(str(item.get("value", "")))
                r2.font.size = Pt(10)
            doc.add_paragraph()
            
        if sec_type == "table" and columns:
            num_cols = len(columns)
            # 1 header row + 1 data row + 1 total row (if totals exist)
            has_totals = any(col.get("isTotal") for col in columns)
            num_rows = 3 if has_totals else 2
            
            table = doc.add_table(rows=num_rows, cols=num_cols)
            table.autofit = True
            
            # Style Header Row
            hdr_cells = table.rows[0].cells
            for idx, col in enumerate(columns):
                cell = hdr_cells[idx]
                cell.text = col.get("label", "Field")
                set_cell_background(cell, theme_color)
                set_cell_borders(cell)
                # Font style
                for paragraph in cell.paragraphs:
                    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
                    for run in paragraph.runs:
                        run.font.bold = True
                        run.font.color.rgb = RGBColor(255, 255, 255) # white header text
                        run.font.size = Pt(9.5)
                        
            # Style Data Row
            data_cells = table.rows[1].cells
            for idx, col in enumerate(columns):
                cell = data_cells[idx]
                field = col.get("fieldPath", "")
                cell_val = f"<?{field}?>"
                
                if idx == 0:
                    cell_val = f"<?for-each:{group_path}?>{cell_val}"
                if idx == num_cols - 1:
                    cell_val = f"{cell_val}<?end for-each?>"
                    
                cell.text = cell_val
                set_cell_borders(cell)
                
                # Format alignment and bold
                for paragraph in cell.paragraphs:
                    paragraph.alignment = WD_ALIGN_PARAGRAPH.RIGHT if col.get("isTotal") else WD_ALIGN_PARAGRAPH.LEFT
                    for run in paragraph.runs:
                        run.font.bold = col.get("bold", False)
                        run.font.size = Pt(9)
                        
            # Style Total Row if applicable
            if has_totals:
                total_cells = table.rows[2].cells
                for idx, col in enumerate(columns):
                    cell = total_cells[idx]
                    set_cell_background(cell, "#F3F4F6") # Light background
                    set_cell_borders(cell)
                    
                    if idx == 0:
                        cell.text = "Total"
                    elif col.get("isTotal"):
                        field = col.get("fieldPath", "")
                        cell.text = f"<?sum({field})?>"
                    else:
                        cell.text = ""
                        
                    for paragraph in cell.paragraphs:
                        paragraph.alignment = WD_ALIGN_PARAGRAPH.RIGHT if col.get("isTotal") else WD_ALIGN_PARAGRAPH.LEFT
                        for run in paragraph.runs:
                            run.font.bold = True
                            run.font.size = Pt(9)
                            
            doc.add_paragraph() # space after table
            
    # Save doc to memory stream
    file_stream = io.BytesIO()
    doc.save(file_stream)
    file_stream.seek(0)
    return file_stream.getvalue()

# ── 3. XLSX Compiler ──────────────────────────────────────────────────────────
def compile_to_xlsx(state: dict) -> bytes:
    """
    Compile CurrentTemplateState JSON into a fully styled native XLSX template byte stream.
    """
    output_stream = io.BytesIO()
    
    workbook = xlsxwriter.Workbook(output_stream, {'in_memory': True})
    worksheet = workbook.add_worksheet("Report Template")
    
    layout = state.get("layout", {})
    theme_color = layout.get("themeColor", "#1e3a8a")
    
    # Configure styles
    header_format = workbook.add_format({
        'bold': True,
        'font_color': 'white',
        'bg_color': theme_color,
        'border': 1,
        'border_color': '#D1D5DB',
        'align': 'center',
        'valign': 'vcenter'
    })
    
    cell_format = workbook.add_format({
        'border': 1,
        'border_color': '#D1D5DB',
        'align': 'left',
        'valign': 'vcenter'
    })
    
    cell_bold_format = workbook.add_format({
        'bold': True,
        'border': 1,
        'border_color': '#D1D5DB',
        'align': 'left',
        'valign': 'vcenter'
    })
    
    cell_total_format = workbook.add_format({
        'bold': True,
        'border': 1,
        'border_color': '#D1D5DB',
        'align': 'right',
        'valign': 'vcenter'
    })
    
    total_label_format = workbook.add_format({
        'bold': True,
        'border': 1,
        'border_color': '#D1D5DB',
        'bg_color': '#F3F4F6',
        'align': 'left',
        'valign': 'vcenter'
    })
    
    total_val_format = workbook.add_format({
        'bold': True,
        'border': 1,
        'border_color': '#D1D5DB',
        'bg_color': '#F3F4F6',
        'align': 'right',
        'valign': 'vcenter'
    })
    
    title_format = workbook.add_format({
        'bold': True,
        'font_size': 16,
        'font_color': theme_color
    })
    
    subtitle_format = workbook.add_format({
        'font_size': 10,
        'font_color': '#475569'
    })
    
    # Write Title
    header_state = state.get("header", {})
    worksheet.write(1, 1, header_state.get("title", "Report Title"), title_format)
    
    sub = header_state.get("subtitle", "")
    if sub:
        worksheet.write(2, 1, sub, subtitle_format)
        
    row_idx = 4
    
    for sec in state.get("sections", []):
        sec_type = sec.get("type", "table")
        sec_title = sec.get("title", "")
        group_path = sec.get("groupPath", "G_1")
        columns = sec.get("columns", [])
        
        if sec_title:
            sec_fmt = workbook.add_format({'bold': True, 'font_size': 12, 'font_color': theme_color})
            worksheet.write(row_idx, 1, sec_title, sec_fmt)
            row_idx += 1
            
        if sec_type == "summary":
            for item in sec.get("items", []):
                worksheet.write(row_idx, 1, item.get("label", ""), cell_bold_format)
                worksheet.write(row_idx, 2, item.get("value", ""), cell_format)
                row_idx += 1
            row_idx += 1
            
        if sec_type == "table" and columns:
            # Header Row
            for col_idx, col in enumerate(columns):
                label = col.get("label", "Field")
                worksheet.write(row_idx, col_idx + 1, label, header_format)
            worksheet.set_row(row_idx, 24)
            row_idx += 1
            
            # Data Row (with BI Publisher tags)
            for col_idx, col in enumerate(columns):
                field = col.get("fieldPath", "")
                cell_val = f"<?{field}?>"
                
                # Wrapping standard BIP spreadsheet loop syntax
                if col_idx == 0:
                    cell_val = f"<?for-each:{group_path}?>{cell_val}"
                if col_idx == len(columns) - 1:
                    cell_val = f"{cell_val}<?end for-each?>"
                    
                col_bold = col.get("bold", False)
                is_total = col.get("isTotal", False)
                
                fmt = cell_total_format if is_total else (cell_bold_format if col_bold else cell_format)
                worksheet.write(row_idx, col_idx + 1, cell_val, fmt)
            worksheet.set_row(row_idx, 20)
            row_idx += 1
            
            # Totals Row if needed
            has_totals = any(col.get("isTotal") for col in columns)
            if has_totals:
                for col_idx, col in enumerate(columns):
                    if col_idx == 0:
                        worksheet.write(row_idx, col_idx + 1, "Total", total_label_format)
                    elif col.get("isTotal"):
                        field = col.get("fieldPath", "")
                        # BIP sum formula
                        worksheet.write(row_idx, col_idx + 1, f"<?sum({field})?>", total_val_format)
                    else:
                        worksheet.write(row_idx, col_idx + 1, "", total_label_format)
                worksheet.set_row(row_idx, 20)
                row_idx += 1
                
            row_idx += 2 # gap after table
            
    workbook.close()
    output_stream.seek(0)
    return output_stream.getvalue()
