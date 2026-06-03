"""
Oracle Fusion REST API Connection Module
"""

import os
import re
import requests
from requests.auth import HTTPBasicAuth
from dotenv import load_dotenv

load_dotenv()

FUSION_URL      = os.environ.get("FUSION_URL", "").rstrip("/")
FUSION_USERNAME = os.environ.get("FUSION_USERNAME", "")
FUSION_PASSWORD = os.environ.get("FUSION_PASSWORD", "")
FUSION_REST_VER = os.environ.get("FUSION_REST_VERSION", "11.13.18.05")

FSCM_BASE = f"{FUSION_URL}/fscmRestApi/resources/{FUSION_REST_VER}"
HCM_BASE  = f"{FUSION_URL}/hcmRestApi/resources/{FUSION_REST_VER}"

TABLE_TO_REST = {
    "POZ_SUPPLIERS":              f"{FSCM_BASE}/suppliers",
    "POZ_SUPPLIERS_V":            f"{FSCM_BASE}/suppliers",
    "POZ_SUPPLIER_SITES_ALL_M":   f"{FSCM_BASE}/suppliers",
    "AP_SUPPLIERS":               f"{FSCM_BASE}/suppliers",
    "PO_HEADERS_ALL":             f"{FSCM_BASE}/purchaseOrders",
    "PO_LINES_ALL":               f"{FSCM_BASE}/purchaseOrders",
    "PO_LINE_LOCATIONS_ALL":      f"{FSCM_BASE}/purchaseOrders",
    "PO_DISTRIBUTIONS_ALL":       f"{FSCM_BASE}/purchaseOrders",
    "AP_INVOICES_ALL":            f"{FSCM_BASE}/invoices",
    "AP_INVOICE_LINES_ALL":       f"{FSCM_BASE}/invoices",
    "AP_PAYMENTS_ALL":            f"{FSCM_BASE}/invoices",
    "RA_CUSTOMER_TRX_ALL":        f"{FSCM_BASE}/invoices",
    "HZ_CUST_ACCOUNTS":           f"{FSCM_BASE}/suppliers",
    "HZ_PARTIES":                 f"{FSCM_BASE}/suppliers",
    "PER_ALL_PEOPLE_F":           f"{HCM_BASE}/workers",
    "PER_ALL_ASSIGNMENTS_F":      f"{HCM_BASE}/workers",
    "PER_JOBS":                   f"{HCM_BASE}/jobs",
    "PER_DEPARTMENTS":            f"{HCM_BASE}/departments",
    "HR_LOCATIONS_ALL":           f"{HCM_BASE}/locations",
    "PA_PROJECTS_ALL":            f"{FSCM_BASE}/projects",
    "PA_TASKS":                   f"{FSCM_BASE}/projects",
    "MTL_SYSTEM_ITEMS_B":         f"{FSCM_BASE}/items",
    "INV_ORGANIZATION_DEFINITIONS": f"{FSCM_BASE}/inventoryOrganizations",
}

KEYWORD_FALLBACK = [
    (["SUPPLIER", "VENDOR", "POZ_SUPPLIER"],     "POZ_SUPPLIERS",     f"{FSCM_BASE}/suppliers"),
    (["INVOICE", "AP_INVOICE"],                  "AP_INVOICES_ALL",   f"{FSCM_BASE}/invoices"),
    (["PURCHASE ORDER", "PO_HEADER", "PURCHASE"],"PO_HEADERS_ALL",    f"{FSCM_BASE}/purchaseOrders"),
    (["WORKER", "EMPLOYEE", "PERSON", "STAFF"],  "PER_ALL_PEOPLE_F",  f"{HCM_BASE}/workers"),
    (["PROJECT"],                                "PA_PROJECTS_ALL",   f"{FSCM_BASE}/projects"),
    (["ITEM", "PRODUCT", "INVENTORY"],           "MTL_SYSTEM_ITEMS_B",f"{FSCM_BASE}/items"),
]

