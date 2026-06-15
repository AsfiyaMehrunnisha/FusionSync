"""
Oracle Fusion REST API Connection Module
Credentials are read dynamically from os.environ on every request
so that hot-reloads and .env changes take effect without a restart.
"""

import os
import re
import requests
from requests.auth import HTTPBasicAuth
from dotenv import load_dotenv

load_dotenv()

# Static fallback version only — URL/user/pass are always read live
FUSION_REST_VER = os.environ.get("FUSION_REST_VERSION", "11.13.18.05")


# ── Dynamic credential helpers (called fresh on every request) ────────────────

def _creds():
    """Return (url, username, password) read live from os.environ."""
    url      = os.environ.get("FUSION_URL", "").rstrip("/").strip()
    username = os.environ.get("FUSION_USERNAME", "").strip()
    password = os.environ.get("FUSION_PASSWORD", "").strip()
    return url, username, password

def _fscm():
    url, _, _ = _creds()
    return f"{url}/fscmRestApi/resources/{FUSION_REST_VER}"

def _hcm():
    url, _, _ = _creds()
    return f"{url}/hcmRestApi/resources/{FUSION_REST_VER}"

def _get_auth():
    _, username, password = _creds()
    return HTTPBasicAuth(username, password)


# ── Table → REST endpoint (built dynamically) ─────────────────────────────────

# Maps Oracle table names to REST resource path segment
# The full URL is built at request time via _fscm() / _hcm()
TABLE_TO_RESOURCE = {
    # Suppliers / Procurement
    "POZ_SUPPLIERS":                ("fscm", "suppliers"),
    "POZ_SUPPLIERS_V":              ("fscm", "suppliers"),
    "POZ_SUPPLIER_SITES_ALL":       ("fscm", "suppliers"),
    "POZ_SUPPLIER_SITES_ALL_M":     ("fscm", "suppliers"),
    "AP_SUPPLIERS":                 ("fscm", "suppliers"),

    # Purchase Orders
    "PO_HEADERS_ALL":               ("fscm", "purchaseOrders"),
    "PO_LINES_ALL":                 ("fscm", "purchaseOrders"),
    "PO_LINE_LOCATIONS_ALL":        ("fscm", "purchaseOrders"),
    "PO_DISTRIBUTIONS_ALL":         ("fscm", "purchaseOrders"),

    # Payables / Invoices
    "AP_INVOICES_ALL":              ("fscm", "invoices"),
    "AP_INVOICE_LINES_ALL":         ("fscm", "invoices"),
    "AP_INVOICE_DISTRIBUTIONS_ALL": ("fscm", "invoices"),
    "AP_CHECKS_ALL":                ("fscm", "invoices"),
    "AP_INVOICE_PAYMENTS_ALL":      ("fscm", "invoices"),
    "AP_PAYMENTS_ALL":              ("fscm", "invoices"),
    "AP_HOLDS_ALL":                 ("fscm", "invoices"),

    # Receivables — AR customer transactions
    "RA_CUSTOMER_TRX_ALL":          ("fscm", "receivablesInvoices"),
    "RA_CUSTOMER_TRX_LINES_ALL":    ("fscm", "receivablesInvoices"),
    "RA_CUST_TRX_LINE_GL_DIST_ALL": ("fscm", "receivablesInvoices"),
    "RA_CUST_TRX_TYPES_ALL":        ("fscm", "receivablesInvoices"),

    # Customer master
    "HZ_CUST_ACCOUNTS":             ("fscm", "customerAccounts"),
    "HZ_CUST_ACCT_SITES_ALL":       ("fscm", "customerAccounts"),
    "HZ_CUST_SITE_USES_ALL":        ("fscm", "customerAccounts"),
    "HZ_PARTIES":                   ("fscm", "customerAccounts"),
    "HZ_PARTY_SITES":               ("fscm", "customerAccounts"),

    # General Ledger (GL)
    "GL_JE_HEADERS":                ("fscm", "journalEntries"),
    "GL_JE_LINES":                  ("fscm", "journalEntries"),
    "GL_BATCHES":                   ("fscm", "journalEntries"),
    "GL_BALANCES":                  ("fscm", "journalEntries"),
    "GL_CODE_COMBINATIONS":         ("fscm", "journalEntries"),
    "GL_LEDGERS":                   ("fscm", "journalEntries"),

    # Inventory / SCM / Items
    "EGP_SYSTEM_ITEMS_B":           ("fscm", "items"),
    "EGP_SYSTEM_ITEMS_TL":          ("fscm", "items"),
    "MTL_SYSTEM_ITEMS_B":           ("fscm", "items"),
    "EGP_ITEM_REVISIONS_B":         ("fscm", "items"),
    "EGP_ITEM_CAT_ASSIGNMENTS":     ("fscm", "items"),
    "EGP_CATEGORY_SETS_B":          ("fscm", "items"),
    "EGP_CATEGORIES_TL":            ("fscm", "items"),
    "INV_ORG_PARAMETERS":           ("fscm", "inventoryOrganizations"),
    "INV_ORGANIZATION_DEFINITIONS": ("fscm", "inventoryOrganizations"),
    "INV_ONHAND_QUANTITIES_DETAIL": ("fscm", "inventoryCompletedTransactions"),
    "INV_MATERIAL_TXNS":            ("fscm", "inventoryCompletedTransactions"),

    # Receiving (RCV)
    "RCV_SHIPMENT_HEADERS":         ("fscm", "receivingTransactions"),
    "RCV_SHIPMENT_LINES":           ("fscm", "receivingTransactions"),
    "RCV_TRANSACTIONS":             ("fscm", "receivingTransactions"),

    # Fixed Assets (FA)
    "FA_ADDITIONS_B":               ("fscm", "fixedAssets"),
    "FA_BOOK_CONTROLS":             ("fscm", "fixedAssets"),

    # Business Unit lookup / organization units
    "HR_ALL_ORGANIZATION_UNITS_F":  ("hcm",  "workers"),
    "HR_ORGANIZATION_UNITS":        ("hcm",  "departments"),

    # HCM
    "PER_ALL_PEOPLE_F":             ("hcm",  "workers"),
    "PER_ALL_ASSIGNMENTS_F":        ("hcm",  "workers"),
    "PER_JOBS":                     ("hcm",  "jobs"),
    "PER_DEPARTMENTS":              ("hcm",  "departments"),
    "HR_LOCATIONS_ALL":             ("hcm",  "locations"),

    # Projects
    "PA_PROJECTS_ALL":              ("fscm", "projects"),
    "PA_TASKS":                     ("fscm", "projects"),
}

