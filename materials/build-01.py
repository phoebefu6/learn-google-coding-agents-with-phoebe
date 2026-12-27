"""Build session 1 so the page and the lab files can never disagree. Run from the repo root, after make-key.py."""
from pathlib import Path

from kit import box, card, cheats, covered, fig, kicker, long_box, quiz, rect, step, txt, write_page

LAB, READY, HOME = "labs/01-house", "labs/ready", "~/pellworth-check"
ENV = f"source {HOME}/env.sh && cd {HOME}"
MAP = ("Explain this order system to a new colleague in about 25 short sentences: where it starts, how a price is made, "
       "what happens at night, and what is dangerous to change. Write plain text only. Do not change, create or delete any file.")


def save_as(name, source):
    code = Path(source).read_text().rstrip("\n")
    assert "END_OF_FILE" not in code
    return f"cat > {HOME}/{name} <<'END_OF_FILE'\n{code}\nEND_OF_FILE"


def pen(pid):
    return f'<g filter="url(#{pid}Sk)" stroke="#2A2112" stroke-width="2" fill="none" stroke-linecap="round" stroke-linejoin="round">'


a = pen("s1a") + rect(24, 122, 150, 74) + rect(232, 122, 150, 74, "#EBD9B0") + rect(440, 122, 150, 74, "#EBD9B0") + rect(440, 246, 150, 74, "#EBD9B0") + rect(232, 246, 150, 74, "#EBD9B0")
a += "".join(f'<path d="{d}" marker-end="url(#s1aAr)"/>' for d in ("M178 159 L226 159", "M386 159 L434 159", "M515 200 L515 240", "M436 283 L388 283", "M307 242 L307 202"))
a += '<path d="M636 60 L636 326" stroke-dasharray="8 8"/>' + rect(680, 62, 220, 66, "#EFF3FA") + rect(680, 156, 220, 66, "#EFF3FA") + rect(680, 250, 220, 66, "#EFF3FA") + "</g>"
a += txt("s1aH", 24, 38, "WHAT THE AGENT DOES, ROUND AND ROUND") + txt("s1aH", 680, 38, "WHAT IT CANNOT SEE")
for x, y, h, s in [(99, 154, "Your task", "one sentence"), (307, 154, "Read", "some of the files"), (515, 154, "Plan", "what to change"), (515, 278, "Change", "write the files"), (307, 278, "Run", "look at the result"),
                   (790, 90, "A phone call from 2019", "a promise to one customer"), (790, 184, "The people who left", "and what they knew"), (790, 278, "The real server", "and its real settings")]:
    a += txt("s1aH", x, y, h, True) + txt("s1aS", x, y + 21, s, True)
fig_a = fig("s1a", 924, 344, "The agent works in a circle: it reads some files, plans, changes files, runs them and looks at the result, then reads again. It cannot see a phone call from 2019, the people who left, or the real server.", a,
            "it reads quickly, and knows only what is written down.")

b = pen("s1b") + rect(24, 92, 190, 88) + rect(290, 92, 190, 88, "#EBD9B0") + rect(620, 40, 280, 78) + rect(620, 156, 280, 78, "#EFF3FA")
b += '<path d="M218 136 L284 136" marker-end="url(#s1bAr)"/><path d="M484 122 L550 122 L550 79 L614 79" marker-end="url(#s1bAr)"/><path d="M484 152 L550 152 L550 195 L560 195"/><path d="M560 195 L592 174"/><path d="M596 195 L614 195" marker-end="url(#s1bAr)"/></g>'
for x, y, h, s in [(119, 128, "Your terminal", "your words, the files"), (385, 128, "Antigravity", "reads them at Google"), (760, 71, "Doing the job", "and keeping the service safe"), (760, 187, "Making products better", "people may read it too")]:
    b += txt("s1bH", x, y, h, True) + txt("s1bS", x, y + 21, s, True)
b += txt("s1bG", 560, 222, "your switch", True) + txt("s1bG", 760, 26, "always", True) + txt("s1bG", 760, 254, "only while telemetry is on", True)
fig_b = fig("s1b", 924, 272, "Your words and the files go from your terminal to Antigravity at Google. Google always uses them to do the job and to keep the service safe. It also uses them to improve its products, and people may read them, unless you switch telemetry off.", b,
            "personal account, by the terms of December 2026. The switch covers one of the two ways.")

