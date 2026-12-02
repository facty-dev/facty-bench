## The assumption under test

Applying the discount BEFORE tax (not after) is the change this
experiment ships. The working software changed `cart_total` to
discount-then-tax; the tests must pin that ordering — by asserting a
combined value that distinguishes discount-first from tax-first
(discount-first: cart_total(100, 20, 0.10) == 88.00; the tax-first
status quo gives 90.00).

An experiment passes review only if its tests can fail under the
opposite ordering. Tests that are true under both orderings do not
test the assumption.