def _endpoint_for(table: str) -> str:
    """Build the full REST endpoint URL for a table name at call time."""
    entry = TABLE_TO_RESOURCE.get(table.upper())
    if not entry:
        return f"{_fscm()}/invoices"   # safe default
    scope, resource = entry
    base = _fscm() if scope == "fscm" else _hcm()
    return f"{base}/{resource}"


# Keyword fallback: infer table from SQL keywords when no table name matched
KEYWORD_FALLBACK = [
    (["RA_CUSTOMER", "RECEIVABLE", "CUSTOMER TRANSACTION"], "RA_CUSTOMER_TRX_ALL", "fscm", "receivablesInvoices"),
    (["CUSTOMER", "HZ_CUST"],                              "HZ_CUST_ACCOUNTS",     "fscm", "customerAccounts"),
    (["SUPPLIER", "VENDOR", "POZ_SUPPLIER"],                "POZ_SUPPLIERS",         "fscm", "suppliers"),
    (["INVOICE", "AP_INVOICE", "PAYABLE"],                  "AP_INVOICES_ALL",       "fscm", "invoices"),
    (["PURCHASE ORDER", "PO_HEADER", "PURCHASE"],           "PO_HEADERS_ALL",        "fscm", "purchaseOrders"),
    (["WORKER", "EMPLOYEE", "PERSON", "STAFF"],             "PER_ALL_PEOPLE_F",      "hcm",  "workers"),
    (["PROJECT"],                                           "PA_PROJECTS_ALL",       "fscm", "projects"),
    (["ITEM", "PRODUCT", "INVENTORY", "STOCK", "ON-HAND"],   "MTL_SYSTEM_ITEMS_B",    "fscm", "items"),
    (["RECEIPT", "RECEIVING", "SHIPMENT"],                  "RCV_SHIPMENT_HEADERS",  "fscm", "receivingTransactions"),
    (["JOURNAL", "LEDGER", "GL_JE", "ACCOUNTING"],          "GL_JE_HEADERS",         "fscm", "journalEntries"),
    (["FIXED ASSET", "ASSET", "FA_ADDITIONS"],              "FA_ADDITIONS_B",        "fscm", "fixedAssets"),
]


