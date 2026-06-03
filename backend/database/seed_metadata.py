"""
Seed the fusion_metadata.db with real Oracle Fusion table metadata.
Run once: python database/seed_metadata.py
"""
import sqlite3, os

# The metadata repository reads from the root-level database/ folder
DB_PATH = os.path.join(os.path.dirname(__file__), '..', '..', 'database', 'fusion_metadata.db')

SCHEMA = """
CREATE TABLE IF NOT EXISTS fusion_tables (
    table_name   TEXT PRIMARY KEY,
    module       TEXT,
    description  TEXT
);

CREATE TABLE IF NOT EXISTS fusion_columns (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    table_name   TEXT,
    column_name  TEXT,
    datatype     TEXT,
    meaning      TEXT
);

CREATE TABLE IF NOT EXISTS fusion_relationships (
    id             INTEGER PRIMARY KEY AUTOINCREMENT,
    parent_table   TEXT,
    child_table    TEXT,
    join_condition TEXT
);

CREATE TABLE IF NOT EXISTS business_synonyms (
    id             INTEGER PRIMARY KEY AUTOINCREMENT,
    business_term  TEXT,
    sql_condition  TEXT,
    module         TEXT
);
"""

TABLES = [
    # Suppliers / Procurement
    ("POZ_SUPPLIERS",           "Procurement",   "Master supplier/vendor records including name, number, status, and tax information"),
    ("POZ_SUPPLIERS_V",         "Procurement",   "View on POZ_SUPPLIERS with additional lookup descriptions for supplier type and status"),
    ("POZ_SUPPLIER_SITES_ALL_M","Procurement",   "Supplier site addresses and contact information per business unit"),
    # Purchase Orders
    ("PO_HEADERS_ALL",          "Purchasing",    "Purchase order headers with order number, status, supplier, and business unit"),
    ("PO_LINES_ALL",            "Purchasing",    "Purchase order line items with item, quantity, and unit price"),
    ("PO_LINE_LOCATIONS_ALL",   "Purchasing",    "Purchase order shipment schedules and delivery information"),
    ("PO_DISTRIBUTIONS_ALL",    "Purchasing",    "Purchase order accounting distributions and charge accounts"),
    # Payables / AP
    ("AP_INVOICES_ALL",         "Payables",      "Supplier invoices with invoice number, amount, date, currency, and status"),
    ("AP_INVOICE_LINES_ALL",    "Payables",      "Supplier invoice line details with amount, description, and tax"),
    ("AP_PAYMENTS_ALL",         "Payables",      "Payments made against supplier invoices"),
    # Receivables / AR
    ("RA_CUSTOMER_TRX_ALL",     "Receivables",   "Customer invoices and credit memos"),
    ("HZ_CUST_ACCOUNTS",        "Receivables",   "Customer account records linked to parties"),
    ("HZ_PARTIES",              "Receivables",   "Party master for customers, suppliers, and contacts"),
    # HCM
    ("PER_ALL_PEOPLE_F",        "HCM",           "Employee and worker personal information (name, person number, dates)"),
    ("PER_ALL_ASSIGNMENTS_F",   "HCM",           "Employee job assignments including job, department, and grade"),
    ("PER_JOBS",                "HCM",           "Job definitions used in HCM assignments"),
    ("PER_DEPARTMENTS",         "HCM",           "Department hierarchy and organization units"),
    ("HR_LOCATIONS_ALL",        "HCM",           "Physical work location addresses"),
    # General Ledger
    ("GL_LEDGERS",              "GeneralLedger", "Ledger definitions with currency and accounting calendar"),
    ("GL_JE_HEADERS",           "GeneralLedger", "Journal entry headers with category, source, and period"),
    ("GL_JE_LINES",             "GeneralLedger", "Journal entry lines with debit/credit amounts and accounts"),
    # Projects
    ("PA_PROJECTS_ALL",         "Projects",      "Project definitions with name, number, type, and status"),
    ("PA_TASKS",                "Projects",      "Work breakdown structure tasks under a project"),
    # Inventory / SCM
    ("MTL_SYSTEM_ITEMS_B",      "Inventory",     "Item master with item number, description, and organization"),
    ("INV_ORGANIZATION_DEFINITIONS", "Inventory","Inventory organization definitions"),
]

