@api @regression
Feature: Order creation and promo code rules
  As a Demo Shop customer
  I want to create orders with valid quantities and promotional codes
  So that discounts and validation rules are enforced accurately

  Background:
    Given the Demo Shop API is running

  Scenario Outline: Order creation applies promo discounts and validates boundaries
    When I submit an order for product <product_id> with quantity <quantity> and promo "<promo>"
    Then the response status code should be <status>
    And the order total should match "<expected_total>"

    Examples:
      | product_id | quantity | promo     | status | expected_total |
      | 3          | 1        | NONE      | 201    | 30.0           |
      | 2          | 2        | SAVE10    | 201    | 81.0           |
      | 1          | 1        | SAVE20    | 201    | 96.0           |
      | 3          | 3        | SAVE20    | 400    | N/A            |
      | 1          | 0        | NONE      | 422    | N/A            |
      | 1          | 100      | NONE      | 422    | N/A            |