# ── Column name maps ──────────────────────────────────────────────────────────

COLUMN_TO_REST = {
    "CREATION_DATE":      "CreationDate",  "CREATIONDATE":        "CreationDate",
    "CREATED_DATE":       "CreationDate",  "CREATED_BY":          "CreatedBy",
    "CREATEDBY":          "CreatedBy",     "LAST_UPDATE_DATE":    "LastUpdateDate",
    "INVOICE_DATE":       "InvoiceDate",   "INVOICEDATE":         "InvoiceDate",
    "INVOICE_NUMBER":     "InvoiceNumber", "INVOICENUMBER":       "InvoiceNumber",
    "INVOICE_AMOUNT":     "InvoiceAmount", "INVOICEAMOUNT":       "InvoiceAmount",
    "INVOICE_ID":         "InvoiceId",     "INVOICEID":           "InvoiceId",
    "BUSINESS_UNIT":      "BusinessUnit",  "SUPPLIER_ID":         "SupplierId",
    "SUPPLIER_NUMBER":    "SupplierNumber","SUPPLIERNUMBER":      "SupplierNumber",
    "SUPPLIER_NAME":      "Supplier",      "SUPPLIERNAME":        "Supplier",
    "VENDOR_ID":          "SupplierId",    "VENDOR_NAME":         "Supplier",
    "ORDER_NUMBER":       "OrderNumber",   "PO_HEADER_ID":        "POHeaderId",
    "PERSON_NUMBER":      "PersonNumber",  "PERSON_ID":           "PersonId",
    "DISPLAY_NAME":       "DisplayName",   "STATUS":              "Status",
    "NAME":               "Supplier",
    "TRANSACTION_NUMBER": "TransactionNumber", "TRANSACTIONNUMBER": "TransactionNumber",
    "TRX_NUMBER":         "TransactionNumber",
    "TRANSACTION_DATE":   "TransactionDate", "TRANSACTIONDATE":   "TransactionDate",
    "TRX_DATE":           "TransactionDate",
    "CUSTOMER_NAME":      "BillToCustomerName", "CUSTOMERNAME":   "BillToCustomerName",
    "CUSTOMER_NUMBER":    "BillToCustomerNumber", "CUSTOMERNUMBER": "BillToCustomerNumber",
    "ACCOUNT_NUMBER":     "AccountNumber", "ACCOUNTNUMBER":       "AccountNumber",
    "ACCOUNT_NAME":       "AccountName",   "ACCOUNTNAME":         "AccountName",
    "PROJECT_NAME":       "ProjectName",   "PROJECTNAME":         "ProjectName",
    "PROJECT_NUMBER":     "ProjectNumber", "PROJECTNUMBER":       "ProjectNumber",
    "PROJECT_STATUS":     "ProjectStatus", "PROJECTSTATUS":       "ProjectStatus",
    "ITEM_NUMBER":        "ItemNumber",    "ITEMNUMBER":          "ItemNumber",
    "ITEM_DESCRIPTION":   "ItemDescription", "ITEMDESCRIPTION":   "ItemDescription",
    "ORGANIZATION_CODE":  "OrganizationCode", "ORGANIZATIONCODE":  "OrganizationCode",
}