# Oracle DB column → REST camelCase field name
COLUMN_TO_REST = {
    "CREATION_DATE": "CreationDate", "CREATIONDATE": "CreationDate",
    "CREATED_DATE":  "CreationDate", "CREATED_BY":   "CreatedBy",
    "CREATEDBY":     "CreatedBy",    "LAST_UPDATE_DATE": "LastUpdateDate",
    "INVOICE_DATE":  "InvoiceDate",  "INVOICEDATE":  "InvoiceDate",
    "INVOICE_NUMBER":"InvoiceNumber","INVOICENUMBER":"InvoiceNumber",
    "INVOICE_AMOUNT":"InvoiceAmount","INVOICEAMOUNT":"InvoiceAmount",
    "INVOICE_ID":    "InvoiceId",    "INVOICEID":    "InvoiceId",
    "BUSINESS_UNIT": "BusinessUnit", "SUPPLIER_ID":  "SupplierId",
    "SUPPLIER_NUMBER":"SupplierNumber","SUPPLIERNUMBER":"SupplierNumber",
    "SUPPLIER_NAME": "Supplier",     "SUPPLIERNAME": "Supplier",
    "VENDOR_ID":     "SupplierId",   "VENDOR_NAME":  "Supplier",
    "ORDER_NUMBER":  "OrderNumber",  "PO_HEADER_ID": "POHeaderId",
    "PERSON_NUMBER": "PersonNumber", "PERSON_ID":    "PersonId",
    "DISPLAY_NAME":  "DisplayName",  "STATUS":       "Status",
    "NAME":          "Supplier",
}

FIELD_RENAMES = {
    "InvoiceId": "Invoice ID", "InvoiceNumber": "Invoice Number",
    "InvoiceAmount": "Amount", "InvoiceDate": "Invoice Date",
    "InvoiceCurrency": "Currency", "PaymentCurrency": "Payment Currency",
    "BusinessUnit": "Business Unit", "Supplier": "Supplier Name",
    "SupplierNumber": "Supplier Number", "SupplierId": "Supplier ID",
    "CreatedBy": "Created By", "CreationDate": "Creation Date",
    "LastUpdatedBy": "Last Updated By", "LastUpdateDate": "Last Updated Date",
    "POHeaderId": "PO Header ID", "OrderNumber": "Order Number",
    "ProcurementBU": "Procurement BU", "Status": "Status",
    "PersonId": "Person ID", "PersonNumber": "Person Number",
    "DisplayName": "Name", "ItemNumber": "Item Number",
    "ItemDescription": "Item Description",
}


def _get_auth():
    return HTTPBasicAuth(FUSION_USERNAME, FUSION_PASSWORD)


def _to_rest_field(col: str) -> str:
    col = col.split(".")[-1].strip()
    return COLUMN_TO_REST.get(col.upper(), col)


# ── SQL → REST query params ───────────────────────────────────────────────────

def _parse_sql_to_rest_params(sql: str) -> dict:
    """Extract ORDER BY + WHERE conditions from SQL → REST API params."""
    params = {}
    q_parts = []

    order_m = re.search(r'ORDER\s+BY\s+([\w.]+)\s*(ASC|DESC)?', sql, re.IGNORECASE)
    if order_m:
        direction = (order_m.group(2) or "DESC").lower()
        params["orderBy"] = f"{_to_rest_field(order_m.group(1))}:{direction}"

    cb_m = re.search(r"(?:CREATED_?BY|CreatedBy)\s*=\s*'([^']+)'", sql, re.IGNORECASE)
    if cb_m:
        q_parts.append(f"CreatedBy='{cb_m.group(1)}'")

    like_ms = re.findall(r"([\w.]+)\s+LIKE\s+'([^']+)'", sql, re.IGNORECASE)
    for raw_col, pattern in like_ms:
        q_parts.append(f"{_to_rest_field(raw_col)} LIKE '{pattern}'")

    eq_ms = re.findall(r"([\w.]+)\s*=\s*'([^']+)'", sql, re.IGNORECASE)
    skip = {"createdby", "created_by"}
    for raw_col, value in eq_ms:
        if raw_col.split(".")[-1].lower() in skip:
            continue
        q_parts.append(f"{_to_rest_field(raw_col)}='{value}'")

    if q_parts:
        params["q"] = " AND ".join(q_parts)

    return params


# ── Python-side filter (fallback when REST q= param is rejected/ignored) ──────

def _sql_like_to_python(pattern: str, value: str) -> bool:
    """Convert SQL LIKE pattern to Python string match."""
    if value is None:
        return False
    v = str(value).upper()
    p = pattern.upper()
    if p.startswith("%") and p.endswith("%"):
        return p[1:-1] in v
    if p.startswith("%"):
        return v.endswith(p[1:])
    if p.endswith("%"):
        return v.startswith(p[:-1])
    return v == p


