# Bugs I fixed in billing.py

For every bug I first wrote a test that failed, then fixed the code and committed the test and the fix together.

| # | Function | What goes wrong | Cause in the code | Fix | How I found it |
|---|---|---|---|---|---|
| 1 | round_up_kg | 2.3 kg gives 2 instead of 3 | `int()` just cuts off the decimal, so it rounds down | Used `math.ceil()` to round up | The starter test failed: it expected 3 and got 2 |
| 2 | chargeable_weight | Gives 2 kg when the box is big (volume weight 4.8 kg) | It used `min`, but the rule says take the bigger weight | Changed `min` to `max` | My test expected 5 and got 2 |
| 3 | parse_amount | "Rs 1,250" crashes the program | The comma is still there when `int()` runs | Removed the comma with `.replace(",", "")` | My test showed a ValueError traceback on the `int()` line |
| 4 | discount_percent | Exactly Rs 5,000 gets no discount, exactly Rs 20,000 gets only 5% | It used `>`, so the slab amount itself was left out | Changed `>` to `>=` | My test with 4999, 5000, 19999 and 20000 failed for 5000 and 20000 |
| 5 | add_line | The second invoice also has the first invoice's line | `lines=[]` as a default is made only once and shared by every call | Used `lines=None` and make a new list inside the function | My test called add_line twice and got 2 lines back instead of 1 |
| 6 | invoice_total | The first line of the bill is not added | The loop `range(1, len(lines))` starts at 1, not 0 | Loop over every line with `for line in lines` | My test expected subtotal 5500 and got 2500 |
