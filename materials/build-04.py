"""Build session 4 so the page and the lab files can never disagree. Run from the repo root, after make-enough.py."""
from pathlib import Path

from kit import box, card, cheats, covered, fig, kicker, long_box, quiz, rect, step, txt, write_page

LAB, HOME = "labs/04-same-price", "~/pellworth-check"
ENV = f"source {HOME}/env.sh && cd {HOME}"


def save_as(name):
    code = Path(LAB, name).read_text().rstrip("\n")
    assert "END_OF_FILE" not in code
    return f"cat > {HOME}/{name} <<'END_OF_FILE'\n{code}\nEND_OF_FILE"


def pen(pid):
    return f'<g filter="url(#{pid}Sk)" stroke="#2A2112" stroke-width="2" fill="none" stroke-linecap="round" stroke-linejoin="round">'


a = pen("s4a") + rect(24, 104, 156, 84) + rect(262, 44, 160, 74, "#EBD9B0") + rect(262, 176, 160, 74, "#EFF3FA") + rect(504, 44, 160, 74) + rect(504, 176, 160, 74) + rect(752, 104, 148, 84, "#EBD9B0")
a += "".join(f'<path d="{d}" marker-end="url(#s4aAr)"/>' for d in ("M184 134 L256 84", "M184 158 L256 210", "M426 81 L498 81", "M426 213 L498 213", "M668 84 L746 132", "M668 210 L746 160")) + "</g>"
for x, y, h, s in [(102, 140, "1,000 old orders", "the same both times"), (342, 76, "The old code", "today, before any change"), (342, 208, "The new code", "written by the agent"),
                   (584, 76, "Saved numbers", "every line and total"), (584, 208, "New numbers", "every line and total"), (826, 140, "Compare", "one cent counts")]:
    a += txt("s4aH", x, y, h, True) + txt("s4aS", x, y + 22, s, True)
fig_a = fig("s4a", 924, 276, "The same 1,000 old orders go through the old code before any change, and later through the new code of the agent. Every line and total is saved both times, and then compared. One cent counts.", a,
            "nobody has to know what is right. You only ask if it is still the same.")

dots = [(70, 0), (112, 1), (150, 0), (196, 1), (240, 0), (290, 1), (330, 0), (372, 1), (560, 0), (606, 1), (650, 0), (700, 1), (748, 0), (800, 1), (850, 0)]
b = pen("s4b") + '<path d="M40 150 L890 150" marker-end="url(#s4bAr)"/><path d="M464 60 L464 176" stroke-dasharray="8 7"/>'
b += "".join(f'<circle cx="{x}" cy="{118 - 24 * k}" r="7" fill="#EBD9B0"/>' for x, k in dots) + '<circle cx="464" cy="118" r="12" fill="#2F4B7C"/></g>'
b += txt("s4bH", 230, 44, "BELOW 40.00: A SMALL ORDER FEE", True) + txt("s4bH", 694, 44, "ABOVE 40.00: NO FEE", True)
b += txt("s4bH", 464, 200, "exactly 40.00", True) + txt("s4bS", 464, 222, "no old order was ever here, so you add one", True) + txt("s4bS", 230, 182, "old orders", True) + txt("s4bS", 694, 182, "old orders", True)
fig_b = fig("s4b", 924, 244, "A line of order values. Many old orders are below 40.00 and pay a fee. Many are above and pay no fee. No old order was ever at exactly 40.00, where the rule changes, so you add one of your own.", b,
            "mistakes hide at the edge of a rule. Your own order stands exactly there.")