# Real columns sourced from live Fusion REST API responses
COLUMNS = [
    # POZ_SUPPLIERS
    ("POZ_SUPPLIERS",   "SupplierId",           "NUMBER",   "Internal supplier identifier"),
    ("POZ_SUPPLIERS",   "Supplier",             "VARCHAR2",  "Supplier name"),
    ("POZ_SUPPLIERS",   "SupplierNumber",       "VARCHAR2",  "Supplier number (user-visible key)"),
    ("POZ_SUPPLIERS",   "AlternateName",        "VARCHAR2",  "Alternate supplier name"),
    ("POZ_SUPPLIERS",   "SupplierType",         "VARCHAR2",  "Type of supplier (Corporation, Individual, etc.)"),
    ("POZ_SUPPLIERS",   "Status",               "VARCHAR2",  "Active or Inactive"),
    ("POZ_SUPPLIERS",   "InactiveDate",         "DATE",      "Date supplier became inactive"),
    ("POZ_SUPPLIERS",   "TaxOrganizationType",  "VARCHAR2",  "Tax classification"),
    ("POZ_SUPPLIERS",   "BusinessRelationship", "VARCHAR2",  "Business relationship type"),
    # POZ_SUPPLIERS_V (same columns, view)
    ("POZ_SUPPLIERS_V", "SupplierId",           "NUMBER",   "Internal supplier identifier"),
    ("POZ_SUPPLIERS_V", "Supplier",             "VARCHAR2",  "Supplier name"),
    ("POZ_SUPPLIERS_V", "SupplierNumber",       "VARCHAR2",  "Supplier number"),
    ("POZ_SUPPLIERS_V", "SupplierType",         "VARCHAR2",  "Type of supplier"),
    ("POZ_SUPPLIERS_V", "Status",               "VARCHAR2",  "Active or Inactive"),
    # PO_HEADERS_ALL
    ("PO_HEADERS_ALL",  "POHeaderId",           "NUMBER",   "Internal PO header identifier"),
    ("PO_HEADERS_ALL",  "OrderNumber",          "VARCHAR2", "Purchase order number"),
    ("PO_HEADERS_ALL",  "Status",               "VARCHAR2", "PO status (Open, Closed, Cancelled)"),
    ("PO_HEADERS_ALL",  "SoldToLegalEntity",    "VARCHAR2", "Legal entity"),
    ("PO_HEADERS_ALL",  "ProcurementBU",        "VARCHAR2", "Procurement business unit"),
    ("PO_HEADERS_ALL",  "Supplier",             "VARCHAR2", "Supplier name"),
    ("PO_HEADERS_ALL",  "SupplierNumber",       "VARCHAR2", "Supplier number"),
    ("PO_HEADERS_ALL",  "BuyerEmail",           "VARCHAR2", "Buyer email address"),
    ("PO_HEADERS_ALL",  "TotalAmount",          "NUMBER",   "Total PO amount"),
    ("PO_HEADERS_ALL",  "Currency",             "VARCHAR2", "Currency code"),
    # AP_INVOICES_ALL
    ("AP_INVOICES_ALL", "InvoiceId",            "NUMBER",   "Internal invoice identifier"),
    ("AP_INVOICES_ALL", "InvoiceNumber",        "VARCHAR2", "Invoice number"),
    ("AP_INVOICES_ALL", "InvoiceAmount",        "NUMBER",   "Invoice total amount"),
    ("AP_INVOICES_ALL", "InvoiceDate",          "DATE",     "Invoice date"),
    ("AP_INVOICES_ALL", "InvoiceCurrency",      "VARCHAR2", "Invoice currency code"),
    ("AP_INVOICES_ALL", "Supplier",             "VARCHAR2", "Supplier name"),
    ("AP_INVOICES_ALL", "SupplierNumber",       "VARCHAR2", "Supplier number"),
    ("AP_INVOICES_ALL", "BusinessUnit",         "VARCHAR2", "Business unit"),
    ("AP_INVOICES_ALL", "Status",               "VARCHAR2", "Invoice approval status"),
    # PER_ALL_PEOPLE_F
    ("PER_ALL_PEOPLE_F","PersonId",             "NUMBER",   "Internal person identifier"),
    ("PER_ALL_PEOPLE_F","PersonNumber",         "VARCHAR2", "Employee number"),
    ("PER_ALL_PEOPLE_F","DisplayName",          "VARCHAR2", "Full display name"),
    ("PER_ALL_PEOPLE_F","FirstName",            "VARCHAR2", "First name"),
    ("PER_ALL_PEOPLE_F","LastName",             "VARCHAR2", "Last name"),
    ("PER_ALL_PEOPLE_F","DateOfBirth",          "DATE",     "Date of birth"),
    # PA_PROJECTS_ALL
    ("PA_PROJECTS_ALL", "ProjectId",            "NUMBER",   "Internal project identifier"),
    ("PA_PROJECTS_ALL", "ProjectNumber",        "VARCHAR2", "Project number"),
    ("PA_PROJECTS_ALL", "ProjectName",          "VARCHAR2", "Project name"),
    ("PA_PROJECTS_ALL", "BusinessUnitName",     "VARCHAR2", "Business unit"),
    ("PA_PROJECTS_ALL", "CapitalizableFlag",    "VARCHAR2", "Whether project is capitalizable"),
    # MTL_SYSTEM_ITEMS_B
    ("MTL_SYSTEM_ITEMS_B","ItemId",             "NUMBER",   "Internal item identifier"),
    ("MTL_SYSTEM_ITEMS_B","ItemNumber",         "VARCHAR2", "Item number"),
    ("MTL_SYSTEM_ITEMS_B","ItemDescription",    "VARCHAR2", "Item description"),
    ("MTL_SYSTEM_ITEMS_B","OrganizationCode",   "VARCHAR2", "Organization code"),
    ("MTL_SYSTEM_ITEMS_B","ItemClass",          "VARCHAR2", "Item class"),
    ("MTL_SYSTEM_ITEMS_B","ApprovalStatus",     "VARCHAR2", "Item approval status"),
]

