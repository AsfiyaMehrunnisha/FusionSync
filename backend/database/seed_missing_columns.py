"""Add columns for all tables that had none defined."""
import sqlite3, os

DB_PATH = os.path.join(os.path.dirname(__file__), '..', '..', 'database', 'fusion_metadata.db')

NEW_COLUMNS = [
    # HZ_CUST_ACCOUNTS
    ('HZ_CUST_ACCOUNTS', 'SupplierId',       'NUMBER',   'Customer/Party account ID'),
    ('HZ_CUST_ACCOUNTS', 'Supplier',         'VARCHAR2', 'Customer/Party name'),
    ('HZ_CUST_ACCOUNTS', 'SupplierNumber',   'VARCHAR2', 'Customer account number'),
    ('HZ_CUST_ACCOUNTS', 'Status',           'VARCHAR2', 'Account status Active or Inactive'),
    ('HZ_CUST_ACCOUNTS', 'SupplierType',     'VARCHAR2', 'Account type'),
    ('HZ_CUST_ACCOUNTS', 'CreatedBy',        'VARCHAR2', 'Created by user'),
    ('HZ_CUST_ACCOUNTS', 'CreationDate',     'DATE',     'Date record was created'),
    # HZ_PARTIES
    ('HZ_PARTIES',       'SupplierId',       'NUMBER',   'Party ID'),
    ('HZ_PARTIES',       'Supplier',         'VARCHAR2', 'Party or customer name'),
    ('HZ_PARTIES',       'SupplierNumber',   'VARCHAR2', 'Party number'),
    ('HZ_PARTIES',       'Status',           'VARCHAR2', 'Party status'),
    ('HZ_PARTIES',       'SupplierType',     'VARCHAR2', 'Party type'),
    # PO_LINES_ALL
    ('PO_LINES_ALL',     'POHeaderId',       'NUMBER',   'PO header ID links to PO_HEADERS_ALL'),
    ('PO_LINES_ALL',     'OrderNumber',      'VARCHAR2', 'Purchase order number'),
    ('PO_LINES_ALL',     'Status',           'VARCHAR2', 'Line status'),
    ('PO_LINES_ALL',     'Supplier',         'VARCHAR2', 'Supplier name'),
    ('PO_LINES_ALL',     'ProcurementBU',    'VARCHAR2', 'Procurement business unit'),
    ('PO_LINES_ALL',     'Buyer',            'VARCHAR2', 'Buyer name'),
    ('PO_LINES_ALL',     'Currency',         'VARCHAR2', 'Currency code'),
    # AP_INVOICE_LINES_ALL
    ('AP_INVOICE_LINES_ALL', 'InvoiceId',    'NUMBER',   'Invoice ID links to AP_INVOICES_ALL'),
    ('AP_INVOICE_LINES_ALL', 'InvoiceNumber','VARCHAR2', 'Invoice number'),
    ('AP_INVOICE_LINES_ALL', 'InvoiceAmount','NUMBER',   'Invoice amount'),
    ('AP_INVOICE_LINES_ALL', 'InvoiceDate',  'DATE',     'Invoice date'),
    ('AP_INVOICE_LINES_ALL', 'Supplier',     'VARCHAR2', 'Supplier name'),
    ('AP_INVOICE_LINES_ALL', 'BusinessUnit', 'VARCHAR2', 'Business unit'),
    ('AP_INVOICE_LINES_ALL', 'Status',       'VARCHAR2', 'Invoice status'),
    ('AP_INVOICE_LINES_ALL', 'CreatedBy',    'VARCHAR2', 'Created by user'),
    ('AP_INVOICE_LINES_ALL', 'CreationDate', 'DATE',     'Creation date'),
    # AP_PAYMENTS_ALL
    ('AP_PAYMENTS_ALL',  'InvoiceId',        'NUMBER',   'Invoice ID'),
    ('AP_PAYMENTS_ALL',  'InvoiceNumber',    'VARCHAR2', 'Invoice number'),
    ('AP_PAYMENTS_ALL',  'InvoiceAmount',    'NUMBER',   'Payment amount'),
    ('AP_PAYMENTS_ALL',  'Supplier',         'VARCHAR2', 'Supplier name'),
    ('AP_PAYMENTS_ALL',  'InvoiceDate',      'DATE',     'Payment date'),
    ('AP_PAYMENTS_ALL',  'Status',           'VARCHAR2', 'Payment status'),
    # RA_CUSTOMER_TRX_ALL
    ('RA_CUSTOMER_TRX_ALL', 'InvoiceId',     'NUMBER',   'Transaction ID'),
    ('RA_CUSTOMER_TRX_ALL', 'InvoiceNumber', 'VARCHAR2', 'Transaction number'),
    ('RA_CUSTOMER_TRX_ALL', 'InvoiceAmount', 'NUMBER',   'Transaction amount'),
    ('RA_CUSTOMER_TRX_ALL', 'Supplier',      'VARCHAR2', 'Customer name'),
    ('RA_CUSTOMER_TRX_ALL', 'InvoiceDate',   'DATE',     'Transaction date'),
    ('RA_CUSTOMER_TRX_ALL', 'Status',        'VARCHAR2', 'Transaction status'),
    ('RA_CUSTOMER_TRX_ALL', 'CreatedBy',     'VARCHAR2', 'Created by user'),
    # PER_ALL_ASSIGNMENTS_F
    ('PER_ALL_ASSIGNMENTS_F', 'PersonId',    'NUMBER',   'Person ID links to PER_ALL_PEOPLE_F'),
    ('PER_ALL_ASSIGNMENTS_F', 'PersonNumber','VARCHAR2', 'Employee number'),
    ('PER_ALL_ASSIGNMENTS_F', 'DisplayName', 'VARCHAR2', 'Employee full name'),
    ('PER_ALL_ASSIGNMENTS_F', 'JobId',       'NUMBER',   'Job ID'),
    ('PER_ALL_ASSIGNMENTS_F', 'DepartmentId','NUMBER',   'Department ID'),
    ('PER_ALL_ASSIGNMENTS_F', 'CreatedBy',   'VARCHAR2', 'Created by user'),
    # PER_JOBS
    ('PER_JOBS', 'JobId',             'NUMBER',   'Job ID'),
    ('PER_JOBS', 'JobCode',           'VARCHAR2', 'Job code'),
    ('PER_JOBS', 'ActiveStatus',      'VARCHAR2', 'Active or Inactive'),
    ('PER_JOBS', 'FullPartTime',      'VARCHAR2', 'Full-time or Part-time'),
    ('PER_JOBS', 'ManagerLevel',      'VARCHAR2', 'Manager level'),
    # PER_DEPARTMENTS
    ('PER_DEPARTMENTS', 'OrganizationId',      'NUMBER',  'Organization ID'),
    ('PER_DEPARTMENTS', 'Name',                'VARCHAR2','Department name'),
    ('PER_DEPARTMENTS', 'ActiveStatus',        'VARCHAR2','Active or Inactive'),
    ('PER_DEPARTMENTS', 'EffectiveStartDate',  'DATE',    'Effective start date'),
    # HR_LOCATIONS_ALL
    ('HR_LOCATIONS_ALL', 'LocationId',    'NUMBER',  'Location ID'),
    ('HR_LOCATIONS_ALL', 'LocationCode',  'VARCHAR2','Location code'),
    ('HR_LOCATIONS_ALL', 'LocationName',  'VARCHAR2','Location name'),
    ('HR_LOCATIONS_ALL', 'ActiveStatus',  'VARCHAR2','Active or Inactive'),
    # GL_LEDGERS
    ('GL_LEDGERS', 'LedgerId',    'NUMBER',  'Ledger ID'),
    ('GL_LEDGERS', 'Name',        'VARCHAR2','Ledger name'),
    ('GL_LEDGERS', 'ShortName',   'VARCHAR2','Ledger short name'),
    ('GL_LEDGERS', 'Currency',    'VARCHAR2','Ledger currency'),
    # GL_JE_HEADERS
    ('GL_JE_HEADERS', 'JournalId',    'NUMBER',  'Journal entry ID'),
    ('GL_JE_HEADERS', 'JournalName',  'VARCHAR2','Journal entry name'),
    ('GL_JE_HEADERS', 'Status',       'VARCHAR2','Journal status'),
    ('GL_JE_HEADERS', 'Category',     'VARCHAR2','Journal category'),
    ('GL_JE_HEADERS', 'Source',       'VARCHAR2','Journal source'),
    ('GL_JE_HEADERS', 'ActualFlag',   'VARCHAR2','Actual or Budget'),
    ('GL_JE_HEADERS', 'CreatedBy',    'VARCHAR2','Created by user'),
    ('GL_JE_HEADERS', 'CreationDate', 'DATE',    'Creation date'),
    # GL_JE_LINES
    ('GL_JE_LINES', 'JournalId',   'NUMBER',  'Journal entry ID'),
    ('GL_JE_LINES', 'JournalName', 'VARCHAR2','Journal entry name'),
    ('GL_JE_LINES', 'LineNumber',  'NUMBER',  'Line number'),
    ('GL_JE_LINES', 'AccountedDr', 'NUMBER',  'Debit amount'),
    ('GL_JE_LINES', 'AccountedCr', 'NUMBER',  'Credit amount'),
    ('GL_JE_LINES', 'Status',      'VARCHAR2','Line status'),
    # PA_TASKS
    ('PA_TASKS', 'ProjectId',    'NUMBER',  'Project ID links to PA_PROJECTS_ALL'),
    ('PA_TASKS', 'TaskId',       'NUMBER',  'Task ID'),
    ('PA_TASKS', 'TaskNumber',   'VARCHAR2','Task number'),
    ('PA_TASKS', 'TaskName',     'VARCHAR2','Task name'),
    ('PA_TASKS', 'ProjectNumber','VARCHAR2','Project number'),
    ('PA_TASKS', 'ProjectName',  'VARCHAR2','Project name'),
    # POZ_SUPPLIER_SITES_ALL_M
    ('POZ_SUPPLIER_SITES_ALL_M', 'SupplierId',     'NUMBER',  'Supplier ID'),
    ('POZ_SUPPLIER_SITES_ALL_M', 'Supplier',       'VARCHAR2','Supplier name'),
    ('POZ_SUPPLIER_SITES_ALL_M', 'SupplierNumber', 'VARCHAR2','Supplier number'),
    ('POZ_SUPPLIER_SITES_ALL_M', 'SupplierSite',   'VARCHAR2','Supplier site name'),
    ('POZ_SUPPLIER_SITES_ALL_M', 'Status',         'VARCHAR2','Site status'),
    # INV_ORGANIZATION_DEFINITIONS
    ('INV_ORGANIZATION_DEFINITIONS', 'OrganizationId',   'NUMBER',  'Organization ID'),
    ('INV_ORGANIZATION_DEFINITIONS', 'OrganizationCode', 'VARCHAR2','Organization code'),
    ('INV_ORGANIZATION_DEFINITIONS', 'OrganizationName', 'VARCHAR2','Organization name'),
    # PO_LINE_LOCATIONS_ALL
    ('PO_LINE_LOCATIONS_ALL', 'POHeaderId',    'NUMBER',  'PO header ID'),
    ('PO_LINE_LOCATIONS_ALL', 'OrderNumber',   'VARCHAR2','Purchase order number'),
    ('PO_LINE_LOCATIONS_ALL', 'Status',        'VARCHAR2','Shipment status'),
    ('PO_LINE_LOCATIONS_ALL', 'Supplier',      'VARCHAR2','Supplier name'),
    ('PO_LINE_LOCATIONS_ALL', 'ProcurementBU', 'VARCHAR2','Procurement BU'),
    # PO_DISTRIBUTIONS_ALL
    ('PO_DISTRIBUTIONS_ALL', 'POHeaderId',     'NUMBER',  'PO header ID'),
    ('PO_DISTRIBUTIONS_ALL', 'OrderNumber',    'VARCHAR2','Purchase order number'),
    ('PO_DISTRIBUTIONS_ALL', 'Supplier',       'VARCHAR2','Supplier name'),
    ('PO_DISTRIBUTIONS_ALL', 'ProcurementBU',  'VARCHAR2','Procurement BU'),
    ('PO_DISTRIBUTIONS_ALL', 'Status',         'VARCHAR2','Distribution status'),
]

conn = sqlite3.connect(DB_PATH)
cur  = conn.cursor()
inserted = 0
for table, col, dtype, meaning in NEW_COLUMNS:
    cur.execute('SELECT COUNT(*) FROM fusion_columns WHERE table_name=? AND column_name=?', (table, col))
    if cur.fetchone()[0] == 0:
        cur.execute(
            'INSERT INTO fusion_columns (table_name,column_name,datatype,meaning) VALUES (?,?,?,?)',
            (table, col, dtype, meaning)
        )
        inserted += 1
conn.commit()

# Report
cur.execute('SELECT DISTINCT table_name FROM fusion_tables')
all_tables = [r[0] for r in cur.fetchall()]
empty = []
for t in all_tables:
    cur.execute('SELECT COUNT(*) FROM fusion_columns WHERE table_name=?', (t,))
    if cur.fetchone()[0] == 0:
        empty.append(t)
conn.close()
print(f'Inserted {inserted} new column definitions')
print('Tables still with no columns:', empty if empty else 'None — all tables have columns!')
