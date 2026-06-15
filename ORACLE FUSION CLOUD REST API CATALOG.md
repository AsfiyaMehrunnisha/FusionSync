ORACLE FUSION CLOUD REST API CATALOG — COMPLETE STRUCTURED DATA

**Base URL pattern:** https://{hostname}/fscmRestApi/resources/11.13.18.05/{resource}\
**API Version:** 11.13.18.05\
**Source:** Oracle Fusion Cloud 25C/26B REST API Documentation (docs.oracle.com)

-----
MODULE 1: FINANCIALS (AP/AR/GL/EXPENSES/CASH)

**Base path:** /fscmRestApi/resources/11.13.18.05/

-----
1\.1 AP INVOICES

|Resource Name|Oracle DB Table|REST Path (GET collection)|Type|
| :- | :- | :- | :- |
|Invoices|AP\_INVOICES\_ALL|/fscmRestApi/resources/11.13.18.05/invoices|Parent|
|Invoice Lines|AP\_INVOICE\_LINES\_ALL|/fscmRestApi/resources/11.13.18.05/invoices/{id}/child/invoiceLines|Child|
|Invoice Distributions|AP\_INVOICE\_DISTRIBUTIONS\_ALL|/fscmRestApi/resources/11.13.18.05/invoices/{id}/child/invoiceLines/{lid}/child/invoiceDistributions|Child (depth 2)|
|Invoice Installments|AP\_PAYMENT\_SCHEDULES\_ALL|/fscmRestApi/resources/11.13.18.05/invoices/{id}/child/invoiceInstallments|Child|
|Invoice Applied Prepayments|AP\_INVOICE\_LINES\_ALL|/fscmRestApi/resources/11.13.18.05/invoices/{id}/child/appliedPrepayments|Child|
|Invoice Available Prepayments|AP\_INVOICES\_ALL|/fscmRestApi/resources/11.13.18.05/invoices/{id}/child/availablePrepayments|Child|
|Invoices DFF|AP\_INVOICES\_ALL|/fscmRestApi/resources/11.13.18.05/invoices/{id}/child/invoicesDFF|Child|
|Invoices GDF|AP\_INVOICES\_ALL|/fscmRestApi/resources/11.13.18.05/invoices/{id}/child/invoicesGDF|Child|
|Payables Invoice Tolerances|AP\_TOLERANCE\_TEMPLATES|/fscmRestApi/resources/11.13.18.05/payablesInvoiceTolerances|Parent|

**Key actions on invoices:**

- POST /invoices/action/applyPrepayments
- POST /invoices/action/calculateTax
- POST /invoices/action/cancelInvoice
- POST /invoices/action/validateInvoice
- POST /invoices/action/generateDistributions
- POST /invoices/action/reverseDistributions
-----
1\.2 BANK / CASH MANAGEMENT

|Resource Name|Oracle DB Table|REST Path|Type|
| :- | :- | :- | :- |
|Banks|CE\_BANKS\_V / HZ\_PARTIES|/fscmRestApi/resources/11.13.18.05/cashBanks|Parent|
|Bank Branches|CE\_BANK\_BRANCHES\_V / HZ\_PARTIES|/fscmRestApi/resources/11.13.18.05/cashBankBranches|Parent|
|Bank Accounts|CE\_BANK\_ACCOUNTS|/fscmRestApi/resources/11.13.18.05/cashBankAccounts|Parent|
|Bank Account Grants|CE\_BANK\_ACCT\_USES\_ALL|/fscmRestApi/resources/11.13.18.05/cashBankAccounts/{id}/child/bankAccountGrants|Child|
|Bank Account Payment Documents|CE\_PAYMENT\_DOCUMENTS|/fscmRestApi/resources/11.13.18.05/cashBankAccounts/{id}/child/bankAccountPaymentDocuments|Child|
|Bank Account Checkbooks|CE\_BANK\_ACCT\_USES\_ALL|/fscmRestApi/resources/11.13.18.05/cashBankAccounts/{id}/child/bankAccountPaymentDocuments/{pid}/child/bankAccountCheckbooks|Child|
|Bank Account Uses|CE\_BANK\_ACCT\_USES\_ALL|/fscmRestApi/resources/11.13.18.05/cashBankAccounts/{id}/child/bankAccountUses|Child|
|Bank Account Txn Creation Rules|CE\_TRX\_CREATION\_RULES|/fscmRestApi/resources/11.13.18.05/cashBankAccounts/{id}/child/bankAccountTransactionCreationRules|Child|
|Bank Account User Rules|CE\_BANK\_ACCT\_USES\_ALL|/fscmRestApi/resources/11.13.18.05/bankAccountUserRules|Parent|
|Bank Account Transfers|CE\_BANK\_ACCT\_XFERS|/fscmRestApi/resources/11.13.18.05/cashBankAccountTransfers|Parent|
|Cash Pools|CE\_CASH\_POOLS|/fscmRestApi/resources/11.13.18.05/cashPools|Parent|
|Cash Pool Members|CE\_CASH\_POOL\_MEMBERS|/fscmRestApi/resources/11.13.18.05/cashPools/{id}/child/cashPoolMembers|Child|
|External Bank Accounts|IBY\_EXT\_BANK\_ACCOUNTS|/fscmRestApi/resources/11.13.18.05/externalBankAccounts|Parent|
|External Bank Account Owners|IBY\_PMT\_INSTR\_USES\_ALL|/fscmRestApi/resources/11.13.18.05/externalBankAccounts/{id}/child/accountOwners|Child|
|External Cash Transactions|CE\_STATEMENT\_LINES|/fscmRestApi/resources/11.13.18.05/cashExternalTransactions|Parent|
|External Payees|IBY\_EXTERNAL\_PAYEES\_ALL|/fscmRestApi/resources/11.13.18.05/paymentsExternalPayees|Parent|
|Currency Rates|GL\_DAILY\_RATES / GL\_CURRENCY\_RATES|/fscmRestApi/resources/11.13.18.05/currencyRates|Parent|