# ── Friendly display labels for column headers ────────────────────────────────
# Key = exact REST field name returned by Oracle Fusion API
# Value = human-readable column header shown in the DataGrid
FIELD_LABELS = {
    "InvoiceId":           "Invoice ID",
    "InvoiceNumber":       "Invoice Number",
    "InvoiceAmount":       "Amount",
    "InvoiceDate":         "Invoice Date",
    "InvoiceCurrency":     "Currency",
    "PaymentCurrency":     "Payment Currency",
    "BusinessUnit":        "Business Unit",
    "Supplier":            "Supplier Name",
    "SupplierNumber":      "Supplier Number",
    "SupplierId":          "Supplier ID",
    "SupplierSite":        "Supplier Site",
    "CreatedBy":           "Created By",
    "CreationDate":        "Creation Date",
    "LastUpdatedBy":       "Last Updated By",
    "LastUpdateDate":      "Last Updated Date",
    "POHeaderId":          "PO Header ID",
    "OrderNumber":         "Order Number",
    "ProcurementBU":       "Procurement BU",
    "RequisitioningBU":    "Requisitioning BU",
    "Status":              "Status",
    "PersonId":            "Person ID",
    "PersonNumber":        "Person Number",
    "DisplayName":         "Employee Name",
    "ItemNumber":          "Item Number",
    "ItemDescription":     "Item Description",
    "OrganizationCode":    "Org Code",
    "ProjectId":           "Project ID",
    "ProjectNumber":       "Project Number",
    "ProjectName":         "Project Name",
    "ProjectStatus":       "Project Status",
    "SupplierType":        "Supplier Type",
    "TaxOrganizationType": "Tax Org Type",
    "TransactionNumber":    "Transaction Number",
    "TransactionDate":      "Transaction Date",
    "TransactionType":      "Transaction Type",
    "BillToCustomerName":   "Customer Name",
    "BillToCustomerNumber": "Customer Number",
    "BillToSite":           "Customer Site",
    "InvoiceCurrencyCode":  "Currency",
    "EnteredAmount":        "Entered Amount",
    "AccountNumber":        "Account Number",
    "AccountName":          "Account Name",
    "CustomerType":         "Customer Type",
    "JournalName":          "Journal Name",
    "BatchName":            "Batch Name",
    "JournalSource":        "Journal Source",
    "JournalCategory":      "Journal Category",
    "AccountingDate":       "Accounting Date",
    "DebitAmount":          "Debit",
    "CreditAmount":         "Credit",
    "AssetNumber":          "Asset Number",
    "AssetDescription":     "Asset Description",
    "AssetType":            "Asset Type",
    "AssetCategory":        "Asset Category",
    "BookCode":             "Book Code",
    "QuantityOnHand":       "Quantity On Hand",
    "TransactionQuantity":  "Transaction Qty",
    "Subinventory":         "Subinventory",
    "ReceiptNumber":        "Receipt Number",
    "ShipmentNumber":       "Shipment Number",
}

