-- ============================================================
-- ORACLE FUSION ERP METADATA SEED DATA
-- Modules: GL, AR, AP, PO, RCV, Inventory/Items, Suppliers, Customers
-- ============================================================

-- ============================================================
-- 1. FUSION TABLES
-- ============================================================

-- GL - General Ledger
INSERT INTO fusion_tables (table_name, module, description) VALUES
('GL_JE_HEADERS', 'GL', 'Journal Entry Headers'),
('GL_JE_LINES', 'GL', 'Journal Entry Lines'),
('GL_BATCHES', 'GL', 'Journal Entry Batches'),
('GL_BALANCES', 'GL', 'Account Balances');

-- AR - Accounts Receivable
INSERT INTO fusion_tables (table_name, module, description) VALUES
('RA_CUSTOMER_TRX_ALL', 'AR', 'Customer Transactions (Invoices, Memos)'),
('RA_CUSTOMER_TRX_LINES_ALL', 'AR', 'Customer Transaction Lines'),
('RA_CUST_TRX_LINE_GL_DIST_ALL', 'AR', 'Transaction Line Accounting Distributions'),
('HZ_CUST_ACCOUNTS', 'CUSTOMERS', 'Customer Accounts'),
('HZ_CUST_ACCT_SITES_ALL', 'CUSTOMERS', 'Customer Account Sites'),
('HZ_CUST_SITE_USES_ALL', 'CUSTOMERS', 'Customer Site Uses (Bill-to, Ship-to)'),
('HZ_PARTY_SITES', 'CUSTOMERS', 'Party Sites');

-- AP - Accounts Payable & Suppliers
INSERT INTO fusion_tables (table_name, module, description) VALUES
('AP_INVOICES_ALL', 'AP', 'AP Invoice Headers'),
('AP_INVOICE_LINES_ALL', 'AP', 'AP Invoice Lines'),
('AP_INVOICE_DISTRIBUTIONS_ALL', 'AP', 'AP Invoice Distributions'),
('AP_CHECKS_ALL', 'AP', 'AP Checks/Payments Headers'),
('AP_INVOICE_PAYMENTS_ALL', 'AP', 'AP Invoice Payment Applications'),
('AP_PAYMENTS_ALL', 'AP', 'AP Payments Lines'),
('AP_HOLDS_ALL', 'AP', 'AP Invoice Holds'),
('POZ_SUPPLIERS', 'SUPPLIERS', 'Supplier Master'),
('POZ_SUPPLIER_SITES_ALL', 'SUPPLIERS', 'Supplier Sites');

-- Items & Inventory (EGP)
INSERT INTO fusion_tables (table_name, module, description) VALUES
('EGP_SYSTEM_ITEMS_B', 'ITEMS', 'System Items Base - Item Master'),
('EGP_SYSTEM_ITEMS_TL', 'ITEMS', 'System Items Translatable Details'),
('EGP_ITEM_REVISIONS_B', 'ITEMS', 'Item Revisions Base'),
('EGP_ITEM_CAT_ASSIGNMENTS', 'ITEMS', 'Item Category Assignments'),
('EGP_CATEGORY_SETS_B', 'ITEMS', 'Category Sets Base'),
('EGP_CATEGORIES_TL', 'ITEMS', 'Categories Translatable Details'),
('INV_ORG_PARAMETERS', 'INV', 'Inventory Organization Parameters');

-- Receiving (RCV)
INSERT INTO fusion_tables (table_name, module, description) VALUES
('RCV_SHIPMENT_HEADERS', 'RCV', 'Receiving Shipment Headers'),
('RCV_SHIPMENT_LINES', 'RCV', 'Receiving Shipment Lines'),
('RCV_TRANSACTIONS', 'RCV', 'Receiving Transactions');

-- Purchasing (PO)
INSERT INTO fusion_tables (table_name, module, description) VALUES
('PO_HEADERS_ALL', 'PO', 'Purchase Order Headers'),
('PO_LINES_ALL', 'PO', 'Purchase Order Lines'),
('PO_LINE_LOCATIONS_ALL', 'PO', 'Purchase Order Schedules/Locations'),
('PO_DISTRIBUTIONS_ALL', 'PO', 'Purchase Order Distributions');