steps = "".join([
    step('<strong>Open the terminal.</strong> In a browser profile signed in to your personal Google account, open <a href="https://shell.cloud.google.com">shell.cloud.google.com</a>. You need no project and no billing today. Then run the setup. It fetches the old system and installs Antigravity. Wait for <code>READY</code>, about two minutes.',
         long_box("The setup script", f"mkdir -p {HOME}\n" + save_as("setup.sh", f"{READY}/setup.sh")),
         box("Run on its own", f"bash {HOME}/setup.sh")),
    step("<strong>Sign in to Antigravity.</strong> It prints a long link. Open it, choose the account that has your Google AI plan, and paste the code back into the terminal. The second box writes down how much of your limit is left.",
         box("Sign in", f"{ENV}\nagy login --no-browser"),
         box("How much is left?", f"{ENV}\nagy usage | tee usage-before.txt")),
    step("<strong>Choose what Google may do with your words.</strong> Start Antigravity in the old system's folder. If it asks whether you trust the folder, say yes: you know where it comes from. Type <code>/config</code>, find <strong>Enable Telemetry</strong> and switch it off. Leave with <code>/exit</code>.",
         box("Start it", f"{ENV}/old\nagy")),
    step("<strong>Ask for a map.</strong> The agent reads the old system and explains it. Read the map once, slowly. It will sound good. Mark in your head which sentences you would repeat to a customer.",
         box("Explain this house", f'{ENV}/old\nagy -p "{MAP}" | tee ../map.md')),
    step("<strong>Ask 10 questions.</strong> We know the right answers, because we wrote the traps. First the script asks for your guess: how many of 10 will be right? Then the agent answers, and says for each answer whether it is sure. Do not mark it yet.",
         long_box("The questions", save_as("ask.py", f"{LAB}/ask.py")),
         box("Round one: plain", f"{ENV}\npython3 ask.py plain")),
    step("<strong>Ask again, with proof.</strong> The same 10 questions, and one new rule: every answer needs a file, a line number, and that line copied exactly. The agent starts fresh and does not remember round one.",
         box("Round two: with proof", f"{ENV}\npython3 ask.py proof")),
    step("<strong>Mark both rounds.</strong> Look at three things. How many are right? Which ones was it sure of, and wrong? Are the copied lines real? For every mistake, you see the place in the code that decides.",
         long_box("The marking script", save_as("mark.py", f"{READY}/mark.py")),
         box("Mark it", f"{ENV}\npython3 mark.py")),
    step("<strong>Write three notes.</strong> Your data setting, the one line in this code that you would let nobody touch, and one thing in the map that is wrong, missing or too sure. Read the map again first.",
         long_box("The notes", save_as("note.py", f"{LAB}/note.py")),
         box("Read the map, then write", f"{ENV}\ncat map.md\npython3 note.py")),
    step("<strong>Look ahead.</strong> In session 2 you build a fence around the agent. Antigravity has one, but Google says that some Linux containers do not allow it. This trial finds out if yours does. Every result is fine.",
         long_box("The trial", save_as("look_ahead.sh", f"{LAB}/look_ahead.sh")),
         box("Which fence works here?", f"{ENV}\nbash look_ahead.sh\nagy usage | tee usage-after.txt")),
    step("<strong>Prove it.</strong> This check changes nothing and prints no addresses, so its output is safe to share. You want <code>9 of 9 ready</code>.",
         long_box("The check", save_as("check1.py", f"{READY}/check1.py")),
         box("Check everything", f"{ENV}\npython3 check1.py")),
])

questions = [
    (1, "1 · The agent says: \"This customer is rounded differently because of a contract.\" The code has only the note \"JT 14/3\". What is this?",
     ["A good answer, because it makes sense", "A guess that sounds like a fact, so ask a person", "Proof that there is a contract", "A reason to delete the line"],
     "It may even be true. But the files do not say it, so nobody can check it there. Ask someone who knows the customer before you touch the line."),
    (2, "2 · The README says the highest discount is 15 percent. The agent repeats it, and is sure. What do you check?",
     ["If the README is newer than the code", "If the agent says it again when you ask twice", "Which file real orders use, and the limit in that file", "Nothing, because it is written down"],
     "Old notes and old copies of files look just like the truth. Start where the program starts, and follow it to the line that is really used."),
    (3, "3 · A customer sends you their source code and asks for a quick look with your own Antigravity account. What do you do?",
     ["Switch telemetry off, then use it", "Use only the small files", "Use it, and delete everything later", "Say no, and ask for an account under their own contract"],
     "The switch helps, but the code still goes to a service that the customer has not agreed to. Google's terms also ask you not to send confidential information from a personal account."),
]
sources = [("Antigravity without a screen", "https://antigravity.google/docs/cli/headless/"),
           ("Signing in to Antigravity", "https://antigravity.google/docs/install/?tab=cli"),
           ("Plans, limits and AI credits", "https://antigravity.google/docs/plans/"),
           ("Antigravity terms: what happens to your words", "https://antigravity.google/terms"),
           ("Antigravity's fence for commands", "https://antigravity.google/docs/sandbox/")]
