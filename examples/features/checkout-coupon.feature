Feature: Apply a coupon code at checkout

  Scenario: Shopper applies a valid coupon
    Given a shopper has items worth $100 in the cart
    And an active coupon "SAVE10" for 10% off
    When the shopper enters coupon code "SAVE10" and presses Apply
    Then the order total is $90

  Scenario: Coupon code left empty
    Given a shopper is on the checkout page
    When the shopper presses Apply with an empty coupon code
    Then an error says a coupon code is required

  Scenario: Expired coupon is rejected
    Given an expired coupon "SUMMER24"
    When the shopper applies coupon code "SUMMER24"
    Then the error "This coupon has expired" is shown
    And the order total is unchanged

  Scenario: Coupon code with surrounding spaces
    When the shopper enters coupon code "  SAVE10 " with leading and trailing spaces
    Then the code is trimmed and applied

  Scenario: Payment declined keeps the coupon unused
    Given a coupon is applied
    When the payment is declined by the card issuer
    Then the order is not placed and the coupon is not consumed

  Scenario: Double click on Pay
    When the shopper double-clicks Pay
    Then exactly one order is created and the card is charged once