-- ============================================================
-- 2. FUSION COLUMNS
-- ============================================================

-- GL
INSERT INTO fusion_columns (table_name, column_name, datatype, meaning) VALUES
('GL_JE_HEADERS', 'JE_HEADER_ID', 'NUMBER', 'Primary Key'),
('GL_JE_HEADERS', 'JE_BATCH_ID', 'NUMBER', 'FK to GL_BATCHES'),
('GL_JE_HEADERS', 'NAME', 'VARCHAR2', 'Journal Name'),
('GL_JE_HEADERS', 'STATUS', 'VARCHAR2', 'Journal Status'),
('GL_JE_LINES', 'JE_HEADER_ID', 'NUMBER', 'FK to GL_JE_HEADERS'),
('GL_JE_LINES', 'JE_LINE_NUM', 'NUMBER', 'Line Number'),
('GL_JE_LINES', 'ENTERED_DR', 'NUMBER', 'Debit Amount'),
('GL_JE_LINES', 'ENTERED_CR', 'NUMBER', 'Credit Amount'),
('GL_BATCHES', 'JE_BATCH_ID', 'NUMBER', 'Primary Key'),
('GL_BATCHES', 'NAME', 'VARCHAR2', 'Batch Name'),
('GL_BALANCES', 'LEDGER_ID', 'NUMBER', 'Ledger ID'),
('GL_BALANCES', 'PERIOD_NAME', 'VARCHAR2', 'Period Name');

-- AR & Customers
INSERT INTO fusion_columns (table_name, column_name, datatype, meaning) VALUES
('RA_CUSTOMER_TRX_ALL', 'CUSTOMER_TRX_ID', 'NUMBER', 'Primary Key'),
('RA_CUSTOMER_TRX_ALL', 'TRX_NUMBER', 'VARCHAR2', 'Transaction Number'),
('RA_CUSTOMER_TRX_LINES_ALL', 'CUSTOMER_TRX_LINE_ID', 'NUMBER', 'Primary Key'),
('RA_CUSTOMER_TRX_LINES_ALL', 'CUSTOMER_TRX_ID', 'NUMBER', 'FK to RA_CUSTOMER_TRX_ALL'),
('RA_CUST_TRX_LINE_GL_DIST_ALL', 'CUST_TRX_LINE_GL_DIST_ID', 'NUMBER', 'Primary Key'),
('RA_CUST_TRX_LINE_GL_DIST_ALL', 'CUSTOMER_TRX_LINE_ID', 'NUMBER', 'FK to RA_CUSTOMER_TRX_LINES_ALL'),
('HZ_CUST_ACCOUNTS', 'CUST_ACCOUNT_ID', 'NUMBER', 'Primary Key'),
('HZ_CUST_ACCOUNTS', 'PARTY_ID', 'NUMBER', 'FK to HZ_PARTIES (if applicable)'),
('HZ_CUST_ACCOUNTS', 'ACCOUNT_NUMBER', 'VARCHAR2', 'Account Number'),
('HZ_CUST_ACCT_SITES_ALL', 'CUST_ACCT_SITE_ID', 'NUMBER', 'Primary Key'),
('HZ_CUST_ACCT_SITES_ALL', 'CUST_ACCOUNT_ID', 'NUMBER', 'FK to HZ_CUST_ACCOUNTS'),
('HZ_CUST_SITE_USES_ALL', 'SITE_USE_ID', 'NUMBER', 'Primary Key'),
('HZ_CUST_SITE_USES_ALL', 'CUST_ACCT_SITE_ID', 'NUMBER', 'FK to HZ_CUST_ACCT_SITES_ALL'),
('HZ_PARTY_SITES', 'PARTY_SITE_ID', 'NUMBER', 'Primary Key');

