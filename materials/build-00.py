"""Build the course home page. Run from the repo root."""
import json
import re
from pathlib import Path

from kit import SLUG, SOCIAL_IMAGE, URL, fig, rect, txt

DONOR_CSS = Path("materials/home.css").read_text()
LEVELS = {"🟢": ("#34D399", "easy start"), "🟡": ("#FBBF24", "building up"), "🟠": ("#FB923C", "challenging"), "🔴": ("#F87171", "hardest")}
SESSIONS = [
    ("01-does-it-know-the-house.html", "🏠", "Does it know the house?", "Let the agent explain an old system. Then ask 10 questions with known answers, and count how often it is sure and wrong.", "10 questions",
     "Know the\nhouse?", ["What does it do all day?", "Where does the code go?", "Do you believe the map?"]),
    ("02-how-far-may-it-go.html", "🚧", "How far may it go?", "Give it loose permissions, then rules, then a fence. Put a fake secret in its way, and count what still gets out.", "Permissions and sandbox",
     "How far\nmay it go?", ["Why rules leak", "What a fence stops", "Which locks you need"]),
    ("03-tell-it-once.html", "📋", "Tell it once", "Write down your house rules, give it the same task with and without them, and count which ones it keeps.", "Rules, skills, MCP",
     "Tell it\nonce", ["Where to write it down", "Where does it belong?", "Does it listen?"]),
    ("04-same-price-as-yesterday.html", "🧾", "Same price as yesterday", "Save what the old price code does for 1,000 orders. Let the agent rewrite it, and prove that no cent has moved.", "1,000 old orders",
     "Same\nprice", ["Test what nobody knows", "How many are enough?", "Where mistakes hide"]),
    ("05-a-second-pair-of-eyes.html", "👀", "A second pair of eyes", "A hook does not let the agent finish while a check fails. A second agent reviews, and you sign.", "Hooks and subagents",
     "Second\neyes", ["When is it finished?", "Why a second agent?", "What do you read first?"]),
    ("06-let-it-build-an-agent.html", "🤖", "Let it build an agent", "Approve the plan, set the pass marks before you see a result, and let only the code that passed go live.", "Agents CLI",
     "Build an\nagent", ["What Agents CLI adds", "Who may see the exam?", "When is it good enough?"]),
]


def level(file):
    return LEVELS[re.search(r'chip level">(\S)', Path("courses", file).read_text())[1]]


def session_card(i, s):
    file, icon, title, blurb, tag = s[:5]
    start = '<span class="pill amber">▶ Start here</span>' if i == 1 else ""
    return f'''      <a class="course-card" href="courses/{file}" style="--diff:{level(file)[0]}">
        <span class="cicon">{icon}</span>
        <span class="cnum">Session {i} · {level(file)[1]}</span>
        <h3>{title}</h3>
        <p>{blurb}</p>
        <span class="meta">{start}<span class="pill light">{tag}</span></span>
      </a>'''


g = '<g filter="url(#homeSk)" stroke="#2A2112" stroke-width="2" fill="none" stroke-linecap="round" stroke-linejoin="round">'
g += '<rect x="196" y="44" width="396" height="236" rx="14" stroke-dasharray="9 8"/>'
g += rect(18, 126, 130, 72) + rect(224, 72, 150, 72, "#EFF3FA") + rect(224, 186, 150, 72, "#EBD9B0") + rect(434, 186, 134, 72)
g += rect(650, 72, 150, 72, "#EFF3FA") + rect(650, 186, 150, 72, "#EFF3FA") + rect(862, 186, 120, 72, "#EBD9B0")
g += "".join(f'<path d="{d}" marker-end="url(#homeAr)"/>' for d in (
    "M152 162 L180 162 L180 222 L218 222", "M299 148 L299 180", "M378 222 L428 222", "M572 222 L620 222 L620 108 L644 108", "M725 148 L725 180", "M804 222 L856 222",
    "M725 262 L725 304 L299 304 L299 264"))
g += "</g>"
for x, y, t1, t2 in [(83, 158, "Your task", "one small change"), (299, 104, "House rules", "session 3"), (299, 218, "Coding agent", "session 1: a test"), (501, 218, "Changed code", "looks finished"),
                     (725, 104, "Price replay", "session 4"), (725, 218, "Hook, reviewer", "session 5"), (922, 218, "You sign", "or send it back")]:
    g += txt("homeH", x, y, t1, True) + txt("homeS", x, y + 20, t2, True)
g += txt("homeG", 394, 32, "session 2: the fence", True) + txt("homeG", 512, 326, "not good enough: do it again", True) + txt("homeG", 908, 112, "session 6: the same way", True) + txt("homeG", 908, 130, "for a new agent", True)
picture = fig("home", 1000, 340, "Your task goes to the coding agent, which session 1 tests. It works inside the fence of session 2 and reads the house rules of session 3. The changed code goes through the price replay of session 4, then through the hook and the second reviewer of session 5. Then you sign, or send it back. If it is not good enough, the agent does it again. In session 6 a new agent goes the same way.", g, "the agent is fast. You build everything around it, one session at a time")

data = {"title": "Check\nIts Work", "centerColor": "#5E3F00", "sessions": [
    {"label": s[5], "href": f"courses/{s[0]}", "color": level(s[0])[0],
     "concepts": [{"label": c, "href": f"courses/{s[0]}#part-{n}"} for n, c in enumerate(s[6], 1)]} for s in SESSIONS]}

def route(name, *ns):
    links = '<span class="parr">→</span>'.join(f'<a class="pstep" href="courses/{SESSIONS[n - 1][0]}">{n}</a>' for n in ns)
    return f'      <div class="path"><b>{name}</b>{links}</div>'


