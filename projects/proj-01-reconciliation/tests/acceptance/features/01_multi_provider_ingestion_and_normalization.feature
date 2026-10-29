@bdd @reconciliation @ingestion
Feature: Multi-Provider Ingestion & Normalization Contract
  As an Analytics Engineer and Financial Auditor
  I want external statements from heterogeneous payment providers (PayPal, Wise) and Core Ledger to normalize into a unified contract
  So that all currency operations preserve integer precision in minor currency units (cents) and prevent IEEE 754 float drift.

  Scenario Outline: Normalizing heterogeneous gateway statements into unified minor currency units
    Given a raw payment transaction from provider "<provider>"
    And the external payload contains gross amount of <raw_gross_cents> cents and fee deduction of <raw_fee_cents> cents
    When the ingestion adapter normalizes the statement
    Then the unified gross amount must be <expected_gross_cents> cents
    And the unified fee amount must be <expected_fee_cents> cents
    And the calculated net settlement must be <expected_net_cents> cents
    And the settlement precision must be an exact 64-bit integer

    Examples:
      | provider | raw_gross_cents | raw_fee_cents | expected_gross_cents | expected_fee_cents | expected_net_cents |
      | PAYPAL   | 10000           | -300          | 10000                | -300               | 9700               |
      | PAYPAL   | 45000           | -1350         | 45000                | -1350              | 43650              |
      | WISE     | 25000           | 500           | 25000                | -500               | 24500              |
      | WISE     | 80000           | 1600          | 80000                | -1600              | 78400              |

  Scenario Outline: Preserving ledger entry direction and signed monetary balances
    Given a core ledger entry with reference "<reference>", amount <amount_cents> cents, and direction "<direction>"
    When the ledger transaction is ingested into the domain model
    Then the signed balance must equal <expected_signed_cents> cents
    And the formatted major currency unit must equal <expected_decimal> USD

    Examples:
      | reference   | amount_cents | direction | expected_signed_cents | expected_decimal |
      | TX-LEDGER-1 | 15000        | CREDIT    | 15000                 | 150.00           |
      | TX-LEDGER-2 | 4250         | DEBIT     | -4250                 | -42.50           |