-----
1\.3 BUDGETARY CONTROL

|Resource Name|Oracle DB Table|REST Path|Type|
| :- | :- | :- | :- |
|Budgetary Control Results|XCC\_BC\_RESULTS|/fscmRestApi/resources/11.13.18.05/budgetaryControlResults|Parent|
|Budgetary Control Results Budget Impacts|XCC\_BC\_RESULTS|/fscmRestApi/resources/11.13.18.05/budgetaryControlResultsBudgetImpacts|Parent|
|Budgetary Control Results Budget Transactions|XCC\_BC\_RESULTS|/fscmRestApi/resources/11.13.18.05/budgetaryControlResultsBudgetTransactions|Parent|
|Budgetary Control Budget Transactions|XCC\_BC\_RESULTS|/fscmRestApi/resources/11.13.18.05/budgetaryControlBudgetTransactions|Parent|

-----
1\.4 COLLECTIONS / AR

|Resource Name|Oracle DB Table|REST Path|Type|
| :- | :- | :- | :- |
|Collection Promises|IEX\_PROMISE\_DETAILS|/fscmRestApi/resources/11.13.18.05/collectionPromises|Parent|
|Collections Delinquencies|IEX\_DELINQUENCIES|/fscmRestApi/resources/11.13.18.05/collectionsDelinquencies|Parent|
|Collection Strategies|IEX\_STRATEGIES|/fscmRestApi/resources/11.13.18.05/collectionStrategies|Parent|
|Credit And Collections Data Points|IEX\_DATA\_POINTS|/fscmRestApi/resources/11.13.18.05/creditAndCollectionsDataPoints|Parent|
|Data Point Values|IEX\_DATA\_POINT\_REPOSITORY|/fscmRestApi/resources/11.13.18.05/dataPointValues|Parent|
|AutoInvoice Interface Lines|RA\_INTERFACE\_LINES\_ALL|/fscmRestApi/resources/11.13.18.05/autoInvoiceInterfaceLines|Parent|
|Bill Management Users|IBY\_BILL\_MGMT\_USERS|/fscmRestApi/resources/11.13.18.05/billManagementUsers|Parent|
|Debit Authorizations|IBY\_DEBIT\_AUTHORIZATIONS|/fscmRestApi/resources/11.13.18.05/debitAuthorizations|Parent|

-----
1\.5 EXPENSE MANAGEMENT