desc = "Six hands-on sessions with Google Antigravity and Agents CLI. A coding agent changes an old system. You build the fence, the rules and the checks that decide what may stay."
page = f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<!-- social:start -->
<meta name="description" content="{desc}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Learn with Phoebe">
<meta property="og:title" content="Check Its Work: Ship with Antigravity and Agents CLI - learn with phoebe">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{URL}/">
{SOCIAL_IMAGE}
<!-- social:end -->
<title>Check Its Work: Ship with Antigravity and Agents CLI - learn with phoebe</title>
<link rel="stylesheet" href="assets/style.css?v=1">
<style>
{DONOR_CSS}</style>
</head>
<body>

<header class="masthead">
  <div class="wrap">
    <div class="eyebrow">Check Its Work: Ship with Antigravity and Agents CLI</div>
    <h1>It says &quot;done&quot;. <span class="accent">Check its work.</span></h1>
    <p class="sub">Six sessions with Google Antigravity and Agents CLI. A coding agent changes an old system that nobody fully understands. You build the fence, the rules and the checks that decide what may stay. Every lab ends with a script that checks your work.</p>
    <div class="stats-row">
      <div class="stat"><b>6</b><span>sessions</span></div>
      <div class="stat"><b>45</b><span>minutes each</span></div>
      <div class="stat"><b>1,000</b><span>orders replayed</span></div>
      <div class="stat"><b>20</b><span>exam questions</span></div>
    </div>
  </div>
</header>

<main class="wrap">

  <section class="section" id="build">
    <div class="paths">
      <h2>What you build</h2>
      <p class="plede">Pellworth Parts, a constructed example, sells spare parts with an order system from long ago. Somewhere in it, one customer gets a different rounding. It looks like a mistake, so a coding agent tidies it away. The code is cleaner, nothing crashes, and every invoice to that customer is wrong by a few cents. You build what catches this before the customer does.</p>
    </div>
    {picture}
  </section>

  <section class="section" id="sessions">
    <div class="paths" style="margin-top:0">
      <h2>The six sessions</h2>
      <p class="plede">Take them in order. Each lab starts from the folder that you left in the one before.</p>
    </div>
    <div class="course-grid">
{chr(10).join(session_card(i, s) for i, s in enumerate(SESSIONS, 1))}
    </div>
  </section>

  <section class="section" id="before">
    <div class="paths" style="margin-top:0">
      <h2>Before you start</h2>
    </div>
    <div class="callout win"><p><strong>Sessions 1 to 5 cost nothing extra.</strong> They use Antigravity, which is part of a Google AI plan. The free plan works too, but its weekly limit may be too small for one evening. Google AI Pro refills every five hours, and the setup switches paid extra credits off, so the worst case is waiting. Session 6 uses your own Google Cloud project and costs up to 2 US dollars at the prices of December 2026. A budget alert sends an email, but it does not stop the spending. The last step shuts the project down.</p></div>
    <div class="callout tip"><p><strong>Never bring real code.</strong> On a personal account, what you type and what the agent reads goes to Google, and the terms ask you not to send confidential information. All labs use an invented system. For a customer's code or your employer's code, you need their business plan and their written yes.</p></div>
    <div class="callout tip"><p><strong>What you need.</strong> A personal Google account and a browser. Everything runs in Cloud Shell, so there is nothing to install on your computer. For session 6 you also need a Google Cloud billing account and about 1.9 GB of free space in Cloud Shell.</p></div>
    <div class="callout tip"><p><strong>What helps.</strong> Read a little Python, and know what a commit in Git is. You copy the commands, so you do not need to write any from memory. If you want to build the exam of session 6 by hand first, take <a href="https://phoebefu6.github.io/learn-google-agent-ops-with-phoebe/">Ship It or Block It</a>. If you want to attack an agent, take <a href="https://phoebefu6.github.io/learn-google-agent-security-with-phoebe/">Try to Break It</a>.</p></div>
    <div class="callout tip"><p><strong>These tools change quickly.</strong> Commands, limits and prices are from 27 December 2026. Session 6 uses Agents CLI 1.19.0 for everybody. Check the current pages before you build something real.</p></div>
  </section>

  <section class="section" id="paths">
    <div class="paths" style="margin-top:0">
      <h2>Choose your path</h2>
      <p class="plede">The labs build on each other. If you only want to read, start anywhere.</p>
{route("🛠️ Do every lab", 1, 2, 3, 4, 5, 6)}
{route("📖 Keep it in its place", 1, 2, 3)}
{route("📖 Prove that it is right", 1, 4, 5, 6)}
    </div>
  </section>

  <section class="section mm-section" id="map">
    <h2>The knowledge map 🧠</h2>
    <p class="mm-lede">The whole course at a glance. Hover over a session to see its ideas, and click any box to go there.</p>
    <div class="mm-wrap"><div id="mindmap"></div></div>
  </section>

  <footer class="pagefoot">
    <span>{SLUG} · by Phoebe Fu &nbsp;·&nbsp; 📚 <a href="https://phoebefu6.github.io/learn-with-phoebe/">Learn with Phoebe ↗</a></span>
  </footer>

</main>

<script>
window.MINDMAP_DATA = {json.dumps(data, ensure_ascii=False)};
</script>
<script src="assets/mindmap.js?v=1"></script>
<script src="assets/app.js?v=1"></script>
</body>
</html>
'''
assert not re.search("[\u2013\u2014]", page)
assert all(f'id="part-{n}"' in Path("courses", s[0]).read_text() for s in SESSIONS for n in (1, 2, 3))
Path("index.html").write_text(page)
print("built index.html", len(page))