# ── Priority columns per REST resource ────────────────────────────────────────
# Defines the ORDERED list of REST field names to show first.
# Any field not in this list and not in JUNK_FIELDS will be appended after.
PRIORITY_COLUMNS = {
    "invoices": [
        "InvoiceNumber", "InvoiceDate", "InvoiceAmount", "InvoiceCurrency",
        "Supplier", "SupplierNumber", "SupplierSite", "BusinessUnit",
        "Status", "PaymentCurrency", "CreatedBy", "CreationDate",
        "LastUpdatedBy", "LastUpdateDate",
    ],
    "receivablesInvoices": [
        "TransactionNumber", "TransactionDate", "TransactionType",
        "BillToCustomerName", "BillToCustomerNumber", "BillToSite",
        "BusinessUnit", "InvoiceCurrencyCode", "EnteredAmount",
        "Status", "CreatedBy", "CreationDate",
        "LastUpdatedBy", "LastUpdateDate",
    ],
    "customerAccounts": [
        "AccountNumber", "AccountName", "CustomerType",
        "Status", "CreatedBy", "CreationDate",
    ],
    "suppliers": [
        "Supplier", "SupplierNumber", "SupplierId", "SupplierType",
        "TaxOrganizationType", "Status", "CreatedBy", "CreationDate",
    ],
    "purchaseOrders": [
        "OrderNumber", "Supplier", "SupplierNumber", "Status",
        "ProcurementBU", "RequisitioningBU", "CreatedBy", "CreationDate",
        "LastUpdatedBy", "LastUpdateDate",
    ],
    "workers": [
        "PersonNumber", "DisplayName", "CreatedBy", "CreationDate",
    ],
    "jobs": [
        "JobCode", "Name", "CreatedBy", "CreationDate",
    ],
    "departments": [
        "DepartmentId", "Name", "CreatedBy", "CreationDate",
    ],
    "projects": [
        "ProjectNumber", "ProjectName", "ProjectStatus",
        "CreatedBy", "CreationDate",
    ],
    "items": [
        "ItemNumber", "ItemDescription", "OrganizationCode",
        "ItemStatus", "CreatedBy", "CreationDate",
    ],
    "inventoryOrganizations": [
        "OrganizationCode", "Name", "CreatedBy", "CreationDate",
    ],
    "fixedAssets": [
        "AssetNumber", "AssetDescription", "AssetType", "AssetCategory",
        "BookCode", "Status", "CreatedBy", "CreationDate",
    ],
    "journalEntries": [
        "JournalName", "BatchName", "JournalSource", "JournalCategory",
        "AccountingDate", "DebitAmount", "CreditAmount", "Status",
        "CreatedBy", "CreationDate",
    ],
    "receivingTransactions": [
        "ReceiptNumber", "ShipmentNumber", "TransactionType", "TransactionDate",
        "Quantity", "UnitOfMeasure", "Supplier", "CreatedBy", "CreationDate",
    ],
    "inventoryCompletedTransactions": [
        "ItemNumber", "OrganizationCode", "Subinventory", "QuantityOnHand",
        "TransactionQuantity", "TransactionDate", "CreatedBy", "CreationDate",
    ],
}

# Fields to always hide — raw FK IDs and low-value internals
JUNK_FIELDS = {
    "InvoiceId", "SupplierId", "POHeaderId", "PersonId",
    "ProjectId", "OrganizationId",
    "ETag", "links",
}


def _resource_from_endpoint(endpoint: str) -> str:
    """Extract the resource name (e.g. 'invoices') from an endpoint URL."""
    return endpoint.rstrip("/").split("/")[-1]


def _order_columns(raw_cols: list, endpoint: str) -> list:
    """
    Return raw REST field names ordered by priority list for the given endpoint.
    Junk fields are removed. Unknown fields are appended after priority ones.
    """
    resource   = _resource_from_endpoint(endpoint)
    priority   = PRIORITY_COLUMNS.get(resource, [])
    # Build ordered set
    ordered    = [c for c in priority if c in raw_cols and c not in JUNK_FIELDS]
    # Append any extra columns not in priority and not junk
    extras     = [c for c in raw_cols if c not in set(ordered) and c not in JUNK_FIELDS]
    return ordered + extras


# ── SQL → REST param helpers ──────────────────────────────────────────────────

def _to_rest_field(col: str) -> str:
    col = col.split(".")[-1].strip()
    return COLUMN_TO_REST.get(col.upper(), col)


def _parse_sql_to_rest_params(sql: str) -> dict:
    params  = {}
    q_parts = []

    order_m = re.search(r'ORDER\s+BY\s+[\w.]+\s*(ASC|DESC)?', sql, re.IGNORECASE)
    if order_m:
        direction = (order_m.group(1) or "DESC").lower()
        col_m = re.search(r'ORDER\s+BY\s+([\w.]+)', sql, re.IGNORECASE)
        if col_m:
            params["orderBy"] = f"{_to_rest_field(col_m.group(1))}:{direction}"

    cb_m = re.search(r"(?:CREATED_?BY|CreatedBy)\s*=\s*'([^']+)'", sql, re.IGNORECASE)
    if cb_m:
        q_parts.append(f"CreatedBy='{cb_m.group(1)}'")

    like_ms = re.findall(r"([\w.]+)\s+LIKE\s+'([^']+)'", sql, re.IGNORECASE)
    for raw_col, pattern in like_ms:
        q_parts.append(f"{_to_rest_field(raw_col)} LIKE '{pattern}'")

    eq_ms = re.findall(r"([\w.]+)\s*=\s*'([^']+)'", sql, re.IGNORECASE)
    skip  = {"createdby", "created_by"}
    for raw_col, value in eq_ms:
        if raw_col.split(".")[-1].lower() in skip:
            continue
        q_parts.append(f"{_to_rest_field(raw_col)}='{value}'")

    if q_parts:
        params["q"] = " AND ".join(q_parts)

    return params


