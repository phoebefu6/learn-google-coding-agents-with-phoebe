"""Build session 3 so the page and the lab files can never disagree. Run from the repo root."""
from pathlib import Path

from kit import box, card, cheats, covered, fig, kicker, long_box, quiz, rect, step, txt, write_page

LAB, HOME = "labs/03-house-rules", "~/pellworth-check"
MCP = '<a href="https://phoebefu6.github.io/learn-mcp-with-phoebe/">MCP with Phoebe</a>'
ENV = f"source {HOME}/env.sh && cd {HOME}"


def save_as(name):
    code = Path(LAB, name).read_text().rstrip("\n")
    assert "END_OF_FILE" not in code
    return f"cat > {HOME}/{name} <<'END_OF_FILE'\n{code}\nEND_OF_FILE"


def pen(pid):
    return f'<g filter="url(#{pid}Sk)" stroke="#2A2112" stroke-width="2" fill="none" stroke-linecap="round" stroke-linejoin="round">'


def lines(x, y, n, w=96):
    return "".join(f'<path d="M{x} {y + i * 13} L{x + w - (i % 3) * 14} {y + i * 13}"/>' for i in range(n))


a = pen("s3a") + rect(24, 60, 262, 196) + rect(330, 60, 262, 196) + rect(636, 60, 262, 196)
a += rect(56, 88, 132, 100, "#EBD9B0") + lines(72, 106, 6)
a += rect(362, 88, 132, 30, "#EBD9B0") + lines(378, 103, 1) + rect(362, 126, 132, 62) + '<path d="M494 157 L528 157 L528 103 L500 103" stroke-dasharray="5 6" marker-end="url(#s3aAr)"/>'
a += rect(668, 88, 90, 30, "#EBD9B0") + lines(682, 103, 1, 62) + '<path d="M762 103 L800 103" marker-end="url(#s3aAr)"/><ellipse cx="840" cy="92" rx="32" ry="10" fill="#EFF3FA"/><path d="M808 92 L808 134 C808 148 872 148 872 134 L872 92"/></g>'
for x, h, s1, s2 in [(155, "Rules file", "The whole page is read", "before every task"), (461, "Skill", "Only its label is read. It opens", "when a task fits"), (767, "MCP server", "A tool that asks another system", "for what is true now")]:
    a += txt("s3aH", x, 44, h, True) + txt("s3aS", x, 216, s1, True) + txt("s3aS", x, 236, s2, True)
a += txt("s3aS", 428, 161, "closed until needed", True)
fig_a = fig("s3a", 924, 276, "Three places. The whole rules file is read before every task. For a skill, only the label is read, and it opens when a task fits. An MCP server is a tool that asks another system for what is true now.", a,
            "the coloured part takes space before every task, even if nobody needs it.")

b = pen("s3b") + rect(24, 106, 150, 80) + "".join(rect(250, y, 170, 46, f) for y, f in ((40, "#FFFFFF"), (94, "#FFFFFF"), (148, "#FFFFFF"), (202, "#EBD9B0"))) + rect(500, 106, 170, 80) + rect(746, 106, 154, 80, "#EFF3FA")
b += "".join(f'<path d="M178 146 L244 {y}" marker-end="url(#s3bAr)"/><path d="M424 {y} L494 146" marker-end="url(#s3bAr)"/>' for y in (63, 117, 171, 225)) + '<path d="M674 146 L740 146" marker-end="url(#s3bAr)"/></g>'
b += txt("s3bH", 99, 140, "One task", True) + txt("s3bS", 99, 162, "the same words", True)
for y, t in ((68, "without rules, 3 times"), (122, "with a rules file, 3 times"), (176, "as a skill, once")):
    b += txt("s3bS", 335, y, t, True)
b += txt("s3bS", 335, 230, "your own idea, later", True) + txt("s3bH", 585, 140, "A script counts", True) + txt("s3bS", 585, 162, "8 rules, yes or no", True) + txt("s3bH", 823, 140, "A table", True) + txt("s3bS", 823, 162, "not a feeling", True)
fig_b = fig("s3b", 924, 272, "One task with the same words runs three times without rules, three times with a rules file and once as a skill. Later you can add your own idea. A script counts eight rules, yes or no, and makes a table.", b,
            "one run can be good by accident. Three runs show a habit.")