-- AP & Suppliers
INSERT INTO fusion_columns (table_name, column_name, datatype, meaning) VALUES
('AP_INVOICES_ALL', 'INVOICE_ID', 'NUMBER', 'Primary Key'),
('AP_INVOICES_ALL', 'VENDOR_ID', 'NUMBER', 'FK to POZ_SUPPLIERS'),
('AP_INVOICES_ALL', 'INVOICE_NUM', 'VARCHAR2', 'Invoice Number'),
('AP_INVOICE_LINES_ALL', 'INVOICE_LINE_ID', 'NUMBER', 'Primary Key'),
('AP_INVOICE_LINES_ALL', 'INVOICE_ID', 'NUMBER', 'FK to AP_INVOICES_ALL'),
('AP_INVOICE_DISTRIBUTIONS_ALL', 'INVOICE_DISTRIBUTION_ID', 'NUMBER', 'Primary Key'),
('AP_INVOICE_DISTRIBUTIONS_ALL', 'INVOICE_ID', 'NUMBER', 'FK to AP_INVOICES_ALL'),
('AP_CHECKS_ALL', 'CHECK_ID', 'NUMBER', 'Primary Key'),
('AP_CHECKS_ALL', 'CHECK_NUMBER', 'NUMBER', 'Check Number'),
('AP_INVOICE_PAYMENTS_ALL', 'INVOICE_PAYMENT_ID', 'NUMBER', 'Primary Key'),
('AP_INVOICE_PAYMENTS_ALL', 'INVOICE_ID', 'NUMBER', 'FK to AP_INVOICES_ALL'),
('AP_INVOICE_PAYMENTS_ALL', 'CHECK_ID', 'NUMBER', 'FK to AP_CHECKS_ALL'),
('AP_PAYMENTS_ALL', 'PAYMENT_ID', 'NUMBER', 'Primary Key'),
('AP_HOLDS_ALL', 'HOLD_ID', 'NUMBER', 'Primary Key'),
('AP_HOLDS_ALL', 'INVOICE_ID', 'NUMBER', 'FK to AP_INVOICES_ALL'),
('POZ_SUPPLIERS', 'VENDOR_ID', 'NUMBER', 'Primary Key'),
('POZ_SUPPLIERS', 'VENDOR_NAME', 'VARCHAR2', 'Supplier Name'),
('POZ_SUPPLIER_SITES_ALL', 'VENDOR_SITE_ID', 'NUMBER', 'Primary Key'),
('POZ_SUPPLIER_SITES_ALL', 'VENDOR_ID', 'NUMBER', 'FK to POZ_SUPPLIERS');

-- Items (EGP)
INSERT INTO fusion_columns (table_name, column_name, datatype, meaning) VALUES
('EGP_SYSTEM_ITEMS_B', 'INVENTORY_ITEM_ID', 'NUMBER', 'Primary Key'),
('EGP_SYSTEM_ITEMS_B', 'ORGANIZATION_ID', 'NUMBER', 'FK to INV_ORG_PARAMETERS'),
('EGP_SYSTEM_ITEMS_B', 'ITEM_NUMBER', 'VARCHAR2', 'Item Number'),
('EGP_SYSTEM_ITEMS_TL', 'INVENTORY_ITEM_ID', 'NUMBER', 'FK to EGP_SYSTEM_ITEMS_B'),
('EGP_SYSTEM_ITEMS_TL', 'DESCRIPTION', 'VARCHAR2', 'Item Description'),
('EGP_ITEM_REVISIONS_B', 'REVISION_ID', 'NUMBER', 'Primary Key'),
('EGP_ITEM_REVISIONS_B', 'INVENTORY_ITEM_ID', 'NUMBER', 'FK to EGP_SYSTEM_ITEMS_B'),
('EGP_ITEM_CAT_ASSIGNMENTS', 'CATEGORY_SET_ID', 'NUMBER', 'FK to EGP_CATEGORY_SETS_B'),
('EGP_ITEM_CAT_ASSIGNMENTS', 'INVENTORY_ITEM_ID', 'NUMBER', 'FK to EGP_SYSTEM_ITEMS_B'),
('EGP_CATEGORY_SETS_B', 'CATEGORY_SET_ID', 'NUMBER', 'Primary Key'),
('EGP_CATEGORIES_TL', 'CATEGORY_ID', 'NUMBER', 'Primary Key'),
('EGP_CATEGORIES_TL', 'CATEGORY_NAME', 'VARCHAR2', 'Category Name'),
('INV_ORG_PARAMETERS', 'ORGANIZATION_ID', 'NUMBER', 'Primary Key');