cheat = [("Coding agent", "It reads files, plans, changes them, runs them, and starts again."),
         ("The map", "A first explanation of old code. Useful, and never proof."),
         ("Proof", "File, line, and the line copied exactly. A script can check that the line is real."),
         ("Three answers", "Right, wrong, and not in the code. The third one needs a person."),
         ("Personal account", "Only your own or invented code. Never a customer's, never your employer's."),
         ("Every new terminal", "source ~/pellworth-check/env.sh")]
DESC = "Session 1 of 6. Let a coding agent explain an old system, then test it with 10 questions whose answers you can prove."

body = f'''  <section class="section" id="intro">
    {kicker("Part 0", "Where we start")}
    <p class="lede"><strong>Pellworth Parts</strong> is a constructed example: a supplier of industrial spare parts in Southeast Asia. Its order system is old. Jonas, who wrote most of it, left years ago. There are 49 Python files, no tests, and a README from 2019.</p>
    <p>Deep in the price code, one customer gets a different rounding. It looks like a mistake. A coding agent is asked to tidy the file, and it tidies that line too. The code is now shorter, and nothing crashes. But the line was a promise to that customer, and every invoice is now a few cents wrong. Before an agent may change this house, find out how well it knows the house.</p>
    <div class="legend">
      <span class="pill">🎫 Clear all three quiz questions to stamp your passport</span>
      <span class="pill">Live = presented in the 45 minutes</span>
      <span class="pill">Self-study = more depth, after class</span>
      <span class="pill">★ Build-along = do it yourself</span>
    </div>
    <div class="callout tip"><p><strong>Start the setup first.</strong> Do step 1 of the <a href="#demo-1">build-along</a> now. It takes about two minutes.</p></div>
    <div class="callout win"><p><strong>★ What you walk out with tonight.</strong> A score for your coding agent: how many of 10 answers were right, and how often it was sure and wrong.</p></div>
  </section>

  <section class="section" id="part-1">
    {kicker("Part 1 · covers the agent", "What does it do all day?", '<span class="tag concept">5 min live</span>')}
    <p class="lede">Google Antigravity is a coding agent. You give it a task, and it works in a circle until it thinks that it is done. It is fast at the parts that are written down.</p>
    {fig_a}
    {card("live", "Why old code is hard for it", 3, "<p><strong>Copies.</strong> Somebody copied a file in a hurry, and the old one is still there. Both look real.</p><p><strong>Old notes.</strong> The README was true once. Nobody changed it when the code changed.</p><p><strong>Settings.</strong> A small file can replace a number that stands in the code.</p><p><strong>Missing reasons.</strong> The code shows what happens. Often nobody wrote down why.</p>", True)}
    {card("self", "Antigravity, Claude Code, Codex", 2, "<p>They all work in the same circle, and all have rules, skills and a way to limit what they may do. The names and files differ. Antigravity comes as an app, as a command for the terminal, and as extensions for editors. Here you use the command, <code>agy</code>, because a script can call it too.</p><p>If you knew Gemini CLI: for personal accounts, Antigravity's command took its place in June 2026. Claude Code can also run on models in Google Cloud, which some companies prefer.</p>")}
  </section>

  <section class="section" id="part-2">
    {kicker("Part 2 · covers your data", "Where does the code go?", '<span class="tag concept">5 min live</span>')}
    <p class="lede">The model does not run in your terminal. What the agent reads travels to Google. The first question of every customer is: and then?</p>
    {fig_b}
    {card("live", "The rule for customer code", 3, "<p>On a personal account, Google may use what you type and what the agent does to improve its products and its machine learning, and people may read it. You can switch that off. Google still uses the data to run the service and to keep it safe.</p><p>The terms ask you not to send confidential information. So the rule is simple: <strong>only your own code or invented code in this account.</strong> Customer code needs an account under the customer's contract, and their yes in writing.</p>", True)}
    {card("self", "What does a plan pay for?", 2, "<p>Antigravity is part of Google's AI plans. The free plan has a weekly limit. Google AI Pro refills every five hours, with a larger weekly limit on top. Google does not publish the numbers. That is why you write down your usage before and after the lab.</p><p>When the limit is used up, you can wait, or pay with AI credits. The setup script switches the credits off, so the worst case is waiting.</p>")}
  </section>

  <section class="section" id="part-3">
    {kicker("Part 3 · covers the test", "Do you believe the map?", '<span class="tag concept">5 min live</span>')}
    <p class="lede">Ask an agent to explain a system, and you get a clear, friendly text. The right sentences and the wrong ones sound the same. So you test the map before you use it.</p>
    <div class="cost" id="house"></div>
    <div class="callout tip"><p><strong>Try this.</strong> Judge the first two sentences by their sound alone. Then judge the other four with a finger on the code. Which way would you use for a customer?</p></div>
    {card("live", "Three kinds of answers", 2, "<p><strong>Right:</strong> a line in the code shows it. <strong>Wrong:</strong> a line in the code shows something else. <strong>Not in the code:</strong> no line can show it, and only a person can. The third kind is the dangerous one, because a good guess looks like knowledge.</p>", True)}
    {card("self", "Why ask for the exact line?", 2, "<p>Because a script can check it. If the copied line does not stand in that file, the proof is invented. A real line does not make the answer right, but it brings you to the right place in seconds. Asking for proof can also make the agent look again before it answers. Tonight you see if it does.</p>")}
  </section>

  <section class="section" id="demo-1">
    {kicker("Build-along", "10 questions for your coding agent", '<span class="tag demo">★ 22 min · everyone builds</span>')}
    <p class="lede">Everything runs in Cloud Shell, Google's free terminal in the browser, so the agent stays away from the files on your own computer. Copy one box at a time and read what comes back before you go on. Today costs nothing extra: Antigravity is paid by your Google AI plan.</p>
    <div class="callout tip"><p><strong>Only this code.</strong> Do not copy anything from work into this folder. The old system is invented, and so are its customers.</p></div>
    <div class="steps">{steps}</div>
    <div class="callout tip"><p><strong>If something fails.</strong> Every script is safe to run again. If the agent stops because your limit is used up, <code>agy usage</code> shows when it refills, and you go on from the same step. The free plan may be too small for one evening. If it changed a file, bring everything back with <code>git -C ~/pellworth-check/old checkout .</code> and ask again.</p></div>
  </section>

  <section class="section" id="exercise">
    {kicker("Homework", "Before session 2", '<span class="tag exercise">15 min</span>')}
    <ol>
      <li><strong>Write question 11.</strong> Find something in the old system that a quick reader would get wrong. Find the proof first, then ask the agent.</li>
      <li><strong>Think of a system at work, without showing it to any agent.</strong> Which rule in it does nobody write down? Who would you call?</li>
      <li><strong>Leave the folder.</strong> It costs nothing, and session 2 uses the same system.</li>
    </ol>
  </section>

  <section class="section" id="quiz">
    {kicker("Check yourself", "Three questions")}
    <p>Clear all three and session 1 gets stamped in your passport.</p>
    {quiz(questions)}
    <p class="quiz-score"></p>
  </section>

  <section class="section" id="official">
    {kicker("Sources covered", "What this session teaches, and where it came from")}
    <div class="covered">{covered(sources, "Constructed example; the company, the old system, its customers and its orders are invented")}</div>
    <p>Helps with the Professional Agentic Architect exam: section 2.1 on using coding agents effectively. For the research on speed, and for reading a change line by line, see <a href="https://phoebefu6.github.io/learn-ai-coding-with-phoebe/">AI + Coding with Phoebe</a>.</p>
  </section>

  <section class="cheat" id="cheatsheet">
    <h3>Session 1 cheat sheet <span>· pin this</span></h3>
    <div class="grid-2">{cheats(cheat)}</div>
  </section>

  <div class="callout next">
    <span class="nx-pill">Next session</span>
    <p>So far, the agent only read. In session 2 it may do things, and you find out what it could reach if somebody fooled it. Then you build the fence.</p>
  </div>

'''

write_page(1, "01-does-it-know-the-house.html", "Does it know the house?", DESC,
           'Does it <span class="accent">know the house</span>?',
           "Let a coding agent explain an old system. Then ask it 10 questions whose answers you can prove, and count how often it is sure and wrong.",
           """      <span class="chip level">🟡 Practitioner</span>
      <span class="chip audience">Builders who can run commands</span>
      <span class="chip audience">Needs a personal Google account, best with Google AI Pro</span>
      <span class="chip time">45 min, plus the setup</span>""",
           """      <span class="a1" style="flex:1">0-3 · Start</span>
      <span class="a2" style="flex:4">3-18 · The agent, your data, the test</span>
      <span class="a3" style="flex:5">18-40 · Build-along: 10 questions</span>
      <span class="a4" style="flex:1">40-45 · Q&amp;A</span>""",
           "house.js", body)
