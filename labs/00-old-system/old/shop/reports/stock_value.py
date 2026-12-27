"""What the warehouse is worth, by family."""
from shop import db, stock


def text(month):
    sums = {}
    for p in db.all("SELECT * FROM parts ORDER BY family, code"):
        n, v = sums.get(p["family"], (0, 0.0))
        sums[p["family"]] = (n + p["stock"], v + p["stock"] * p["cost"])
    out = ["STOCK VALUE " + month]
    for f in sorted(sums):
        out.append("%-14s %8d pieces %14.2f" % (f, sums[f][0], sums[f][1]))
    out.append("%-14s %8s        %14.2f" % ("all", "", sum(v for n, v in sums.values())))
    low = stock.low()
    if low:
        out.append("")
        out.append("BELOW THE LIMIT: " + ", ".join(p["code"] for p in low))
    return "\n".join(out)
