# Bugs fixed in billing.py

Each bug was first shown by a test that failed, then fixed in its own "Fix:" commit together with that test.

| # | Function | What goes wrong | Cause in the code | Fix | How I found it |
|---|---|---|---|---|---|
| 1 | round_up_kg | `round_up_kg(2.3)` returns 2 instead of 3 | `int()` cuts off the decimal part, so it rounds down | Use `math.ceil(weight_kg)` (still with `max(..., 1)`) | The starter test `test_round_up_kg_rounds_up` failed with `assert 2 == 3` |
| 2 | chargeable_weight | `chargeable_weight(2, 40, 30, 20)` returns 2 instead of 5 | Uses `min` of actual and volumetric weight, but the rule says the higher one | Changed `min` to `max` | Test with the 4.8 kg volumetric example expected 5 and got 2 |
| 3 | parse_amount | `parse_amount("Rs 1,250")` crashes with `ValueError: invalid literal for int()` | The comma is never removed before `int()` | Added `.replace(",", "")` | Test raised a traceback pointing at `int(cleaned)` |
| 4 | discount_percent | Exactly Rs 5,000 gets 0% and exactly Rs 20,000 gets 5% | `>` excludes the slab amount, but the rule says "from Rs 5,000 (included)" | Changed `>` to `>=` | Parametrized test on 4999 / 5000 / 19999 / 20000 failed for 5000 and 20000 |
| 5 | add_line | A second call with no list returns 2 lines instead of 1 | Mutable default argument `lines=[]` is created once and shared by every call | Default `lines=None`, then `lines = []` inside the function | Test calling add_line twice got both invoice lines back |
| 6 | invoice_total | `invoice_total([3000, 2500])` gives subtotal 2500 instead of 5500 | `range(1, len(lines))` starts at index 1 and skips the first line | Loop `for line in lines` over every line | Test expected subtotal 5500 and got 2500 |