-- Receiving (RCV)
INSERT INTO fusion_columns (table_name, column_name, datatype, meaning) VALUES
('RCV_SHIPMENT_HEADERS', 'SHIPMENT_HEADER_ID', 'NUMBER', 'Primary Key'),
('RCV_SHIPMENT_HEADERS', 'RECEIPT_NUM', 'VARCHAR2', 'Receipt Number'),
('RCV_SHIPMENT_LINES', 'SHIPMENT_LINE_ID', 'NUMBER', 'Primary Key'),
('RCV_SHIPMENT_LINES', 'SHIPMENT_HEADER_ID', 'NUMBER', 'FK to RCV_SHIPMENT_HEADERS'),
('RCV_TRANSACTIONS', 'TRANSACTION_ID', 'NUMBER', 'Primary Key'),
('RCV_TRANSACTIONS', 'SHIPMENT_HEADER_ID', 'NUMBER', 'FK to RCV_SHIPMENT_HEADERS');

-- PO
INSERT INTO fusion_columns (table_name, column_name, datatype, meaning) VALUES
('PO_HEADERS_ALL', 'PO_HEADER_ID', 'NUMBER', 'Primary Key'),
('PO_HEADERS_ALL', 'SEGMENT1', 'VARCHAR2', 'PO Number'),
('PO_HEADERS_ALL', 'VENDOR_ID', 'NUMBER', 'FK to POZ_SUPPLIERS'),
('PO_LINES_ALL', 'PO_LINE_ID', 'NUMBER', 'Primary Key'),
('PO_LINES_ALL', 'PO_HEADER_ID', 'NUMBER', 'FK to PO_HEADERS_ALL'),
('PO_LINES_ALL', 'ITEM_ID', 'NUMBER', 'FK to EGP_SYSTEM_ITEMS_B'),
('PO_LINE_LOCATIONS_ALL', 'LINE_LOCATION_ID', 'NUMBER', 'Primary Key'),
('PO_LINE_LOCATIONS_ALL', 'PO_LINE_ID', 'NUMBER', 'FK to PO_LINES_ALL'),
('PO_DISTRIBUTIONS_ALL', 'PO_DISTRIBUTION_ID', 'NUMBER', 'Primary Key'),
('PO_DISTRIBUTIONS_ALL', 'LINE_LOCATION_ID', 'NUMBER', 'FK to PO_LINE_LOCATIONS_ALL');


-- ============================================================
-- 3. FUSION RELATIONSHIPS
-- ============================================================

-- GL
INSERT INTO fusion_relationships (parent_table, child_table, join_condition) VALUES
('GL_BATCHES', 'GL_JE_HEADERS', 'GL_BATCHES.JE_BATCH_ID = GL_JE_HEADERS.JE_BATCH_ID'),
('GL_JE_HEADERS', 'GL_JE_LINES', 'GL_JE_HEADERS.JE_HEADER_ID = GL_JE_LINES.JE_HEADER_ID');

-- AR
INSERT INTO fusion_relationships (parent_table, child_table, join_condition) VALUES
('RA_CUSTOMER_TRX_ALL', 'RA_CUSTOMER_TRX_LINES_ALL', 'RA_CUSTOMER_TRX_ALL.CUSTOMER_TRX_ID = RA_CUSTOMER_TRX_LINES_ALL.CUSTOMER_TRX_ID'),
('RA_CUSTOMER_TRX_LINES_ALL', 'RA_CUST_TRX_LINE_GL_DIST_ALL', 'RA_CUSTOMER_TRX_LINES_ALL.CUSTOMER_TRX_LINE_ID = RA_CUST_TRX_LINE_GL_DIST_ALL.CUSTOMER_TRX_LINE_ID'),
('HZ_CUST_ACCOUNTS', 'HZ_CUST_ACCT_SITES_ALL', 'HZ_CUST_ACCOUNTS.CUST_ACCOUNT_ID = HZ_CUST_ACCT_SITES_ALL.CUST_ACCOUNT_ID'),
('HZ_CUST_ACCT_SITES_ALL', 'HZ_CUST_SITE_USES_ALL', 'HZ_CUST_ACCT_SITES_ALL.CUST_ACCT_SITE_ID = HZ_CUST_SITE_USES_ALL.CUST_ACCT_SITE_ID'),
('HZ_PARTY_SITES', 'HZ_CUST_ACCT_SITES_ALL', 'HZ_PARTY_SITES.PARTY_SITE_ID = HZ_CUST_ACCT_SITES_ALL.PARTY_SITE_ID');