steps = "".join([
    step("<strong>Set up the house.</strong> The script asks you to invent a name for the team that owns the reports. It writes that name into the first rule, so no agent can guess it. Wait for <code>READY</code>.",
         long_box("The setup script", save_as("setup3.sh")), box("Run on its own", f"{ENV}\nbash setup3.sh")),
    step("<strong>Three runs without rules.</strong> The agent writes a small report: which customers ordered nothing in March? It gets no house rules. This takes a few minutes, so go on reading while it works.",
         long_box("The test script", save_as("house.py")), box("Without rules", f"{ENV}\npython3 house.py none")),
    step("<strong>Read the eight rules.</strong> Before you go on, guess: which ones does the agent keep anyway, although nobody told it?",
         box("The rules file", f"{ENV}\ncat house/AGENTS.md")),
    step("<strong>Three runs with a rules file.</strong> Now <code>AGENTS.md</code> lies in the work folder. Nothing in the task mentions it. Antigravity finds it by its name.",
         box("With rules", f"{ENV}\npython3 house.py rules")),
    step("<strong>One run with a skill.</strong> The same eight rules, in another place. The agent sees only a name and a description, and must decide by itself to open it. Read the description first: would you open it for this task?",
         box("As a skill", f"{ENV}\ncat house/SKILL.md\npython3 house.py skill")),
    step("<strong>Look at the reading space.</strong> Start Antigravity in the work folder and type <code>/context</code>. Find the row for skills, and compare it with the system's own rows. Leave with <code>/exit</code>.",
         box("Start it", f"{ENV}/work\nagy")),
    step("<strong>Read one report yourself.</strong> A script can count rules. It cannot tell you if you like the code. Read the version with rules next to one without.",
         box("Two versions", f"{ENV}\ncat house/quiet-none-1.py\necho ----------------\ncat house/quiet-rules-1.py")),
    step("<strong>Choose what stays.</strong> Look at the table. Which rule changed the most? Which one would you delete? Then write one rule for a project of yours.",
         long_box("Three answers", save_as("choose.py")), box("The table, then your answers", f"{ENV}\npython3 house.py table\npython3 choose.py")),
    step("<strong>Prove it.</strong> The check changes nothing and prints no addresses, so its output is safe to share. You want <code>9 of 9 ready</code>. The log also shows your results from sessions 1 and 2.",
         long_box("The check", save_as("check3.py")), box("Check everything", f"{ENV}\npython3 check3.py")),
])

questions = [
    (1, "1 · Your team has a guide for closing the month: 40 lines, used once a month. Where does it go?",
     ["Into the rules file, so that nobody forgets it", "Into a skill, with a clear description of when to use it", "Into every task, by copy and paste", "Into an MCP server"],
     "A rules file is read before every task, also when nobody closes a month. A skill shows only its description, and opens when the task fits."),
    (2, "2 · Without any rules, the agent used question marks in its SQL three times out of three. What do you do with that rule?",
     ["Write it in capital letters", "Say it twice", "Consider deleting it, or let a script check it", "Turn it into an MCP server"],
     "The rule takes space and changed nothing in this test. If a mistake would be serious, a check is stronger than a sentence. You build such a check in session 5."),
    (0, "3 · You change one rule, run the task once, and the result looks better. What do you know now?",
     ["Not much, so run both versions a few times and count", "The new rule works", "The old rule was wrong", "The agent has learned the rule forever"],
     "The same task gives a different result each time. One good run may be an accident. And the agent does not remember: it reads the rules again before every task."),
]
sources = [("Rules: AGENTS.md and rules folders", "https://antigravity.google/docs/rules/"),
           ("Skills", "https://antigravity.google/docs/skills/"),
           ("MCP servers in Antigravity", "https://antigravity.google/docs/mcp/"),
           ("See what fills the reading space", "https://antigravity.google/docs/cli/commands/context/")]
