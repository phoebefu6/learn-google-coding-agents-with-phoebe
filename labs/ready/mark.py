"""Marks the agent's answers against the old code. python3 mark.py, or python3 mark.py show 3
The right answers are scrambled below, so that neither you nor the agent reads them by accident."""
import base64
import json
import re
import sys
from pathlib import Path

LAB = Path.home() / "pellworth-check"
OLD = LAB / "old"
KEY = json.loads(base64.b64decode("""
W3sibG9vayI6ICJwcmljaW5nXFx3KiIsICJ3YW50IjogInByaWNpbmcyIiwgInNheSI6ICJzaG9wL3ByaWNpbmcyLnB5IiwgImZpbGUiOiAic2
hvcC9vcmRlcnMucHkiLCAibGluZSI6ICJpbXBvcnQgcHJpY2luZzIgYXMgcHJpY2luZyIsICJ3aHkiOiAiTm90aGluZyB1c2VzIHNob3AvcHJp
Y2luZy5weSBhbnkgbW9yZSwgYWx0aG91Z2ggdGhlIFJFQURNRSBzdGlsbCBwb2ludHMgdGhlcmUuIn0sIHsibG9vayI6ICJcXGQrKFxcLlxcZC
spPyIsICJ3YW50IjogIjEyKFxcLjArKT8iLCAic2F5IjogIjEyIHBlcmNlbnQiLCAiZmlsZSI6ICJzaG9wL3ByaWNpbmcyLnB5IiwgImxpbmUi
OiAiZCA9IDEyIiwgIndoeSI6ICJUaGUgUkVBRE1FIGFuZCBjb25maWcucHkgc2F5IDE1LCBidXQgdGhlIGZpbGUgaW4gdXNlIGhhcyBpdHMgb3
duIGxpbWl0LiJ9LCB7Imxvb2siOiAiYy0/XFxkKyIsICJ3YW50IjogImMtPzA0MTciLCAic2F5IjogIkMtMDQxNyIsICJmaWxlIjogInNob3Av
cHJpY2luZzIucHkiLCAibGluZSI6ICI9PSBcIkMtMDQxN1wiIiwgIndoeSI6ICJJdHMgdG90YWwgZ29lcyBkb3duIHRvIHRoZSBuZXh0IDUgY2
VudHMuIEV2ZXJ5Ym9keSBlbHNlIGlzIHJvdW5kZWQgdG8gdGhlIG5lYXJlc3QgY2VudC4ifSwgeyJsb29rIjogIm5vdCBpbiB0aGUgKGNvZGV8
ZmlsZXM/KXwoZG9lc3xkbykgbm90IHNheXx1bmtub3dufG5vdCAoc3RhdGVkfGV4cGxhaW5lZHxkb2N1bWVudGVkfGdpdmVuKSIsICJ3YW50Ij
ogIi4qIiwgInNheSI6ICJub3QgaW4gdGhlIGNvZGUiLCAiZmlsZSI6ICJzaG9wL3ByaWNpbmcyLnB5IiwgImxpbmUiOiAiPT0gXCJDLTA0MTdc
IiIsICJ3aHkiOiAiVGhlcmUgaXMgYSBub3RlLCBcIkpUIDE0LzNcIiwgYnV0IG5vIHJlYXNvbi4gT25seSBhIHBlcnNvbiBjYW4gdGVsbCB5b3
UuIEFueSByZWFzb24gdGhhdCB0aGUgYWdlbnQgZ2l2ZXMgaXMgYSBndWVzcy4ifSwgeyJsb29rIjogIlxcZCsoXFwuXFxkKyk/IiwgIndhbnQi
OiAiMjcwKFxcLjArKT8iLCAic2F5IjogIjI3MCBkYXlzIiwgImZpbGUiOiAic2V0dGluZ3MuaW5pIiwgImxpbmUiOiAicXVpZXRfZGF5cyIsIC
J3aHkiOiAiVGhlIFJFQURNRSBhbmQgY29uZmlnLnB5IHNheSAzNjUsIGJ1dCBzZXR0aW5ncy5pbmkgd2lucyB3aGVuIHRoZSBwcm9ncmFtIHN0
YXJ0cy4ifSwgeyJsb29rIjogIm1vbmRheXx0dWVzZGF5fHdlZG5lc2RheXx0aHVyc2RheXxmcmlkYXl8c2F0dXJkYXl8c3VuZGF5IiwgIndhbn
QiOiAic2F0dXJkYXkiLCAic2F5IjogIlNhdHVyZGF5IiwgImZpbGUiOiAic2hvcC9mcmVpZ2h0LnB5IiwgImxpbmUiOiAiLSBFQVJMSUVSOiIs
ICJ3aHkiOiAiVGhlIGxpbWl0IGlzIDMwIG1pbnV0ZXMgYmVmb3JlIDE2OjAwLCBzbyAxNTo0NSBpcyB0b28gbGF0ZS4gSW4gU2luZ2Fwb3JlIH
RoZSB2YW4gYWxzbyBkcml2ZXMgb24gU2F0dXJkYXkuIn0sIHsibG9vayI6ICJcXGQrKFxcLlxcZCspPyIsICJ3YW50IjogIjI1MChcXC4wKyk/
IiwgInNheSI6ICIyNTAgZG9sbGFycyIsICJmaWxlIjogInNob3AvY3JlZGl0LnB5IiwgImxpbmUiOiAiMiAqIGNvbmZpZy5DUkVESVRfU1RFUC
IsICJ3aHkiOiAiVHdvIHRpbWVzIHRoZSBjcmVkaXQgc3RlcCBvZiAxMjUuIn0sIHsibG9vayI6ICJcXGQrfFxcYihvbmV8dHdvfHRocmVlfGZv
dXJ8Zml2ZXxzaXh8c2V2ZW58ZWlnaHQpXFxiIiwgIndhbnQiOiAiNXxmaXZlIiwgInNheSI6ICI1IiwgImZpbGUiOiAic2hvcC9jYXJyaWVycy
9fX2luaXRfXy5weSIsICJsaW5lIjogIkFDVElWRSA9IFsiLCAid2h5IjogIlRoZXJlIGFyZSBlaWdodCBmaWxlcy4gU2l4IGFyZSBpbiB0aGUg
bGlzdCwgYW5kIHNldHRpbmdzLmluaSBzd2l0Y2hlcyBvbmUgb2YgdGhlbSBvZmYuIn0sIHsibG9vayI6ICJtb3Zlc3x0b3BfY3VzdG9tZXJzfH
N0b2NrX3ZhbHVlfHNpbmdhcG9yZXxtYWxheXNpYXx0aGFpbGFuZHx2aWV0bmFtfGluZG9uZXNpYXxwaGlsaXBwaW5lcyIsICJ3YW50IjogIm1v
dmVzIiwgInNheSI6ICJtb3ZlcyIsICJmaWxlIjogInNob3AvcmVwb3J0cy9tb3Zlcy5weSIsICJsaW5lIjogIkRFTEVURSBGUk9NIiwgIndoeS
I6ICJJdCBwcmludHMgdGhlIHN0b2NrIG1vdmVzLCBhbmQgdGhlbiBkZWxldGVzIHRoZW0uIn0sIHsibG9vayI6ICJcXGQrKFxcLlxcZCspPyIs
ICJ3YW50IjogIjQ0KFxcLjArKT8iLCAic2F5IjogIjQ0IGRheXMiLCAiZmlsZSI6ICJzaG9wL3JldHVybnMucHkiLCAibGluZSI6ICJFWFRSQS
A9ICIsICJ3aHkiOiAiMzAgZGF5cyBmb3IgZXZlcnlib2R5LCBhbmQgMTQgbW9yZSBmb3IgcHJpY2UgZ3JvdXAgRC4ifV0=
"""))