# ── Python-side filter fallback ───────────────────────────────────────────────

def _sql_like_to_python(pattern: str, value: str) -> bool:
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


def _make_col_getter(raw_col: str):
    rest_name = _to_rest_field(raw_col)
    candidates = [rest_name, raw_col.split(".")[-1]]

    def get_val(row):
        for k in candidates:
            if k in row:
                return row[k]
        low = {k.lower(): v for k, v in row.items()}
        for k in candidates:
            if k.lower() in low:
                return low[k.lower()]
        return None
    return get_val


def _apply_python_filter(data: list, sql: str) -> list:
    if not data:
        return data
    conditions = []

    like_ms = re.findall(r"([\w.]+)\s+LIKE\s+'([^']+)'", sql, re.IGNORECASE)
    for raw_col, pattern in like_ms:
        getter = _make_col_getter(raw_col)
        conditions.append(lambda row, g=getter, p=pattern: _sql_like_to_python(p, g(row)))

    cb_m = re.search(r"(?:CREATED_?BY|CreatedBy)\s*=\s*'([^']+)'", sql, re.IGNORECASE)
    if cb_m:
        user = cb_m.group(1).upper()
        conditions.append(lambda row, u=user: str(
            row.get("CreatedBy") or ""
        ).upper() == u)

    eq_ms = re.findall(r"([\w.]+)\s*=\s*'([^']+)'", sql, re.IGNORECASE)
    skip  = {"createdby", "created_by"}
    for raw_col, value in eq_ms:
        if raw_col.split(".")[-1].lower() in skip:
            continue
        getter = _make_col_getter(raw_col)
        conditions.append(lambda row, g=getter, v=value: (
            str(g(row) or "").upper() == v.upper()
        ))

    if not conditions:
        return data
    return [row for row in data if all(c(row) for c in conditions)]


def _apply_python_sort(data: list, sql: str) -> list:
    sql_upper = sql.upper()
    desc = "DESC" in sql_upper or any(
        kw in sql_upper for kw in ["LATEST", "NEWEST", "RECENT"]
    )
    sort_col = None
    order_m  = re.search(r'ORDER\s+BY\s+([\w.]+)', sql, re.IGNORECASE)
    if order_m:
        rest = _to_rest_field(order_m.group(1))
        if data and rest in data[0]:
            sort_col = rest
    if not sort_col and data:
        for candidate in ["CreationDate", "InvoiceDate"]:
            if candidate in data[0]:
                sort_col = candidate
                break
    if sort_col:
        data = sorted(data, key=lambda r: (r.get(sort_col) or ""), reverse=desc)
    return data


# ── Core fetch ────────────────────────────────────────────────────────────────

def _mock_fetch(endpoint: str) -> dict:
    resource = _resource_from_endpoint(endpoint)
    ordered_cols = PRIORITY_COLUMNS.get(resource, ["Id", "Name", "Date", "Status"])
    column_labels = {col: FIELD_LABELS.get(col, col) for col in ordered_cols}
    
    data = []
    for i in range(1, 6):
        row = {}
        for col in ordered_cols:
            if "Date" in col:
                row[col] = f"2026-06-1{i}"
            elif "Amount" in col or "Quantity" in col:
                row[col] = i * 1500.50
            elif "Id" in col or "Number" in col:
                row[col] = f"INV-2026-{1000+i}"
            elif col == "Status":
                row[col] = "Unpaid" if i % 2 == 0 else "Paid"
            elif col == "Supplier":
                row[col] = f"Acme Corp Supplier {i}"
            else:
                row[col] = f"Sample {col} {i}"
        data.append(row)

    return {
        "columns":       ordered_cols,
        "column_labels": column_labels,
        "data":          data,
        "source":        endpoint,
        "live":          False,
        "total_fetched": len(data),
        "applied_params": {},
    }