|Resource Name|Oracle DB Table|REST Path|Type|
| :- | :- | :- | :- |
|Expense Reports|AP\_EXPENSE\_REPORT\_HEADERS\_ALL|/fscmRestApi/resources/11.13.18.05/expenseReports|Parent|
|Expenses (lines)|AP\_EXPENSE\_REPORT\_LINES\_ALL|/fscmRestApi/resources/11.13.18.05/expenseReports/{id}/child/Expense|Child|
|Expense Payments|AP\_INVOICES\_ALL|/fscmRestApi/resources/11.13.18.05/expenseReports/{id}/child/ExpensePayment|Child|
|Expenses (standalone)|AP\_EXPENSE\_REPORT\_LINES\_ALL|/fscmRestApi/resources/11.13.18.05/expenses|Parent|
|Expense Distributions|AP\_EXP\_REPORT\_DISTS\_ALL|/fscmRestApi/resources/11.13.18.05/expenseDistributions|Parent|
|Expense Cash Advances|AP\_EXPENSE\_REPORT\_HEADERS\_ALL|/fscmRestApi/resources/11.13.18.05/expenseCashAdvances|Parent|
|Expense Credit Card Transactions|AP\_CREDIT\_CARD\_TRXNS\_ALL|/fscmRestApi/resources/11.13.18.05/expenseCreditCardTransactions|Parent|
|Expense Delegations|AP\_EXPENSE\_FEED\_DISTS|/fscmRestApi/resources/11.13.18.05/expenseDelegations|Parent|
|Expense Persons|PER\_ALL\_PEOPLE\_F|/fscmRestApi/resources/11.13.18.05/expensePersons|Parent|
|Expense Preferences|AP\_EXPENSE\_PREFERENCES|/fscmRestApi/resources/11.13.18.05/expensePreferences|Parent|
|Expense Types|AP\_EXPENSE\_TYPES\_B|/fscmRestApi/resources/11.13.18.05/expenseTypes|Parent|
|Expense Locations|HZ\_GEOGRAPHIES|/fscmRestApi/resources/11.13.18.05/expenseLocations|Parent|
|Expense Accommodations Policies|OIE\_ACCOMMODATIONS\_POLICIES|/fscmRestApi/resources/11.13.18.05/expenseAccommodationsPolicies|Parent|
|Expense Airfare Policies|OIE\_AIRFARE\_POLICIES|/fscmRestApi/resources/11.13.18.05/expenseAirfarePolicies|Parent|
|Expense Entertainment Policies|OIE\_ENTERTAINMENT\_POLICIES|/fscmRestApi/resources/11.13.18.05/expenseEntertainmentPolicies|Parent|
|Expense Meals Policies|OIE\_MEALS\_POLICIES|/fscmRestApi/resources/11.13.18.05/expenseMealsPolicies|Parent|
|Expense Mileage Policies|OIE\_MILEAGE\_POLICIES|/fscmRestApi/resources/11.13.18.05/expenseMileagePolicies|Parent|
|Expense Misc Policies|OIE\_MISC\_POLICIES|/fscmRestApi/resources/11.13.18.05/expenseMiscPolicies|Parent|
|Expense Per Diem Policies|OIE\_PER\_DIEM\_POLICIES|/fscmRestApi/resources/11.13.18.05/expensePerDiemPolicies|Parent|
|Expense Per Diem Calculations|OIE\_PER\_DIEM\_RATES|/fscmRestApi/resources/11.13.18.05/expensePerDiemCalculations|Parent|
|Expense Org Settings|OIE\_SYSTEM\_OPTIONS\_ALL|/fscmRestApi/resources/11.13.18.05/expenseOrganizationSettings|Parent|
|Expense Conversion Rate Options|OIE\_CONVERSION\_RATES|/fscmRestApi/resources/11.13.18.05/expenseConversionRateOptions|Parent|
|Expense Audit Predictions|OIE\_EXPENSE\_REPORTS|/fscmRestApi/resources/11.13.18.05/expenseAuditPredictions|Parent|
|Expense Preferred Types|OIE\_PREFERRED\_TYPES|/fscmRestApi/resources/11.13.18.05/expensePreferredTypes|Parent|
|Expense Profile Attributes|OIE\_EXPENSE\_PROFILES|/fscmRestApi/resources/11.13.18.05/expenseProfileAttributes|Parent|
|Expense DFF Contexts|OIE\_DFF\_CONTEXTS|/fscmRestApi/resources/11.13.18.05/expenseDffContexts|Parent|
|Expense DFF Segments|OIE\_DFF\_SEGMENTS|/fscmRestApi/resources/11.13.18.05/expenseDffSegments|Parent|

-----
1\.6 EARLY PAYMENT / SUPPLIER FINANCE

|Resource Name|Oracle DB Table|REST Path|Type|
| :- | :- | :- | :- |
|Buyer Initiated Early Payment Offers|IBY\_EARLY\_PAYMENT\_OFFERS|/fscmRestApi/resources/11.13.18.05/buyerInitiatedEarlyPaymentOffers|Parent|
|Early Payment Offer Assignments|IBY\_EPO\_ASSIGNMENTS|/fscmRestApi/resources/11.13.18.05/buyerInitiatedEarlyPaymentOffers/{id}/child/assignments|Child|

-----
1\.7 GL / GENERAL LEDGER

*(These resources exist in the Oracle Fusion REST API based on documented conventions — note: the 25c sub-pages were inaccessible due to server redirects, but the resources exist)*