def _apply_python_filter(data: list, sql: str) -> list:
    """
    Apply WHERE conditions from SQL to already-fetched data rows.
    Handles: col LIKE 'X%', col = 'X', CreatedBy = 'X'.
    Runs after REST fetch so results are always correctly filtered.
    """
    if not data:
        return data

    conditions = []  # list of callables: row → bool

    # Build a lookup: display_col_name → checker
    # We need to match REST/display column names against SQL column refs

    def make_col_matcher(raw_col: str):
        """Return a function that extracts the right key from a row dict."""
        rest_name    = _to_rest_field(raw_col)
        display_name = FIELD_RENAMES.get(rest_name, rest_name)
        # Try display name first, then REST name, then raw
        candidates   = [display_name, rest_name, raw_col.split(".")[-1]]
        def get_val(row):
            for k in candidates:
                if k in row:
                    return row[k]
            # Case-insensitive fallback
            low = {k.lower(): v for k, v in row.items()}
            for k in candidates:
                if k.lower() in low:
                    return low[k.lower()]
            return None
        return get_val

    # LIKE conditions
    like_ms = re.findall(r"([\w.]+)\s+LIKE\s+'([^']+)'", sql, re.IGNORECASE)
    for raw_col, pattern in like_ms:
        getter = make_col_matcher(raw_col)
        conditions.append(lambda row, g=getter, p=pattern: _sql_like_to_python(p, g(row)))

    # CreatedBy = 'X'
    cb_m = re.search(r"(?:CREATED_?BY|CreatedBy)\s*=\s*'([^']+)'", sql, re.IGNORECASE)
    if cb_m:
        user = cb_m.group(1).upper()
        def cb_check(row, u=user):
            v = row.get("Created By") or row.get("CreatedBy") or ""
            return str(v).upper() == u
        conditions.append(cb_check)

    # Other equality conditions (skip CreatedBy, already handled)
    eq_ms = re.findall(r"([\w.]+)\s*=\s*'([^']+)'", sql, re.IGNORECASE)
    skip = {"createdby", "created_by"}
    for raw_col, value in eq_ms:
        if raw_col.split(".")[-1].lower() in skip:
            continue
        getter = make_col_matcher(raw_col)
        conditions.append(lambda row, g=getter, v=value: (
            str(g(row) or "").upper() == v.upper()
        ))

    if not conditions:
        return data

    return [row for row in data if all(c(row) for c in conditions)]


def _apply_python_sort(data: list, sql: str) -> list:
    """Sort data in Python — fallback when REST orderBy param isn't accepted."""
    sql_upper = sql.upper()
    desc = "DESC" in sql_upper or any(
        kw in sql_upper for kw in ["LATEST", "NEWEST", "RECENT"]
    )

    sort_col = None
    order_m  = re.search(r'ORDER\s+BY\s+([\w.]+)', sql, re.IGNORECASE)
    if order_m:
        rest = _to_rest_field(order_m.group(1))
        display = FIELD_RENAMES.get(rest, rest)
        for candidate in [display, rest]:
            if data and candidate in data[0]:
                sort_col = candidate
                break

    if not sort_col and data:
        for candidate in ["Creation Date", "Invoice Date", "CreationDate", "InvoiceDate"]:
            if candidate in data[0]:
                sort_col = candidate
                break

    if sort_col:
        data = sorted(data, key=lambda r: (r.get(sort_col) or ""), reverse=desc)

    return data


# ── Core fetch ────────────────────────────────────────────────────────────────

def _fetch_from_rest(endpoint: str, limit: int = 200, extra_params: dict = None) -> dict:
    """Fetch data from a Fusion REST endpoint. Retries without params if REST rejects them."""
    params = {"limit": limit, "onlyData": "true"}
    if extra_params:
        params.update(extra_params)

    try:
        resp = requests.get(endpoint, params=params, auth=_get_auth(), timeout=30, verify=True)
        # If REST rejected filter params, retry without them
        if resp.status_code in (400, 422) and extra_params:
            return _fetch_from_rest(endpoint, limit=limit, extra_params=None)
        resp.raise_for_status()
        items = resp.json().get("items", [])

        if not items:
            return {"columns": [], "data": [], "source": endpoint, "live": True, "total_fetched": 0}

        raw_cols = [k for k in items[0].keys() if not k.startswith("links")]
        columns  = [FIELD_RENAMES.get(c, c) for c in raw_cols]

        data = []
        for item in items:
            row = {FIELD_RENAMES.get(rc, rc): item.get(rc) for rc in raw_cols}
            data.append(row)

        return {
            "columns": columns, "data": data,
            "source": endpoint, "live": True,
            "total_fetched": len(data),
            "applied_params": extra_params or {},
        }

    except requests.exceptions.HTTPError as e:
        if extra_params and e.response is not None and e.response.status_code in (400, 422):
            return _fetch_from_rest(endpoint, limit=limit, extra_params=None)
        return {"error": f"HTTP Error: {e}", "endpoint": endpoint}
    except Exception as e:
        return {"error": f"Error: {e}", "endpoint": endpoint}


# ── Table extraction ──────────────────────────────────────────────────────────