-- AP & POZ Suppliers
INSERT INTO fusion_relationships (parent_table, child_table, join_condition) VALUES
('AP_INVOICES_ALL', 'AP_INVOICE_LINES_ALL', 'AP_INVOICES_ALL.INVOICE_ID = AP_INVOICE_LINES_ALL.INVOICE_ID'),
('AP_INVOICES_ALL', 'AP_INVOICE_DISTRIBUTIONS_ALL', 'AP_INVOICES_ALL.INVOICE_ID = AP_INVOICE_DISTRIBUTIONS_ALL.INVOICE_ID'),
('AP_INVOICES_ALL', 'AP_INVOICE_PAYMENTS_ALL', 'AP_INVOICES_ALL.INVOICE_ID = AP_INVOICE_PAYMENTS_ALL.INVOICE_ID'),
('AP_CHECKS_ALL', 'AP_INVOICE_PAYMENTS_ALL', 'AP_CHECKS_ALL.CHECK_ID = AP_INVOICE_PAYMENTS_ALL.CHECK_ID'),
('AP_INVOICES_ALL', 'AP_HOLDS_ALL', 'AP_INVOICES_ALL.INVOICE_ID = AP_HOLDS_ALL.INVOICE_ID'),
('POZ_SUPPLIERS', 'AP_INVOICES_ALL', 'POZ_SUPPLIERS.VENDOR_ID = AP_INVOICES_ALL.VENDOR_ID'),
('POZ_SUPPLIERS', 'POZ_SUPPLIER_SITES_ALL', 'POZ_SUPPLIERS.VENDOR_ID = POZ_SUPPLIER_SITES_ALL.VENDOR_ID');

-- Items (EGP)
INSERT INTO fusion_relationships (parent_table, child_table, join_condition) VALUES
('EGP_SYSTEM_ITEMS_B', 'EGP_SYSTEM_ITEMS_TL', 'EGP_SYSTEM_ITEMS_B.INVENTORY_ITEM_ID = EGP_SYSTEM_ITEMS_TL.INVENTORY_ITEM_ID AND EGP_SYSTEM_ITEMS_B.ORGANIZATION_ID = EGP_SYSTEM_ITEMS_TL.ORGANIZATION_ID'),
('EGP_SYSTEM_ITEMS_B', 'EGP_ITEM_REVISIONS_B', 'EGP_SYSTEM_ITEMS_B.INVENTORY_ITEM_ID = EGP_ITEM_REVISIONS_B.INVENTORY_ITEM_ID'),
('EGP_SYSTEM_ITEMS_B', 'EGP_ITEM_CAT_ASSIGNMENTS', 'EGP_SYSTEM_ITEMS_B.INVENTORY_ITEM_ID = EGP_ITEM_CAT_ASSIGNMENTS.INVENTORY_ITEM_ID'),
('EGP_CATEGORY_SETS_B', 'EGP_ITEM_CAT_ASSIGNMENTS', 'EGP_CATEGORY_SETS_B.CATEGORY_SET_ID = EGP_ITEM_CAT_ASSIGNMENTS.CATEGORY_SET_ID'),
('INV_ORG_PARAMETERS', 'EGP_SYSTEM_ITEMS_B', 'INV_ORG_PARAMETERS.ORGANIZATION_ID = EGP_SYSTEM_ITEMS_B.ORGANIZATION_ID');

-- PO
INSERT INTO fusion_relationships (parent_table, child_table, join_condition) VALUES
('PO_HEADERS_ALL', 'PO_LINES_ALL', 'PO_HEADERS_ALL.PO_HEADER_ID = PO_LINES_ALL.PO_HEADER_ID'),
('PO_LINES_ALL', 'PO_LINE_LOCATIONS_ALL', 'PO_LINES_ALL.PO_LINE_ID = PO_LINE_LOCATIONS_ALL.PO_LINE_ID'),
('PO_LINE_LOCATIONS_ALL', 'PO_DISTRIBUTIONS_ALL', 'PO_LINE_LOCATIONS_ALL.LINE_LOCATION_ID = PO_DISTRIBUTIONS_ALL.LINE_LOCATION_ID'),
('POZ_SUPPLIERS', 'PO_HEADERS_ALL', 'POZ_SUPPLIERS.VENDOR_ID = PO_HEADERS_ALL.VENDOR_ID'),
('EGP_SYSTEM_ITEMS_B', 'PO_LINES_ALL', 'EGP_SYSTEM_ITEMS_B.INVENTORY_ITEM_ID = PO_LINES_ALL.ITEM_ID');