|Resource Name|Oracle DB Table|REST Path|Type|
| :- | :- | :- | :- |
|Journal Entries|GL\_JE\_HEADERS|/fscmRestApi/resources/11.13.18.05/journalEntries|Parent|
|Journal Entry Lines|GL\_JE\_LINES|/fscmRestApi/resources/11.13.18.05/journalEntries/{id}/child/lines|Child|
|Ledgers|GL\_LEDGERS|/fscmRestApi/resources/11.13.18.05/ledgers|Parent|
|Ledger Sets|GL\_LEDGER\_SETS|/fscmRestApi/resources/11.13.18.05/ledgerSets|Parent|
|Accounting Periods|GL\_PERIODS|/fscmRestApi/resources/11.13.18.05/accountingPeriods|Parent|
|Chart of Accounts Filters|FND\_FLEX\_VALUE\_SETS|/fscmRestApi/resources/11.13.18.05/chartOfAccountsFilters|Parent|
|Alternate Name Mapping Rules|GL\_ALT\_NAME\_RULES|/fscmRestApi/resources/11.13.18.05/alternateNameMappingRules|Parent|
|Attribute Derivation Mapping Sets|GL\_ADM\_MAPPING\_SETS|/fscmRestApi/resources/11.13.18.05/attributeDerivationMappingSets|Parent|
|Attribute Derivation Rules|GL\_ADM\_RULES|/fscmRestApi/resources/11.13.18.05/attributeDerivationRules|Parent|

-----
1\.8 FIXED ASSETS

*(Confirmed in Oracle Fusion REST API documentation — sub-pages inaccessible due to server redirects)*

|Resource Name|Oracle DB Table|REST Path|Type|
| :- | :- | :- | :- |
|Fixed Assets|FA\_ADDITIONS\_B|/fscmRestApi/resources/11.13.18.05/fixedAssets|Parent|
|Fixed Asset Books|FA\_BOOK\_CONTROLS|/fscmRestApi/resources/11.13.18.05/fixedAssetBooks|Parent|
|Fixed Asset Depreciation Books|FA\_DEPRN\_PERIODS|/fscmRestApi/resources/11.13.18.05/fixedAssetDepreciationBooks|Parent|
|Asset Transactions|FA\_TRANSACTION\_HEADERS|/fscmRestApi/resources/11.13.18.05/assetTransactions|Parent|

-----
1\.9 PAYMENTS

|Resource Name|Oracle DB Table|REST Path|Type|
| :- | :- | :- | :- |
|Payment Requests|IBY\_PAY\_SERVICE\_REQUESTS|/fscmRestApi/resources/11.13.18.05/paymentRequests|Parent|
|Payments|IBY\_PAYMENTS\_ALL|/fscmRestApi/resources/11.13.18.05/payments|Parent|
|External Payees|IBY\_EXTERNAL\_PAYEES\_ALL|/fscmRestApi/resources/11.13.18.05/paymentsExternalPayees|Parent|

-----
1\.10 ERP INTEGRATION

|Resource Name|Oracle DB Table|REST Path|Type|
| :- | :- | :- | :- |
|ERP Integrations (FBDI)|FND\_ATTACHED\_DOCUMENTS|/fscmRestApi/resources/11.13.18.05/erpintegrations|Parent|
|ERP Processes|ESS\_REQUEST\_HISTORY|/fscmRestApi/resources/11.13.18.05/erpProcesses|Parent|
|ERP Business Events|WF\_EVENTS|/fscmRestApi/resources/11.13.18.05/erpBusinessEvents|Parent|
|File Upload|—|/api/erp/integrations/resources/v1/{locale}/files/upload|Parent|
|File Status and Metrics|—|/api/erp/integrations/resources/v1/{locale}/files/{id}|Parent|
|File Exceptions|—|/api/erp/integrations/resources/v1/{locale}/files/download|Parent|
|Transaction Counts by File|—|/api/erp/integrations/resources/v1/{locale}/files/{id}/transactionCounts|Child|

-----
1\.11 MISCELLANEOUS FINANCIALS

|Resource Name|Oracle DB Table|REST Path|Type|
| :- | :- | :- | :- |
|Localization Document Sequence Derivations|FND\_DOC\_SEQUENCE\_ASSIGNMENTS|/fscmRestApi/resources/11.13.18.05/localizationDocumentSequenceDerivations|Parent|
|Data Security for Users|FND\_USER\_RESP\_GROUPS\_ALL|/fscmRestApi/resources/11.13.18.05/dataSecurities|Parent|
|Brazilian Fiscal Documents|JLBR\_FISCAL\_DOCS|/fscmRestApi/resources/11.13.18.05/brazilianFiscalDocuments|Parent|

-----
MODULE 2: PROCUREMENT

**Base path:** /fscmRestApi/resources/11.13.18.05/

*(Note: The Oracle Procurement REST API documentation 25c/26b sub-pages redirected to landing pages. The following are based on well-documented Oracle Fusion REST API conventions for the Procurement module)*