def _extract_tables_from_sql(sql: str) -> list:
    sql_up = sql.upper()
    return [t for t in TABLE_TO_REST if re.search(rf"\b{re.escape(t)}\b", sql_up)]


def _resolve_tables(sql: str) -> list:
    """Return matched tables from SQL, or infer from keywords."""
    tables = _extract_tables_from_sql(sql)
    if not tables:
        sql_upper = sql.upper()
        for keywords, table, _ in KEYWORD_FALLBACK:
            if any(kw in sql_upper for kw in keywords):
                tables = [table]
                break
    if not tables:
        tables = ["AP_INVOICES_ALL"]
    return tables


# ── Public API ────────────────────────────────────────────────────────────────

def get_table_data(table_name: str, limit: int = 100) -> dict:
    """Fetch live data for a specific named table — used by the table-tab switcher."""
    endpoint = TABLE_TO_REST.get(table_name.upper())
    if not endpoint:
        return {"error": f"Unknown table: {table_name}", "columns": [], "data": []}
    result = _fetch_from_rest(endpoint, limit=limit)
    if "error" in result:
        return {"error": result["error"], "columns": [], "data": []}
    result["matched_table"]  = table_name
    result["rest_endpoint"]  = endpoint
    return result


def execute_query(sql: str, max_rows: int = 100) -> dict:
    """
    Main entry: parse AI SQL → map to REST endpoint → apply WHERE/ORDER BY
    → Python-filter → return live Fusion data + list of all related tables.
    """
    if not FUSION_URL or not FUSION_USERNAME or not FUSION_PASSWORD:
        return {"error": "Fusion credentials missing in .env", "columns": [], "data": []}

    matched_tables = _resolve_tables(sql)
    primary_table  = matched_tables[0]
    endpoint       = TABLE_TO_REST.get(primary_table, f"{FSCM_BASE}/invoices")

    # Fetch more rows so Python filter has enough to work with
    fetch_limit  = max(max_rows * 3, 300)
    rest_params  = _parse_sql_to_rest_params(sql)

    # Fetch with REST params
    result = _fetch_from_rest(endpoint, limit=fetch_limit, extra_params=rest_params or None)

    if "error" in result:
        return {
            "error": result["error"], "columns": [], "data": [],
            "live": False, "matched_table": primary_table,
            "rest_endpoint": endpoint, "related_tables": matched_tables,
        }

    # Apply Python-side WHERE filter (reliable fallback for LIKE, =, etc.)
    filtered = _apply_python_filter(result["data"], sql)

    # Apply Python-side sort (reliable fallback for ORDER BY)
    filtered = _apply_python_sort(filtered, sql)

    # Trim to requested limit
    filtered = filtered[:max_rows]

    result["data"]           = filtered
    result["total_fetched"]  = len(filtered)
    result["matched_table"]  = primary_table
    result["rest_endpoint"]  = endpoint
    result["sql_received"]   = sql
    result["related_tables"] = matched_tables
    return result


# ── Credential helpers ────────────────────────────────────────────────────────

def test_connection() -> dict:
    if not FUSION_URL or not FUSION_USERNAME or not FUSION_PASSWORD:
        return {"connected": False, "message": "Fusion credentials missing.", "url": FUSION_URL}
    try:
        resp = requests.get(f"{FSCM_BASE}/invoices?limit=1", auth=_get_auth(), timeout=15, verify=True)
        if resp.status_code == 200:
            return {
                "connected": True,
                "message": f"Connected. {len(resp.json().get('items',[]))} record(s) returned.",
                "url": FUSION_URL, "username": FUSION_USERNAME,
                "rest_version": FUSION_REST_VER, "http_status": 200,
            }
        return {"connected": False, "message": f"HTTP {resp.status_code}", "url": FUSION_URL, "http_status": resp.status_code}
    except Exception as e:
        return {"connected": False, "message": str(e), "url": FUSION_URL}


def test_connection_with_credentials(url: str, username: str, password: str, verify_ssl: bool = True) -> dict:
    url = url.rstrip("/")
    try:
        resp = requests.get(
            f"{url}/fscmRestApi/resources/{FUSION_REST_VER}/invoices?limit=1",
            auth=HTTPBasicAuth(username, password), timeout=15, verify=verify_ssl
        )
        if resp.status_code == 200:
            return {"connected": True, "message": f"Connected. {len(resp.json().get('items',[]))} record(s).", "url": url, "http_status": 200}
        return {"connected": False, "message": f"HTTP {resp.status_code}", "url": url, "http_status": resp.status_code}
    except Exception as e:
        return {"connected": False, "message": str(e), "url": url}