-- RCV
INSERT INTO fusion_relationships (parent_table, child_table, join_condition) VALUES
('RCV_SHIPMENT_HEADERS', 'RCV_SHIPMENT_LINES', 'RCV_SHIPMENT_HEADERS.SHIPMENT_HEADER_ID = RCV_SHIPMENT_LINES.SHIPMENT_HEADER_ID'),
('RCV_SHIPMENT_HEADERS', 'RCV_TRANSACTIONS', 'RCV_SHIPMENT_HEADERS.SHIPMENT_HEADER_ID = RCV_TRANSACTIONS.SHIPMENT_HEADER_ID');


-- ============================================================
-- 4. BUSINESS SYNONYMS / RULES
-- ============================================================
INSERT INTO business_synonyms (business_term, sql_condition, module) VALUES
('open invoice', 'AP_INVOICES_ALL.PAYMENT_STATUS_FLAG IN (''N'', ''P'')', 'AP'),
('active supplier', 'POZ_SUPPLIERS.ENABLED_FLAG = ''Y''', 'SUPPLIERS'),
('item master', 'EGP_SYSTEM_ITEMS_B', 'ITEMS'),
('open PO', 'PO_HEADERS_ALL.CLOSED_CODE = ''OPEN''', 'PO'),
('posted journal', 'GL_JE_HEADERS.STATUS = ''P''', 'GL');

-- Additional Tables for Enterprise Upgrade
INSERT INTO fusion_tables (table_name, module, description) VALUES
('RA_CUST_TRX_TYPES_ALL', 'AR', 'Receivables Transaction Types'),
('GL_CODE_COMBINATIONS', 'GL', 'GL Code Combinations (Chart of Accounts)'),
('GL_LEDGERS', 'GL', 'General Ledger Ledgers'),
('INV_ONHAND_QUANTITIES_DETAIL', 'INV', 'Inventory Onhand Quantities'),
('INV_MATERIAL_TXNS', 'INV', 'Inventory Material Transactions'),
('FA_ADDITIONS_B', 'FA', 'Asset Additions Asset Master'),
('FA_BOOK_CONTROLS', 'FA', 'Asset Book Controls'),
('HR_ALL_ORGANIZATION_UNITS_F', 'HCM', 'Business Units / Organization Units');