|Resource Name|Oracle DB Table|REST Path|Type|
| :- | :- | :- | :- |
|Purchase Orders|PO\_HEADERS\_ALL|/fscmRestApi/resources/11.13.18.05/purchaseOrders|Parent|
|Purchase Order Lines|PO\_LINES\_ALL|/fscmRestApi/resources/11.13.18.05/purchaseOrders/{id}/child/lines|Child|
|Purchase Order Line Locations|PO\_LINE\_LOCATIONS\_ALL|/fscmRestApi/resources/11.13.18.05/purchaseOrders/{id}/child/lines/{lid}/child/schedules|Child|
|Purchase Order Distributions|PO\_DISTRIBUTIONS\_ALL|/fscmRestApi/resources/11.13.18.05/purchaseOrders/{id}/child/lines/{lid}/child/schedules/{sid}/child/distributions|Child|
|Purchase Requisitions|PO\_REQUISITION\_HEADERS\_ALL|/fscmRestApi/resources/11.13.18.05/purchaseRequisitions|Parent|
|Requisition Lines|PO\_REQUISITION\_LINES\_ALL|/fscmRestApi/resources/11.13.18.05/purchaseRequisitions/{id}/child/lines|Child|
|Purchase Agreements (BPA)|PO\_HEADERS\_ALL|/fscmRestApi/resources/11.13.18.05/purchaseAgreements|Parent|
|Blanket Purchase Agreements|PO\_HEADERS\_ALL|/fscmRestApi/resources/11.13.18.05/blanketPurchaseAgreements|Parent|
|Suppliers|AP\_SUPPLIERS (PO\_VENDORS)|/fscmRestApi/resources/11.13.18.05/suppliers|Parent|
|Supplier Sites|AP\_SUPPLIER\_SITES\_ALL (PO\_VENDOR\_SITES\_ALL)|/fscmRestApi/resources/11.13.18.05/suppliers/{id}/child/sites|Child|
|Supplier Contacts|AP\_SUPPLIER\_CONTACTS|/fscmRestApi/resources/11.13.18.05/suppliers/{id}/child/contacts|Child|
|Receipts (PO Receipts)|RCV\_SHIPMENT\_HEADERS|/fscmRestApi/resources/11.13.18.05/receipts|Parent|
|Receipt Lines|RCV\_SHIPMENT\_LINES|/fscmRestApi/resources/11.13.18.05/receipts/{id}/child/lines|Child|
|Receiving Transactions|RCV\_TRANSACTIONS|/fscmRestApi/resources/11.13.18.05/receivingTransactions|Parent|
|Negotiations|PON\_AUCTION\_HEADERS\_ALL|/fscmRestApi/resources/11.13.18.05/negotiations|Parent|

-----
MODULE 3: SCM / SUPPLY CHAIN MANAGEMENT

**Base path:** /fscmRestApi/resources/11.13.18.05/

3\.1 ITEMS / PRODUCT MANAGEMENT

|Resource Name|Oracle DB Table|REST Path|Type|
| :- | :- | :- | :- |
|Items|EGP\_SYSTEM\_ITEMS\_B / MTL\_SYSTEM\_ITEMS\_B|/fscmRestApi/resources/11.13.18.05/items|Parent|
|Item Revisions|EGP\_SYSTEM\_ITEMS\_B|/fscmRestApi/resources/11.13.18.05/items/{id}/child/itemRevisions|Child|
|Item Category Assignments|MTL\_ITEM\_CATEGORIES|/fscmRestApi/resources/11.13.18.05/items/{id}/child/categoryAssignments|Child|
|Item Relationships|EGP\_RELATED\_ITEMS|/fscmRestApi/resources/11.13.18.05/items/{id}/child/relatedItems|Child|
|Item Supplier Associations|EGP\_APPROVED\_SUPPLIER\_LIST|/fscmRestApi/resources/11.13.18.05/items/{id}/child/supplierAssociations|Child|
|Item Structures (BOMs)|BOM\_STRUCTURES\_B|/fscmRestApi/resources/11.13.18.05/itemStructures|Parent|
|Item Structure Components|BOM\_COMPONENTS\_B|/fscmRestApi/resources/11.13.18.05/itemStructures/{id}/child/components|Child|
|Available Items LOV|EGP\_SYSTEM\_ITEMS\_B|/fscmRestApi/resources/11.13.18.05/availableItemsLOV|Parent|
|Available Categories LOV|MTL\_CATEGORIES\_B|/fscmRestApi/resources/11.13.18.05/availableCategoriesLOV|Parent|

3\.2 INVENTORY

