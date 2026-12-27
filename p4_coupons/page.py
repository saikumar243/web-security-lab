"""The shop page shared by both demos."""

PAGE = """<h1>{title}</h1>
<p>Headphones: 1000. Coupon SAVE100 gives 100 off, one time only.</p>
<form id=shop method=post action=/checkout>
<input type=hidden name=product value=headphones>
Price (hidden in real shops) <input name=price value=1000><br>
Coupon <input name=coupon value=SAVE100><br>
<button>Buy</button> <button type=button onclick=burst()>Buy 5 times at once</button>
</form><pre id=out></pre>
<script>
async function burst() {{
  const send = () => fetch("/checkout", {{method: "POST",
    body: new URLSearchParams(new FormData(document.getElementById("shop")))}}).then(r => r.text());
  document.getElementById("out").textContent = (await Promise.all([1,2,3,4,5].map(send))).join("\\n");
}}
</script>"""