cheat = [("Rules file", "Short, always true, impossible to guess. It is read before every task."),
         ("Skill", "Long steps for one kind of task. The description decides if it opens."),
         ("MCP server", "For what is true now, or lives in another system."),
         ("Nowhere", "What the agent does anyway, and what it can look up."),
         ("Test a rule", "Same task, a few times without it, a few times with it, and count."),
         ("A rule is a request", "If it must never break, use a check or a fence.")]
DESC = "Session 3 of 6. Write house rules for a coding agent, run the same task with and without them, and count which rules it keeps."

body = f'''  <section class="section" id="intro">
    {kicker("Part 0", "Where we start")}
    <p class="lede">The agent has a safe place to work. Every morning, Wei starts it and types the same sentences: put the owner in the first line, begin every error with PW, write down what you changed.</p>
    <p>On Wednesday Wei forgets one of them. The report comes back, and it is good code. But nobody knows who owns it, and Jun, who answers the phone, searches for an error that does not start with PW. An agent does not remember yesterday. So the house must tell it, every time, without Wei. And then somebody must check if it listens.</p>
    <div class="legend">
      <span class="pill">🎫 Clear all three quiz questions to stamp your passport</span>
      <span class="pill">Live = presented in the 45 minutes</span>
      <span class="pill">Self-study = more depth, after class</span>
      <span class="pill">★ Build-along = do it yourself</span>
    </div>
    <div class="callout tip"><p><strong>Start now, read later.</strong> Do steps 1 and 2 of the <a href="#demo-1">build-along</a> first. The agent needs a few minutes for its three runs, and you can read in the meantime.</p></div>
    <div class="callout win"><p><strong>★ What you walk out with tonight.</strong> A table that shows which house rules work, and which ones only take up space.</p></div>
  </section>

  <section class="section" id="part-1">
    {kicker("Part 1 · covers the places", "Where can you write it down?", '<span class="tag concept">5 min live</span>')}
    <p class="lede">There are three places for what an agent should know. They differ in one thing: when does the agent read it?</p>
    {fig_a}
    {card("live", "What makes a good rule", 3, "<p><strong>Impossible to guess.</strong> &quot;Errors start with PW&quot; tells the agent something new. &quot;Write good code&quot; does not.</p><p><strong>Easy to check.</strong> A script or a person can say yes or no.</p><p><strong>Always true.</strong> If it counts only for reports, it belongs in a skill for reports.</p>", True)}
    {card("self", "Where Antigravity looks", 3, "<p>It reads <code>AGENTS.md</code> or <code>GEMINI.md</code> in your folder and in the folders above it, up to the top of the project. A file in your home folder counts for every project. All of them are added together. One file may have 24,000 bytes, and all active rules share a budget of 20,000 tokens.</p><p>Skills live in <code>.agents/skills</code>, each in its own folder with a file named <code>SKILL.md</code>. Other agents know both ideas. Some use other file names, for example <code>CLAUDE.md</code>.</p>")}
  </section>

  <section class="section" id="part-2">
    {kicker("Part 2 · covers the space", "Where does it belong?", '<span class="tag concept">5 min live</span>')}
    <p class="lede">Everything that is always read takes space and attention from the real task. So a long rules file is not a safe rules file. Put each thing in the place where it costs least.</p>
    <div class="cost" id="places"></div>
    <div class="callout tip"><p><strong>Try this.</strong> First put everything in the rules file and look at the bar. Then find a better place for each one.</p></div>
    {card("self", "When is an MCP server worth it?", 2, "<p>When the answer changes, or lives in another system: today's stock, a parcel, a ticket. The server gives the agent a tool, and the tool asks at the moment when it is needed.</p><p>But every tool also brings a description that takes space, and every server is one more door. Connect only what the task needs, and read session 2 again before you connect one that can write. To build your own server, see " + MCP + ".</p>")}
  </section>

  <section class="section" id="part-3">
    {kicker("Part 3 · covers the count", "Does it listen?", '<span class="tag concept">5 min live</span>')}
    <p class="lede">Most teams write rules, look at one result and feel better. We count instead. The task stays the same, and only the rules change.</p>
    {fig_b}
    {card("live", "How to read the table", 3, "<p><strong>Kept with rules, not without:</strong> the rule works. Keep it.</p><p><strong>Kept both times:</strong> the agent does it anyway. The rule only takes space.</p><p><strong>Broken both times:</strong> the rule is unclear, or it is lost in a long text. Write it shorter, or check it with a script.</p>", True)}
    {card("live", "A rule is a request", 2, "<p>Even a good rule is kept most of the time, not always. For a line in the first row of a file, that is fine. For &quot;never change an old invoice&quot;, it is not. What must never break needs a check that stops the work, or a fence. Three runs are also a small test: they show a habit, not a promise.</p>", True)}
  </section>

  <section class="section" id="demo-1">
    {kicker("Build-along", "Seven runs, one table", '<span class="tag demo">★ 22 min · everyone builds</span>')}
    <p class="lede">The agent writes the same report seven times. Its permissions forbid it to run anything, so it only writes files. Our script then runs its code in a closed box without a network, and compares the result with the data. Open <a href="https://shell.cloud.google.com">Cloud Shell</a>. Today costs nothing extra, but seven runs use more of your plan's limit than the last sessions.</p>
    <div class="steps">{steps}</div>
    <div class="callout tip"><p><strong>If something fails.</strong> Every finished run is saved. If your limit is used up or Cloud Shell closes, start the same command again later, and it goes on with the missing run. To repeat one kind, add the word <code>again</code>, for example <code>python3 house.py rules again</code>.</p></div>
  </section>

  <section class="section" id="exercise">
    {kicker("Homework", "Before session 4", '<span class="tag exercise">15 min</span>')}
    <ol>
      <li><strong>Make it shorter.</strong> Delete two rules from <code>house/AGENTS.md</code> that changed nothing. Run <code>python3 house.py rules again</code>. Is the result still good?</li>
      <li><strong>Ask a colleague.</strong> &quot;What do you explain to every new person?&quot; Write the answer as one rule that a script could check.</li>
      <li><strong>Leave the folder.</strong> Session 4 uses it again.</li>
    </ol>
  </section>

  <section class="section" id="quiz">
    {kicker("Check yourself", "Three questions")}
    <p>Clear all three and session 3 gets stamped in your passport.</p>
    {quiz(questions)}
    <p class="quiz-score"></p>
  </section>

  <section class="section" id="official">
    {kicker("Sources covered", "What this session teaches, and where it came from")}
    <div class="covered">{covered(sources, "Constructed example; the company, the people, the rules and the data are invented")}</div>
    <p>Helps with the Professional Agentic Architect exam: section 2.1 on using coding agents effectively.</p>
  </section>

  <section class="cheat" id="cheatsheet">
    <h3>Session 3 cheat sheet <span>· pin this</span></h3>
    <div class="grid-2">{cheats(cheat)}</div>
  </section>

  <div class="callout next">
    <span class="nx-pill">Next session</span>
    <p>So far the agent has only added something new. In session 4 it changes the price code, which has no tests. First you save what the old code does for 1,000 orders. Then you find out if the new code still says the same.</p>
  </div>

'''

write_page(3, "03-tell-it-once.html", "Tell it once", DESC,
           'Tell it <span class="accent">once</span>',
           "Write down your house rules, give the agent the same task with and without them, and count which ones it keeps.",
           """      <span class="chip level">🟠 Builder</span>
      <span class="chip audience">Builders who can run commands</span>
      <span class="chip audience">Needs the folder from session 2</span>
      <span class="chip time">45 min</span>""",
           """      <span class="a1" style="flex:1">0-3 · Start</span>
      <span class="a2" style="flex:4">3-18 · Three places, one count</span>
      <span class="a3" style="flex:5">18-40 · Build-along: seven runs</span>
      <span class="a4" style="flex:1">40-45 · Q&amp;A</span>""",
           "places.js", body)