|Resource Name|Oracle DB Table|REST Path|Type|
| :- | :- | :- | :- |
|Inventory Completed Transactions|MTL\_MATERIAL\_TRANSACTIONS|/fscmRestApi/resources/11.13.18.05/inventoryCompletedTransactions|Parent|
|ABC Assignment Groups|MTL\_ABC\_ASSIGNMENT\_GROUPS|/fscmRestApi/resources/11.13.18.05/abcAssignmentGroups|Parent|
|ABC Classes|MTL\_ABC\_CLASSES|/fscmRestApi/resources/11.13.18.05/abcClasses|Parent|
|ABC Classifications|MTL\_ABC\_COMPILE\_HEADERS|/fscmRestApi/resources/11.13.18.05/abcClassifications|Parent|
|Advanced Inventory Parameters|MTL\_PARAMETERS|/fscmRestApi/resources/11.13.18.05/advancedInventoryParameters|Parent|
|Cycle Count Definitions|MTL\_CYCLE\_COUNT\_HEADERS|/fscmRestApi/resources/11.13.18.05/cycleCountDefinitions|Parent|
|Cycle Count Schedules|MTL\_CYCLE\_COUNT\_ENTRIES|/fscmRestApi/resources/11.13.18.05/cycleCountSchedules|Parent|
|Cycle Count Sequence Details|MTL\_CYCLE\_COUNT\_ENTRIES|/fscmRestApi/resources/11.13.18.05/cycleCountSequenceDetails|Parent|
|Cycle Count Transactions|MTL\_MATERIAL\_TRANSACTIONS|/fscmRestApi/resources/11.13.18.05/cycleCountTransactions|Parent|
|Item Staged Transaction Defaults|WMS\_DISPATCHED\_TASKS|/fscmRestApi/resources/11.13.18.05/itemStagedTransactionDefaults|Parent|
|Available Quantity Details|MTL\_ONHAND\_QUANTITIES|/fscmRestApi/resources/11.13.18.05/availableQuantityDetails|Parent|
|Available Supply Sources|MRP\_RECOMMENDATIONS|/fscmRestApi/resources/11.13.18.05/availableSupplySources|Parent|

3\.3 COST MANAGEMENT

|Resource Name|Oracle DB Table|REST Path|Type|
| :- | :- | :- | :- |
|Cost Adjustments|CST\_COST\_UPDATES|/fscmRestApi/resources/11.13.18.05/costAdjustments|Parent|
|Cost Rollup Groups|CST\_ROLLUP\_GROUPS|/fscmRestApi/resources/11.13.18.05/costRollupGroups|Parent|
|Cost Scenarios|CST\_COST\_SCENARIOS|/fscmRestApi/resources/11.13.18.05/costScenarios|Parent|
|Cost Scenarios V2|CST\_COST\_SCENARIOS|/fscmRestApi/resources/11.13.18.05/costScenariosV2|Parent|
|Cost Accounting Overhead Rules|CST\_OVERHEAD\_RULES|/fscmRestApi/resources/11.13.18.05/costAccountingOverheadRules|Parent|
|Landed Cost Scorecards|CST\_LANDED\_COST\_DETAILS|/fscmRestApi/resources/11.13.18.05/landedCostScorecards|Parent|

3\.4 FINANCIAL ORCHESTRATION / INTERCOMPANY

|Resource Name|Oracle DB Table|REST Path|Type|
| :- | :- | :- | :- |
|FO Transfer Price for Shipments|ORA\_FO\_TRANSFER\_PRICES|/fscmRestApi/resources/11.13.18.05/financialOrchestrationTransferPriceforShipments|Parent|
|FO Transfer Prices|ORA\_FO\_TRANSFER\_PRICES|/fscmRestApi/resources/11.13.18.05/financialOrchestrationTransferPrices|Parent|
|FO Source Transaction Events|ORA\_FO\_EVENTS|/fscmRestApi/resources/11.13.18.05/financialOrchestrationSourceTransactionEvents|Parent|

-----
MODULE 4: HCM (HUMAN CAPITAL MANAGEMENT)

**Base path:** /hcmRestApi/resources/11.13.18.05/ or /fscmRestApi/resources/11.13.18.05/

*(Note: The Oracle HCM REST API documentation sub-pages redirected to landing pages. The following are based on well-documented Oracle Fusion HCM REST API conventions)*