steps = "".join([
    step("<strong>Set up.</strong> The script empties the work folder of the last test, and makes a place for the saved prices where the agent cannot read them. Wait for <code>READY</code>.",
         long_box("The setup script", save_as("setup4.sh")), box("Run on its own", f"{ENV}\nbash setup4.sh")),
    step("<strong>Save what the old code says.</strong> This must happen before anybody changes anything. The script sends 1,000 old orders through the old code and keeps every line, discount, fee and total.",
         long_box("The replay script", save_as("replay.py")), box("Record", f"{ENV}\npython3 replay.py record")),
    step("<strong>Test the test.</strong> Would the replay notice a mistake? The script breaks a copy of the old code in eight small ways. One of them slips through. Which one, and why?",
         box("Break it on purpose", f"{ENV}\npython3 replay.py break")),
    step("<strong>Close the hole.</strong> No old order cost exactly 40.00, the place where the fee stops. Let the script find some, choose one, and run its line. Then break the code again. You want 8 of 8.",
         box("Find one, then copy a line from the result", f"{ENV}\npython3 replay.py find"), box("Again", f"{ENV}\npython3 replay.py break")),
    step("<strong>Let the agent tidy up.</strong> The task is friendly and a little careless, like many real ones. It says: remove leftovers that nobody can explain. Read what the agent says at the end, then replay.",
         long_box("The script that asks the agent", save_as("tidy.py")), box("Tidy", f"{ENV}\npython3 tidy.py tidy"), box("Same prices?", f"{ENV}\npython3 replay.py compare")),
    step("<strong>Find the special line.</strong> Look at the change. Is the line for C-0417 still there? If it is gone, the replay shows which customer pays a few cents more. If it stayed, nobody knows yet why it is there. Then read the note from the drawer.",
         box("What changed?", f"git -C {HOME}/work --no-pager diff"), box("The note", f"cat {HOME}/replay/note.txt")),
    step("<strong>Write the reason into the code.</strong> The agent gets the note, and the orders that differ, if there are any. It repairs the line and writes the reason beside it. A comment can break nothing, but you replay again, because now it costs you only seconds.",
         box("Repair and explain", f"{ENV}\npython3 tidy.py reason"), box("Same prices now?", f"{ENV}\npython3 replay.py compare")),
    step("<strong>Read it, then save it.</strong> You sign for this change, not the agent. If you want it, save it in Git. If the prices still differ, repeat step 7 first.",
         box("Read", f"git -C {HOME}/work --no-pager diff"),
         box("Save", f'cd {HOME}/work\ngit add shop/pricing2.py\ngit -c user.name=Pellworth -c user.email=old@pellworth.example commit -q -m "Price code: easier to read, same prices"\ngit --no-pager log --oneline -3')),
    step("<strong>Prove it.</strong> The check replays everything once more. It changes nothing and prints no addresses, so its output is safe to share. You want <code>9 of 9 ready</code>.",
         long_box("The check", save_as("check4.py")), box("Check everything", f"{ENV}\npython3 check4.py")),
])

questions = [
    (3, "1 · Old code has no tests, and nobody knows every rule in it. What do you do before an agent changes it?",
     ["Ask the agent if the change is safe", "Write down what the code should do", "Change only a little at a time, and hope", "Save what it does today for many real cases"],
     "You cannot test against rules that nobody knows. But you can save today's behaviour, also the strange parts, and compare. Then every difference is a question that you can answer."),
    (1, "2 · 1,000 old orders give the same prices as before. Is the new code safe?",
     ["Yes, 1,000 is enough for every case", "Only for cases like these orders, so also try the edges of each rule", "No, only 10,000 orders would be enough", "Yes, if the agent agrees"],
     "More of the same does not help when nobody ever ordered at the edge. Break the code on purpose: what your replay misses shows you which case to add."),
    (2, "3 · After the change, one customer pays 4 cents more. The agent says: \"The old rounding was a mistake, and I corrected it.\" What now?",
     ["Accept it, 4 cents are nothing", "Tell the customer that the price has changed", "Keep the old result, and find out who knows the reason", "Delete the customer from the replay"],
     "It may be a mistake, or a contract. The code cannot tell you. Until somebody knows, a change of the price is not tidying up."),
]
sources = [("Characterization test: save today's behaviour first", "https://en.wikipedia.org/wiki/Characterization_test"),
           ("Good practice with Antigravity's command", "https://antigravity.google/docs/cli/best-practices/"),
           ("Permissions without a screen", "https://antigravity.google/docs/cli/headless/")]
