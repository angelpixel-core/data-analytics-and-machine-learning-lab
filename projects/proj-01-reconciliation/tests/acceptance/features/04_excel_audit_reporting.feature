@bdd @reconciliation @excel_reporting
Feature: Interactive Excel Financial Audit Reporting
  As a Chief Financial Officer (CFO) and Lead External Auditor
  I want the system to export an interactive, auditable Excel workbook with live formulas
  So that back-office teams can inspect reconciliation discrepancies without manual spreadsheet assembly.

  Scenario: Compiling the institutional audit workbook with live formulas and conditional formatting
    Given a representative batch of 25 raw financial transactions
    When the Excel audit exporter compiles the workbook
    Then the generated workbook must contain the worksheets "Executive Summary" and "Ledger Reconciliation"
    And the "Executive Summary" worksheet must compute dynamic metrics using formulas "=COUNTA", "=B5-C5", and "=SUM"
    And the "Ledger Reconciliation" worksheet must evaluate row-level status via nested "=IF(" logic
    And both worksheets must contain conditional formatting rules for visual discrepancy inspection