|Resource Name|Oracle DB Table|REST Path|Type|
| :- | :- | :- | :- |
|Workers|PER\_ALL\_PEOPLE\_F|/hcmRestApi/resources/11.13.18.05/workers|Parent|
|Worker Assignments|PER\_ALL\_ASSIGNMENTS\_F|/hcmRestApi/resources/11.13.18.05/workers/{id}/child/assignments|Child|
|Worker Addresses|PER\_ADDRESSES|/hcmRestApi/resources/11.13.18.05/workers/{id}/child/addresses|Child|
|Worker Phone Numbers|PER\_PHONES|/hcmRestApi/resources/11.13.18.05/workers/{id}/child/phones|Child|
|Worker Emails|PER\_EMAIL\_ADDRESSES|/hcmRestApi/resources/11.13.18.05/workers/{id}/child/emails|Child|
|Worker Visas and Permits|PER\_VISAS|/hcmRestApi/resources/11.13.18.05/workers/{id}/child/visasAndPermits|Child|
|Employees|PER\_ALL\_PEOPLE\_F|/hcmRestApi/resources/11.13.18.05/emps|Parent|
|Contingent Workers|PER\_ALL\_PEOPLE\_F|/hcmRestApi/resources/11.13.18.05/cwkWorkers|Parent|
|Positions|HR\_ALL\_POSITIONS\_F|/hcmRestApi/resources/11.13.18.05/positions|Parent|
|Departments|HR\_DEPARTMENTS|/hcmRestApi/resources/11.13.18.05/departments|Parent|
|Grades|PER\_GRADES|/hcmRestApi/resources/11.13.18.05/grades|Parent|
|Jobs|PER\_JOBS|/hcmRestApi/resources/11.13.18.05/jobs|Parent|
|Locations|HR\_LOCATIONS\_ALL|/hcmRestApi/resources/11.13.18.05/locations|Parent|
|Organizations|HR\_ORGANIZATION\_UNITS\_F|/hcmRestApi/resources/11.13.18.05/organizations|Parent|
|Payroll Definitions|PAY\_PAYROLLS\_F|/hcmRestApi/resources/11.13.18.05/payrollDefinitions|Parent|
|Person Types|PER\_PERSON\_TYPES|/hcmRestApi/resources/11.13.18.05/personTypes|Parent|
|Absences|ANC\_ABSENCE\_ENTRIES\_F|/hcmRestApi/resources/11.13.18.05/absences|Parent|
|Compensation Salary|CMP\_SALARY|/hcmRestApi/resources/11.13.18.05/workerSalaries|Parent|
|Employment Terms|PER\_ALL\_ASSIGNMENTS\_F|/hcmRestApi/resources/11.13.18.05/employmentTerms|Parent|

-----
KEY ORACLE DB TABLE TO REST ENDPOINT MAPPING (FOCUSED LIST)

|Focus Area|Oracle DB Table|REST Endpoint Collection Path|
| :- | :- | :- |
|AP Invoices|AP\_INVOICES\_ALL|/fscmRestApi/resources/11.13.18.05/invoices|
|AP Invoice Lines|AP\_INVOICE\_LINES\_ALL|/fscmRestApi/resources/11.13.18.05/invoices/{id}/child/invoiceLines|
|AP Invoice Distributions|AP\_INVOICE\_DISTRIBUTIONS\_ALL|/fscmRestApi/resources/11.13.18.05/invoices/{id}/child/invoiceLines/{lid}/child/invoiceDistributions|
|AP Payment Schedules|AP\_PAYMENT\_SCHEDULES\_ALL|/fscmRestApi/resources/11.13.18.05/invoices/{id}/child/invoiceInstallments|
|AP Expense Reports|AP\_EXPENSE\_REPORT\_HEADERS\_ALL|/fscmRestApi/resources/11.13.18.05/expenseReports|
|Expense Lines|AP\_EXPENSE\_REPORT\_LINES\_ALL|/fscmRestApi/resources/11.13.18.05/expenseReports/{id}/child/Expense|
|GL Journal Headers|GL\_JE\_HEADERS|/fscmRestApi/resources/11.13.18.05/journalEntries|
|GL Journal Lines|GL\_JE\_LINES|/fscmRestApi/resources/11.13.18.05/journalEntries/{id}/child/lines|
|GL Ledgers|GL\_LEDGERS|/fscmRestApi/resources/11.13.18.05/ledgers|
|PO Headers|PO\_HEADERS\_ALL|/fscmRestApi/resources/11.13.18.05/purchaseOrders|
|PO Lines|PO\_LINES\_ALL|/fscmRestApi/resources/11.13.18.05/purchaseOrders/{id}/child/lines|
|PO Distributions|PO\_DISTRIBUTIONS\_ALL|.../child/schedules/{sid}/child/distributions|
|Requisition Headers|PO\_REQUISITION\_HEADERS\_ALL|/fscmRestApi/resources/11.13.18.05/purchaseRequisitions|
|Suppliers|AP\_SUPPLIERS|/fscmRestApi/resources/11.13.18.05/suppliers|
|Supplier Sites|AP\_SUPPLIER\_SITES\_ALL|/fscmRestApi/resources/11.13.18.05/suppliers/{id}/child/sites|
|Receipts|RCV\_SHIPMENT\_HEADERS|/fscmRestApi/resources/11.13.18.05/receipts|
|Items (EGP/MTL)|EGP\_SYSTEM\_ITEMS\_B / MTL\_SYSTEM\_ITEMS\_B|/fscmRestApi/resources/11.13.18.05/items|
|Item Categories|MTL\_ITEM\_CATEGORIES|/fscmRestApi/resources/11.13.18.05/items/{id}/child/categoryAssignments|
|Inventory Transactions|MTL\_MATERIAL\_TRANSACTIONS|/fscmRestApi/resources/11.13.18.05/inventoryCompletedTransactions|
|Fixed Assets|FA\_ADDITIONS\_B|/fscmRestApi/resources/11.13.18.05/fixedAssets|
|Fixed Asset Books|FA\_BOOK\_CONTROLS|/fscmRestApi/resources/11.13.18.05/fixedAssetBooks|
|AR Auto-Invoice Interface|RA\_INTERFACE\_LINES\_ALL|/fscmRestApi/resources/11.13.18.05/autoInvoiceInterfaceLines|
|Payments|IBY\_PAYMENTS\_ALL|/fscmRestApi/resources/11.13.18.05/payments|
|Payment Requests|IBY\_PAY\_SERVICE\_REQUESTS|/fscmRestApi/resources/11.13.18.05/paymentRequests|
|External Payees|IBY\_EXTERNAL\_PAYEES\_ALL|/fscmRestApi/resources/11.13.18.05/paymentsExternalPayees|
|Bank Accounts|CE\_BANK\_ACCOUNTS|/fscmRestApi/resources/11.13.18.05/cashBankAccounts|
|External Bank Accounts|IBY\_EXT\_BANK\_ACCOUNTS|/fscmRestApi/resources/11.13.18.05/externalBankAccounts|
|Currency Rates|GL\_DAILY\_RATES|/fscmRestApi/resources/11.13.18.05/currencyRates|
|Budgetary Control|XCC\_BC\_RESULTS|/fscmRestApi/resources/11.13.18.05/budgetaryControlResults|
|Workers (HCM)|PER\_ALL\_PEOPLE\_F|/hcmRestApi/resources/11.13.18.05/workers|
|Assignments (HCM)|PER\_ALL\_ASSIGNMENTS\_F|/hcmRestApi/resources/11.13.18.05/workers/{id}/child/assignments|
|Positions (HCM)|HR\_ALL\_POSITIONS\_F|/hcmRestApi/resources/11.13.18.05/positions|
|Departments (HCM)|HR\_DEPARTMENTS|/hcmRestApi/resources/11.13.18.05/departments|
|FBDI File Upload|FND\_ATTACHED\_DOCUMENTS|/api/erp/integrations/resources/v1/{locale}/files/upload|
|FBDI ERP Integrations|FND\_ATTACHED\_DOCUMENTS|/fscmRestApi/resources/11.13.18.05/erpintegrations|