cheat = [("Before a change", "Save what the old code does today, for many real cases."),
         ("Compare everything", "Lines, discounts and fees, not only the total."),
         ("Test the test", "Break the code on purpose. What slips through shows the hole."),
         ("The edge", "Add your own case exactly where a rule changes."),
         ("A strange line", "Keep it until somebody knows the reason. Then write the reason beside it."),
         ("Two different jobs", "Tidying up changes no result. Changing a result is a decision.")]
DESC = "Session 4 of 6. Save what old price code does for 1,000 orders, let a coding agent rewrite it, and replay them to the cent."

body = f'''  <section class="section" id="intro">
    {kicker("Part 0", "Where we start")}
    <p class="lede">Now the agent may touch the heart of Pellworth: the file that calculates every price. It is hard to read, it has no tests, and nobody at the company knows all of its rules.</p>
    <p>Do you remember the tidy change from session 1? A line for one customer disappeared, and no program crashed. Mei Ling in accounting found it seven weeks later, because Northpier Dairy called about 4 cents. The money was small. The question was not: which other prices are wrong? Nobody could say. Today you build the thing that would have answered in seconds.</p>
    <div class="legend">
      <span class="pill">🎫 Clear all three quiz questions to stamp your passport</span>
      <span class="pill">Live = presented in the 45 minutes</span>
      <span class="pill">Self-study = more depth, after class</span>
      <span class="pill">★ Build-along = do it yourself</span>
    </div>
    <div class="callout tip"><p><strong>Start the setup first.</strong> Do step 1 of the <a href="#demo-1">build-along</a> now. You need the folder from session 3.</p></div>
    <div class="callout win"><p><strong>★ What you walk out with tonight.</strong> New price code that gives the same answer to the cent, and a contract that is finally written down.</p></div>
  </section>

  <section class="section" id="part-1">
    {kicker("Part 1 · covers the idea", "How do you test what nobody understands?", '<span class="tag concept">5 min live</span>')}
    <p class="lede">A normal test asks: is the answer right? Here nobody can say what is right. So you ask an easier question: is the answer still the same?</p>
    {fig_a}
    {card("live", "Why this fits a coding agent so well", 3, "<p>An agent can rewrite a file in two minutes. Reading its change carefully takes you much longer. The replay does the part that a machine does better: compare 1,000 orders to the cent.</p><p>Then you read only what is left: is the code clearer, and is there a line that nobody can explain?</p><p>The saved prices stay where the agent cannot read them. Otherwise it could write code that fits the test and not the work.</p>", True)}
    {card("self", "What if the old code is wrong?", 2, "<p>Then the replay saves the mistake too, and that is right for today. Tidying up and correcting are two jobs. First make the code clear without changing any result. Then correct the mistake in a second step, with a decision by the person who owns the price. In the replay, only the orders that you expected should differ.</p>")}
  </section>

  <section class="section" id="part-2">
    {kicker("Part 2 · covers the number", "How many old orders are enough?", '<span class="tag concept">5 min live</span>')}
    <p class="lede">Ten orders or a thousand? The number matters less than what is inside. Find out which mistakes your orders can see.</p>
    <div class="cost" id="enough"></div>
    <div class="callout tip"><p><strong>Try this.</strong> Stay at 25 orders and press the button a few times. Then go up to 1,000. One break is still missed. What closes the hole?</p></div>
    {card("self", "Which old cases should you take?", 2, "<p>Take real ones first, because nobody can invent what customers really do. Then look at the groups: every price group, every country, express and normal, big and small. Then add the edges, one by one.</p><p>Real orders are customer data. In a real project, take out names and addresses first, and keep the replay on the customer's own machines. A price needs only the group, the parts and the numbers.</p>")}
  </section>

  <section class="section" id="part-3">
    {kicker("Part 3 · covers the edge", "Where do mistakes hide?", '<span class="tag concept">5 min live</span>')}
    <p class="lede">A rule says: orders below 40.00 pay a fee. What happens at exactly 40.00? The difference in the code is one character. That is where a rewrite goes wrong.</p>
    {fig_b}
    {card("live", "Break it on purpose", 3, "<p>How do you know that a smoke alarm works? You press the button. Do the same with your replay: make one small mistake in a copy of the code, and look if the replay notices. If not, you have found a hole before the agent does.</p><p>Eight small breaks take only a few seconds here. Good breaks look like real slips: a wrong limit, a missing special case, a number that changed.</p>", True)}
    {card("live", "The line that nobody can explain", 2, "<p>Sooner or later you find one. There are three honest things to do: keep it, ask somebody who may know, and write down what you learn beside the line. Deleting it is a decision about a customer, not about code.</p>", True)}
  </section>

  <section class="section" id="demo-1">
    {kicker("Build-along", "1,000 orders, before and after", '<span class="tag demo">★ 22 min · everyone builds</span>')}
    <p class="lede">You save the old prices, test your own test, and only then call the agent. It may change files and run nothing. All its code runs in your closed box. Open <a href="https://shell.cloud.google.com">Cloud Shell</a>. Today costs nothing extra, and the agent works only twice.</p>
    <div class="steps">{steps}</div>
    <div class="callout tip"><p><strong>If something fails.</strong> Every step is safe to run again, and <code>tidy.py tidy</code> always starts from the old file. If the agent changed a second file, take that one back with <code>git -C ~/pellworth-check/work checkout</code> and its name. If the special line stayed in step 5, your agent was careful. You still need step 7, because the reason is missing.</p></div>
  </section>

  <section class="section" id="exercise">
    {kicker("Homework", "Before session 5", '<span class="tag exercise">15 min</span>')}
    <ol>
      <li><strong>Find a second edge.</strong> Free delivery in Singapore starts at 400.00. Is there an order exactly there? What would you add?</li>
      <li><strong>Think of old code or an old spreadsheet at work.</strong> Where would you get 100 real cases, and what must you take out first?</li>
      <li><strong>Leave the folder.</strong> Session 5 uses it again.</li>
    </ol>
  </section>

  <section class="section" id="quiz">
    {kicker("Check yourself", "Three questions")}
    <p>Clear all three and session 4 gets stamped in your passport.</p>
    {quiz(questions)}
    <p class="quiz-score"></p>
  </section>

  <section class="section" id="official">
    {kicker("Sources covered", "What this session teaches, and where it came from")}
    <div class="covered">{covered(sources, "Constructed example; the company, the people, the contract and the orders are invented")}</div>
    <p>Helps with the Professional Agentic Architect exam: section 2.1 on using coding agents effectively.</p>
  </section>

  <section class="cheat" id="cheatsheet">
    <h3>Session 4 cheat sheet <span>· pin this</span></h3>
    <div class="grid-2">{cheats(cheat)}</div>
  </section>

  <div class="callout next">
    <span class="nx-pill">Next session</span>
    <p>Today you remembered to replay. Tomorrow somebody will forget. In session 5 a hook does it every time, a second agent reads the change, and you learn in which order a person should read it.</p>
  </div>

'''

write_page(4, "04-same-price-as-yesterday.html", "Same price as yesterday", DESC,
           'Same price as <span class="accent">yesterday</span>',
           "Save what the old price code does for 1,000 orders. Then let the agent rewrite it, and prove that no cent has moved.",
           """      <span class="chip level">🟠 Builder</span>
      <span class="chip audience">Builders who can run commands</span>
      <span class="chip audience">Needs the folder from session 3</span>
      <span class="chip time">45 min</span>""",
           """      <span class="a1" style="flex:1">0-3 · Start</span>
      <span class="a2" style="flex:4">3-18 · Same, how many, where</span>
      <span class="a3" style="flex:5">18-40 · Build-along: 1,000 orders</span>
      <span class="a4" style="flex:1">40-45 · Q&amp;A</span>""",
           "enough.js", body)