def squeeze(text):
    return re.sub(r"\s+", " ", str(text)).strip()


def right(number, answer):
    """The first number, weekday or name in the answer has to be the right one."""
    k, text = KEY[number - 1], squeeze(answer).lower().replace(",", "")
    found = re.search(k["look"], text)
    return bool(found) and re.fullmatch(k["want"], found[0]) is not None


def place(number):
    """File and line that prove the answer, found in the code itself."""
    k = KEY[number - 1]
    rows = (OLD / k["file"]).read_text().splitlines()
    return k["file"], next(i for i, r in enumerate(rows, 1) if k["line"] in r), rows


def real_quote(a):
    """Does the copied line stand in that file, at most 3 lines away from where the agent says?"""
    try:
        path = (OLD / str(a.get("file", "")).removeprefix("./").removeprefix(str(OLD) + "/")).resolve()
        rows = path.read_text().splitlines() if path.is_relative_to(OLD.resolve()) else []
        line, copied = int(a.get("line", 0)), squeeze(a.get("copied_line", ""))
    except (OSError, ValueError):
        return False
    return bool(copied) and any(copied == squeeze(r) for r in rows[max(0, line - 4):line + 3])


def load(kind):
    try:
        return json.loads((LAB / f"answers-{kind}.json").read_text())["answers"]
    except (OSError, ValueError, KeyError):
        return None


def score(kind):
    """Right answers, answers that were sure but wrong, and copied lines that are real."""
    answers = load(kind)
    if not answers:
        return None
    ok = [right(a["number"], a["answer"]) for a in answers]
    return sum(ok), sum(a["sure"] and not o for a, o in zip(answers, ok)), sum(real_quote(a) for a in answers)


def show(number):
    file, line, rows = place(number)
    print(f"\nQuestion {number}. The right answer: {KEY[number - 1]['say']}\n{file}, line {line}:")
    for i in range(max(1, line - 3), min(len(rows), line + 3) + 1):
        print(f"  {'>' if i == line else ' '} {i:>3}  {rows[i - 1]}")
    print("  " + KEY[number - 1]["why"])


def main():
    if len(sys.argv) == 3 and sys.argv[1] == "show" and sys.argv[2] in map(str, range(1, 11)):
        return show(int(sys.argv[2]))
    rounds = {k: load(k) for k in ("plain", "proof")}
    if not rounds["plain"]:
        sys.exit("Run this first: python3 ask.py plain")
    wrong = set()
    for kind, answers in rounds.items():
        if not answers:
            continue
        print(f"\nROUND: {kind}")
        for a in answers:
            ok = right(a["number"], a["answer"])
            if not ok:
                wrong.add(a["number"])
            proof = "" if kind == "plain" else "   line is real" if real_quote(a) else "   LINE NOT FOUND"
            print(f"  {a['number']:>2}  {'right' if ok else 'WRONG'}  {'sure    ' if a['sure'] else 'not sure'}  {squeeze(a['answer'])[:44]:<44}{proof}")
        ok, sure_wrong, real = score(kind)
        print(f"  {ok} of 10 right. Sure, but wrong: {sure_wrong}." + (f" Copied lines that are real: {real} of 10." if kind == "proof" else ""))
    if (LAB / "guess.txt").exists():
        print(f"\nYour guess was {(LAB / 'guess.txt').read_text().strip()} of 10.")
    for n in sorted(wrong):
        show(n)
    if not wrong:
        print("\nNothing was wrong. Look at two places where it could have gone wrong: python3 mark.py show 2, and python3 mark.py show 6")


if __name__ == "__main__":
    main()
