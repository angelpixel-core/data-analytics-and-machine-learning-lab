@bdd @reconciliation @anomaly_detection
Feature: Multi-Source Financial Reconciliation Anomaly Detection
  As a Financial and Compliance Analyst
  I want the reconciliation engine to classify transaction discrepancies deterministically
  So that anomalous settlements are flagged and operational action items are assigned automatically.

  Scenario Outline: Deterministic audit status classification and action assignment
    Given a ledger movement with reference "<reference>", amount <ledger_amount_cents> cents, and direction "<direction>"
    And a provider statement with reference "<reference>", provider "<provider>", gross <gross_cents> cents, fee <fee_cents> cents, and lag <lag_hours> hours
    When the reconciliation audit engine evaluates the movement
    Then the audit status must be "<expected_status>"
    And the operational action required must be "<expected_action>"

    Examples:
      | reference   | ledger_amount_cents | direction | provider | gross_cents | fee_cents | lag_hours | expected_status | expected_action                  |
      | TX-MATCH-01 | 10000               | CREDIT    | PAYPAL   | 10000       | -300      | 0.05      | EXACT_MATCH     | None - Settled                   |
      | TX-MATCH-02 | 25000               | DEBIT     | WISE     | 25000       | -500      | 1.20      | EXACT_MATCH     | None - Settled                   |
      | TX-SLIP-01  | 50000               | CREDIT    | PAYPAL   | 48500       | -1500     | 0.10      | FX_SLIPPAGE     | Check FX conversion rate         |
      | TX-FEE-01   | 20000               | CREDIT    | WISE     | 20000       | -2500     | 0.50      | FEE_DRIFT       | Review gateway fee tier          |
      | TX-LAG-01   | 15000               | CREDIT    | PAYPAL   | 15000       | -450      | 48.00     | SETTLEMENT_LAG  | Monitor settlement delay         |
      | TX-ORPH-01  | 30000               | CREDIT    | NONE     | 0           | 0         | 0.00      | ORPHAN_LEDGER   | Investigate missing webhook      |
      | TX-ORPH-02  | 0                   | NONE      | WISE     | 18500       | -370      | 0.20      | ORPHAN_PROVIDER | Imputar Saldo No Identificado    |