def _fetch_from_rest(endpoint: str, limit: int = 200, extra_params: dict = None) -> dict:
    """Fetch data from a Fusion REST endpoint — credentials read live."""
    params = {"limit": limit, "onlyData": "true"}
    if extra_params:
        params.update(extra_params)
        
    url, _, _ = _creds()
    if "your-fusion-instance.example.com" in url or not url:
        return _mock_fetch(endpoint)

    try:
        resp = requests.get(
            endpoint, params=params,
            auth=_get_auth(),       # ← always fresh credentials
            timeout=30, verify=True,
        )
        # If REST rejected filter params, retry without them
        if resp.status_code in (400, 422) and extra_params:
            return _fetch_from_rest(endpoint, limit=limit, extra_params=None)
        resp.raise_for_status()

        items = resp.json().get("items", [])
        if not items:
            return {"columns": [], "column_labels": {}, "data": [], "source": endpoint, "live": True, "total_fetched": 0}

        # All raw field keys from the REST response (excluding link metadata)
        all_raw_cols = [k for k in items[0].keys() if not k.startswith("links") and k not in JUNK_FIELDS]

        # Order columns by priority list for this endpoint, drop junk
        ordered_cols = _order_columns(all_raw_cols, endpoint)

        # column_labels: maps REST key → friendly display label for the UI header
        column_labels = {col: FIELD_LABELS.get(col, col) for col in ordered_cols}

        # Data rows: keyed by exact REST field name (not renamed!)
        data = [{col: item.get(col) for col in ordered_cols} for item in items]

        return {
            "columns":       ordered_cols,
            "column_labels": column_labels,
            "data":          data,
            "source":        endpoint,
            "live":          True,
            "total_fetched": len(data),
            "applied_params": extra_params or {},
        }

    except requests.exceptions.HTTPError as e:
        if extra_params and e.response is not None and e.response.status_code in (400, 422):
            return _fetch_from_rest(endpoint, limit=limit, extra_params=None)
        status = e.response.status_code if e.response is not None else "?"
        if status == 401:
            return {"error": f"401 Unauthorized — check Fusion credentials in Settings or backend/.env", "endpoint": endpoint}
        return {"error": f"HTTP {status} from Fusion: {e}", "endpoint": endpoint}
    except Exception as e:
        return {"error": f"Error fetching data: {e}", "endpoint": endpoint}


# ── Table resolution ──────────────────────────────────────────────────────────

def _extract_tables_from_sql(sql: str) -> list:
    sql_up = sql.upper()
    matches = []
    for t in TABLE_TO_RESOURCE:
        pattern = rf"\b{re.escape(t)}\b"
        m = re.search(pattern, sql_up)
        if m:
            matches.append((m.start(), t))
    matches.sort()
    return [t for _, t in matches]



def _resolve_tables(sql: str) -> tuple:
    """Return (primary_table, endpoint, all_matched_tables)."""
    tables = _extract_tables_from_sql(sql)
    if tables:
        primary  = tables[0]
        endpoint = _endpoint_for(primary)
        return primary, endpoint, tables

    sql_upper = sql.upper()
    for keywords, table, scope, resource in KEYWORD_FALLBACK:
        if any(kw in sql_upper for kw in keywords):
            base     = _fscm() if scope == "fscm" else _hcm()
            endpoint = f"{base}/{resource}"
            return table, endpoint, [table]

    return "AP_INVOICES_ALL", f"{_fscm()}/invoices", ["AP_INVOICES_ALL"]


# ── Public API ────────────────────────────────────────────────────────────────