RELATIONSHIPS = [
    ("POZ_SUPPLIERS",    "PO_HEADERS_ALL",  "POZ_SUPPLIERS.SupplierId = PO_HEADERS_ALL.SupplierId"),
    ("POZ_SUPPLIERS",    "AP_INVOICES_ALL", "POZ_SUPPLIERS.SupplierNumber = AP_INVOICES_ALL.SupplierNumber"),
    ("PO_HEADERS_ALL",   "PO_LINES_ALL",    "PO_HEADERS_ALL.POHeaderId = PO_LINES_ALL.POHeaderId"),
    ("AP_INVOICES_ALL",  "AP_INVOICE_LINES_ALL", "AP_INVOICES_ALL.InvoiceId = AP_INVOICE_LINES_ALL.InvoiceId"),
    ("PER_ALL_PEOPLE_F", "PER_ALL_ASSIGNMENTS_F", "PER_ALL_PEOPLE_F.PersonId = PER_ALL_ASSIGNMENTS_F.PersonId"),
    ("PA_PROJECTS_ALL",  "PA_TASKS",        "PA_PROJECTS_ALL.ProjectId = PA_TASKS.ProjectId"),
]

SYNONYMS = [
    ("supplier",   "POZ_SUPPLIERS",          "Procurement"),
    ("vendors",    "POZ_SUPPLIERS",          "Procurement"),
    ("vendor",     "POZ_SUPPLIERS",          "Procurement"),
    ("purchase order", "PO_HEADERS_ALL",     "Purchasing"),
    ("PO",         "PO_HEADERS_ALL",         "Purchasing"),
    ("invoice",    "AP_INVOICES_ALL",        "Payables"),
    ("bill",       "AP_INVOICES_ALL",        "Payables"),
    ("employee",   "PER_ALL_PEOPLE_F",       "HCM"),
    ("worker",     "PER_ALL_PEOPLE_F",       "HCM"),
    ("staff",      "PER_ALL_PEOPLE_F",       "HCM"),
    ("project",    "PA_PROJECTS_ALL",        "Projects"),
    ("item",       "MTL_SYSTEM_ITEMS_B",     "Inventory"),
    ("product",    "MTL_SYSTEM_ITEMS_B",     "Inventory"),
]

def seed():
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.executescript(SCHEMA)

    cur.execute("DELETE FROM fusion_tables")
    cur.execute("DELETE FROM fusion_columns")
    cur.execute("DELETE FROM fusion_relationships")
    cur.execute("DELETE FROM business_synonyms")

    cur.executemany("INSERT INTO fusion_tables VALUES (?,?,?)", TABLES)
    cur.executemany("INSERT INTO fusion_columns (table_name,column_name,datatype,meaning) VALUES (?,?,?,?)", COLUMNS)
    cur.executemany("INSERT INTO fusion_relationships (parent_table,child_table,join_condition) VALUES (?,?,?)", RELATIONSHIPS)
    cur.executemany("INSERT INTO business_synonyms (business_term,sql_condition,module) VALUES (?,?,?)", SYNONYMS)

    conn.commit()
    conn.close()
    print(f"Seeded {len(TABLES)} tables, {len(COLUMNS)} columns, {len(RELATIONSHIPS)} relationships, {len(SYNONYMS)} synonyms.")

if __name__ == "__main__":
    seed()