-- Columns for New Tables
INSERT INTO fusion_columns (table_name, column_name, datatype, meaning) VALUES
('RA_CUST_TRX_TYPES_ALL', 'CUST_TRX_TYPE_SEQ_ID', 'NUMBER', 'Primary Key'),
('RA_CUST_TRX_TYPES_ALL', 'NAME', 'VARCHAR2', 'Transaction Type Name'),
('RA_CUST_TRX_TYPES_ALL', 'TYPE', 'VARCHAR2', 'Transaction Type Class'),
('GL_CODE_COMBINATIONS', 'CODE_COMBINATION_ID', 'NUMBER', 'Primary Key'),
('GL_CODE_COMBINATIONS', 'SEGMENT1', 'VARCHAR2', 'Company Segment'),
('GL_CODE_COMBINATIONS', 'SEGMENT2', 'VARCHAR2', 'Department Segment'),
('GL_CODE_COMBINATIONS', 'SEGMENT3', 'VARCHAR2', 'Account Segment'),
('GL_CODE_COMBINATIONS', 'ACCOUNT_TYPE', 'VARCHAR2', 'Account Type Flag'),
('GL_LEDGERS', 'LEDGER_ID', 'NUMBER', 'Primary Key'),
('GL_LEDGERS', 'NAME', 'VARCHAR2', 'Ledger Name'),
('GL_LEDGERS', 'CURRENCY_CODE', 'VARCHAR2', 'Ledger Currency'),
('INV_ONHAND_QUANTITIES_DETAIL', 'ONHAND_QUANTITY_ID', 'NUMBER', 'Primary Key'),
('INV_ONHAND_QUANTITIES_DETAIL', 'INVENTORY_ITEM_ID', 'NUMBER', 'FK to EGP_SYSTEM_ITEMS_B'),
('INV_ONHAND_QUANTITIES_DETAIL', 'ORGANIZATION_ID', 'NUMBER', 'FK to INV_ORG_PARAMETERS'),
('INV_ONHAND_QUANTITIES_DETAIL', 'SUBINVENTORY_CODE', 'VARCHAR2', 'Subinventory Code'),
('INV_ONHAND_QUANTITIES_DETAIL', 'QUANTITY_ON_HAND', 'NUMBER', 'Quantity on Hand'),
('INV_MATERIAL_TXNS', 'TRANSACTION_ID', 'NUMBER', 'Primary Key'),
('INV_MATERIAL_TXNS', 'INVENTORY_ITEM_ID', 'NUMBER', 'FK to EGP_SYSTEM_ITEMS_B'),
('INV_MATERIAL_TXNS', 'ORGANIZATION_ID', 'NUMBER', 'FK to INV_ORG_PARAMETERS'),
('INV_MATERIAL_TXNS', 'TRANSACTION_QUANTITY', 'NUMBER', 'Transaction Quantity'),
('INV_MATERIAL_TXNS', 'TRANSACTION_DATE', 'DATE', 'Transaction Date'),
('INV_MATERIAL_TXNS', 'SUBINVENTORY_CODE', 'VARCHAR2', 'Subinventory Code'),
('FA_ADDITIONS_B', 'ASSET_ID', 'NUMBER', 'Primary Key'),
('FA_ADDITIONS_B', 'ASSET_NUMBER', 'VARCHAR2', 'Asset Number'),
('FA_ADDITIONS_B', 'ASSET_TYPE', 'VARCHAR2', 'Asset Type'),
('FA_BOOK_CONTROLS', 'BOOK_TYPE_CODE', 'VARCHAR2', 'Primary Key - Book Type Code'),
('FA_BOOK_CONTROLS', 'BOOK_TYPE_NAME', 'VARCHAR2', 'Asset Book Name'),
('HR_ALL_ORGANIZATION_UNITS_F', 'ORGANIZATION_ID', 'NUMBER', 'Primary Key'),
('HR_ALL_ORGANIZATION_UNITS_F', 'NAME', 'VARCHAR2', 'Organization/Business Unit Name');

-- Relationships for New Tables
INSERT INTO fusion_relationships (parent_table, child_table, join_condition) VALUES
('RA_CUST_TRX_TYPES_ALL', 'RA_CUSTOMER_TRX_ALL', 'RA_CUST_TRX_TYPES_ALL.CUST_TRX_TYPE_SEQ_ID = RA_CUSTOMER_TRX_ALL.CUST_TRX_TYPE_SEQ_ID'),
('GL_CODE_COMBINATIONS', 'GL_JE_LINES', 'GL_CODE_COMBINATIONS.CODE_COMBINATION_ID = GL_JE_LINES.CODE_COMBINATION_ID'),
('GL_LEDGERS', 'GL_JE_HEADERS', 'GL_LEDGERS.LEDGER_ID = GL_JE_HEADERS.LEDGER_ID'),
('EGP_SYSTEM_ITEMS_B', 'INV_ONHAND_QUANTITIES_DETAIL', 'EGP_SYSTEM_ITEMS_B.INVENTORY_ITEM_ID = INV_ONHAND_QUANTITIES_DETAIL.INVENTORY_ITEM_ID'),
('EGP_SYSTEM_ITEMS_B', 'INV_MATERIAL_TXNS', 'EGP_SYSTEM_ITEMS_B.INVENTORY_ITEM_ID = INV_MATERIAL_TXNS.INVENTORY_ITEM_ID');

-- Synonyms for New Modules
INSERT INTO business_synonyms (business_term, sql_condition, module) VALUES
('on-hand balance', 'INV_ONHAND_QUANTITIES_DETAIL.QUANTITY_ON_HAND > 0', 'INV'),
('capitalized asset', 'FA_ADDITIONS_B.ASSET_TYPE = ''CAPITALIZED''', 'FA'),
('ledger usd', 'GL_LEDGERS.CURRENCY_CODE = ''USD''', 'GL');
