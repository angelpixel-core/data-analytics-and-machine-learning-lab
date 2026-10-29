@bdd @reconciliation @finops
Feature: FinOps SLA Guardrails & Real-Time Incident Response
  As a FinOps Engineer and Head of Financial Operations
  I want the reconciliation engine to monitor financial SLA guardrails against declarative thresholds
  So that capital leakage breaches trigger immediate multi-channel alerting before settling cycles close.

  Scenario Outline: Evaluating batch operational health and SLA breach severity
    Given an audited reconciliation batch with <total_records> records
    And the batch achieves an STP rate of <stp_percentage> percent
    And the accumulated net reconciliation variance is <net_variance_usd> USD
    And the detected orphan ledger count is <orphan_count>
    And the fee drift share is <fee_drift_share_pct> percent
    When the FinOps guardrail evaluator executes against declarative thresholds
    Then the overall batch status must be "<expected_overall_status>"
    And the immediate paging requirement must be <expected_paging>

    Examples:
      | total_records | stp_percentage | net_variance_usd | orphan_count | fee_drift_share_pct | expected_overall_status | expected_paging |
      | 1000          | 95.0           | 500.0            | 2            | 0.5                 | PASSED                  | false           |
      | 1500          | 70.5           | 3591.44          | 41           | 7.9                 | WARNING                 | false           |
      | 1000          | 30.0           | 65000.0          | 60           | 15.0                | FAILED                  | true            |

  Scenario: Generating multi-channel webhook alert payloads for incident response
    Given a FinOps guardrail report with overall status "FAILED"
    When the multi-channel notification adapter serializes the incident payload
    Then the payload must include "slack_block_kit" formatted blocks with channel target "#finops-reconciliation-alerts"
    And the payload must include a "teams_adaptive_card" with key financial facts
    And the payload must include a "whatsapp_cloud_template" for urgent mobile broadcast