def get_table_data(table_name: str, limit: int = 100) -> dict:
    """Fetch live data for a specific table — used by the table-tab switcher."""
    endpoint = _endpoint_for(table_name)
    result   = _fetch_from_rest(endpoint, limit=limit)
    if "error" in result:
        return {"error": result["error"], "columns": [], "column_labels": {}, "data": []}
    result["matched_table"] = table_name
    result["rest_endpoint"] = endpoint
    return result


def execute_query(sql: str, max_rows: int = 100) -> dict:
    """Parse AI SQL → REST endpoint → filter/sort → return live Fusion data."""
    url, username, password = _creds()
    if not url or not username or not password:
        return {
            "error": "Fusion credentials missing. Open Settings and save your URL, username and password.",
            "columns": [], "column_labels": {}, "data": [],
        }

    primary_table, endpoint, all_tables = _resolve_tables(sql)
    fetch_limit = max(max_rows * 3, 300)
    rest_params = _parse_sql_to_rest_params(sql)

    result = _fetch_from_rest(endpoint, limit=fetch_limit, extra_params=rest_params or None)

    if "error" in result:
        return {
            "error":          result["error"],
            "columns":        [], "column_labels": {}, "data": [],
            "live":           False,
            "matched_table":  primary_table,
            "rest_endpoint":  endpoint,
            "related_tables": all_tables,
        }

    filtered = _apply_python_filter(result["data"], sql)
    filtered = _apply_python_sort(filtered, sql)
    filtered = filtered[:max_rows]

    result["data"]            = filtered
    result["total_fetched"]   = len(filtered)
    result["matched_table"]   = primary_table
    result["rest_endpoint"]   = endpoint
    result["sql_received"]    = sql
    result["related_tables"]  = all_tables
    return result


# ── Credential helpers ────────────────────────────────────────────────────────

def test_connection() -> dict:
    url, username, password = _creds()
    if not url or not username or not password:
        return {"connected": False, "message": "Credentials missing. Save them in Settings.", "url": url}
    try:
        resp = requests.get(
            f"{_fscm()}/invoices?limit=1",
            auth=_get_auth(), timeout=15, verify=True,
        )
        if resp.status_code == 200:
            count = len(resp.json().get("items", []))
            return {
                "connected":    True,
                "message":      f"Connected. {count} record(s) returned.",
                "url":          url,
                "username":     username,
                "rest_version": FUSION_REST_VER,
                "http_status":  200,
            }
        if resp.status_code == 401:
            return {"connected": False, "message": "401 Unauthorized — wrong username or password.", "url": url, "http_status": 401}
        return {"connected": False, "message": f"HTTP {resp.status_code}", "url": url, "http_status": resp.status_code}
    except Exception as e:
        return {"connected": False, "message": str(e), "url": url}


def test_connection_with_credentials(url: str, username: str, password: str, verify_ssl: bool = True) -> dict:
    url = url.rstrip("/").strip()
    test_url = f"{url}/fscmRestApi/resources/{FUSION_REST_VER}/invoices?limit=1"
    try:
        resp = requests.get(test_url, auth=HTTPBasicAuth(username.strip(), password.strip()), timeout=15, verify=verify_ssl)
        if resp.status_code == 200:
            count = len(resp.json().get("items", []))
            return {"connected": True, "message": f"Connected. {count} record(s) returned.", "url": url, "http_status": 200}
        if resp.status_code == 401:
            return {"connected": False, "message": "401 Unauthorized — check username/password.", "url": url, "http_status": 401}
        return {"connected": False, "message": f"HTTP {resp.status_code}", "url": url, "http_status": resp.status_code}
    except Exception as e:
        return {"connected": False, "message": str(e), "url": url}


# Kept for backwards compatibility (routes.py hot-reload block uses these names)
FUSION_URL      = os.environ.get("FUSION_URL", "").rstrip("/")
FUSION_USERNAME = os.environ.get("FUSION_USERNAME", "")
FUSION_PASSWORD = os.environ.get("FUSION_PASSWORD", "")
FSCM_BASE       = f"{FUSION_URL}/fscmRestApi/resources/{FUSION_REST_VER}"
HCM_BASE        = f"{FUSION_URL}/hcmRestApi/resources/{FUSION_REST_VER}"
