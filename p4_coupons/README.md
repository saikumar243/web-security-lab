# Project 4: Shopping coupons

**Rule:** the server decides the price and whether a coupon is still free. `vulnerable/` is **deliberately insecure: never deploy it.**

```mermaid
flowchart LR
  B[Buy request] --> P[Server looks up the price] --> C{Claim coupon in one step}
  C -- won --> D[Discount given]
  C -- already used --> R[Rejected]
```

| Bug | Attack | Fix | Why it works |
|---|---|---|---|
| Price tampering | Change the price to `1` | Price kept on the server | The browser's price is ignored |
| Reuse | `save100` after `SAVE100` | One `used` flag on the coupon itself; spelling is normalised first | Every spelling points to the same row |
| Race condition | 5 requests at once | `UPDATE ... WHERE used = 0` | The database lets only one request change it |

Both apps wait 1 second during checkout so the race is easy to see.

## Live demo

1. From the repo root, **start the app first** and leave it running:
   `.\.venv\Scripts\python.exe -m p4_coupons.vulnerable.app`
2. Open http://127.0.0.1:5005 and click **Buy 5 times at once**. All five get the discount.
3. Change the coupon to `save100` and click **Buy**. It works again.
4. Change the price to `1` and click **Buy**. The total uses your price.
5. Press `Ctrl+C`, run `.\.venv\Scripts\python.exe -m p4_coupons.secure.app`, open http://127.0.0.1:5006 and repeat. Only one request gets the discount, and the price stays 1000.

Restarting an app resets the coupon.

## "Refused to connect"

Check that the app is still running, the address starts with `http://` and the port is 5005 (vulnerable) or 5006 (secure).

## Not covered

No login, per-user limits, payments, stored orders, refunds (a used coupon is never given back), CSRF protection, rate limiting or guessing of coupon codes.