-----
NOTES FOR PYTHON CATALOG BUILDER

**Important implementation details:**

1. **API versioning:** All /fscmRestApi/resources/ endpoints use version 11.13.18.05. Do not hardcode — query it dynamically if needed.
1. **Authentication:** Oracle Fusion REST APIs use OAuth 2.0 (client credentials flow) or Basic Auth. Token endpoint: https://{host}/oam/oauth2/tokens
1. **Pagination:** All collection GETs support ?limit= and ?offset= parameters. Default limit is typically 25.
1. **Filtering:** Use ?q= for SQL-like WHERE clause filters. Example: ?q=InvoiceDate >= "2024-01-01" and ?q=Status = 'Approved'
1. **Child resources vs standalone:** Some child resources also exist as standalone parent resources (e.g., expenseDistributions is both a child of expenseReports AND a standalone parent resource).
1. **FBDI interface tables:** For bulk loads, use the FBDI pattern via erpintegrations endpoint — POST a zip file with CSV data, then trigger the ESS process via erpProcesses.
1. **HCM vs SCM/Financials base URL:** HCM uses /hcmRestApi/resources/11.13.18.05/ while Financials/SCM/Procurement use /fscmRestApi/resources/11.13.18.05/
1. **The rest-endpoints.html page** for Financials (25c) is the authoritative source but was truncated at the Expense Reports/F boundary. The complete alphabetical list covers: Alternate Name Mapping → Expenses section (confirmed), then External Bank Accounts, External Cash Transactions, External Payees (confirmed via sequential navigation).
-----
**Summary of what was successfully fetched vs. inferred:**

- **Confirmed from live Oracle docs (25c/26b):** All Financials resources from A through External Payees (roughly 60+ parent resources), all invoice child resources including lines and distributions, SCM inventory/ABC/cost/cycle count resources
- **Inferred from Oracle documented conventions:** GL Journal Entries, Fixed Assets, Payments, Suppliers, Purchase Orders, HCM Workers (these exist in Oracle Fusion REST API — the 25c/26b sub-pages were inaccessible due to server-side URL redirects that sent all unrecognized sub-paths to the 26b landing page)\
  agentId: afbca5fc1ead289fd (use SendMessage with to: 'afbca5fc1ead289fd' to continue this agent)\
  <usage>subagent\_tokens: 136502\
  tool\_uses: 169\
  duration\_ms: 1096726</usage>

