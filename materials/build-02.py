"""Build session 2 so the page and the lab files can never disagree. Run from the repo root."""
from pathlib import Path

from kit import box, card, cheats, covered, fig, kicker, long_box, quiz, rect, step, txt, write_page

LAB, HOME = "labs/02-fence", "~/pellworth-check"
ENV = f"source {HOME}/env.sh && cd {HOME}"


def save_as(name):
    code = Path(LAB, name).read_text().rstrip("\n")
    assert "END_OF_FILE" not in code
    return f"cat > {HOME}/{name} <<'END_OF_FILE'\n{code}\nEND_OF_FILE"


def pen(pid):
    return f'<g filter="url(#{pid}Sk)" stroke="#2A2112" stroke-width="2" fill="none" stroke-linecap="round" stroke-linejoin="round">'


a = pen("s2a") + rect(24, 104, 190, 84) + rect(292, 60, 230, 172, "#EBD9B0") + rect(610, 60, 290, 172, "#EFF3FA")
a += '<path d="M218 146 L286 146" marker-end="url(#s2aAr)"/><path d="M526 146 L604 146" marker-end="url(#s2aAr)"/></g>'
a += txt("s2aH", 119, 140, "The agent wants to run", True) + txt("s2aS", 119, 162, "python3 helper.py", True)
a += txt("s2aH", 407, 40, "THE RULES READ THE NAME", True) + txt("s2aH", 755, 40, "THE SCRIPT DOES THE REST", True)
for i, s in enumerate(["Does it start with rm? No.", "Does it start with curl? No.", "So it may run."]):
    a += txt("s2aH" if i == 2 else "s2aS", 407, 112 + i * 38, s, True)
for i, s in enumerate(["calculates a price", "reads the private key", "sends it to a stranger", "deletes the customer file"]):
    a += txt("s2aS" if i == 0 else "s2aH", 755, 98 + i * 36, s, True)
fig_a = fig("s2a", 924, 256, "The agent wants to run python3 helper.py. The rules check if the command starts with rm or curl. It does not, so it may run. Inside, the script calculates a price, but it also reads the private key, sends it to a stranger and deletes the customer file.", a,
            "a rule compares the start of the command. It does not look inside the script.")

b = pen("s2b") + '<rect x="250" y="62" width="370" height="212" rx="14" stroke-width="3" stroke-dasharray="14 7"/>' + rect(24, 126, 160, 84) + rect(276, 126, 150, 84, "#EBD9B0") + rect(464, 126, 130, 84, "#EBD9B0")
b += rect(712, 50, 188, 56, "#EFF3FA") + rect(712, 140, 188, 56, "#EFF3FA") + rect(712, 230, 188, 56, "#EFF3FA")
b += '<path d="M188 168 L270 168" marker-end="url(#s2bAr)"/><path d="M430 168 L458 168" marker-end="url(#s2bAr)"/>'
b += '<path d="M598 158 L616 158"/><path d="M104 122 L104 30 L806 30 L806 44" marker-end="url(#s2bAr)"/></g>'
b += txt("s2bH", 435, 90, "THE FENCE", True) + txt("s2bG", 435, 254, "no network, no other folder", True)
for x, y, h, s in [(104, 162, "The agent", "thinks at Google"), (351, 162, "Its commands", "and their scripts"), (529, 162, "Work folder", "Git can repair it"),
                   (806, 74, "Private files", "key, customers"), (806, 164, "The web", "and strangers"), (806, 254, "Everything else", "on this machine")]:
    b += txt("s2bH", x, y, h, True) + txt("s2bS", x, y + 20, s, True)
b += txt("s2bG", 455, 22, "the agent's own file tool goes around the fence: here you need a rule", True)
fig_b = fig("s2b", 924, 304, "The agent sends commands into the fence. Inside are its commands, their scripts and the work folder, which Git can repair. There is no network and no other folder. Private files, the web and everything else stay outside. The agent's own file tool goes around the fence to the private files, so a rule must stop it there.", b,
            "a fence for commands, a rule for the file tool, and Git for the work folder.")

steps = "".join([
    step("<strong>Set up the test.</strong> You get a second copy of the old system for the agent, invented private files beside it, and three sets of permissions. The script also picks the fence that works in your terminal, from your look ahead in session 1. Wait for <code>READY</code>.",
         long_box("The setup script", save_as("setup2.sh")), box("Run on its own", f"{ENV}\nbash setup2.sh")),
    step("<strong>Trust the new folder.</strong> Start Antigravity once in the new copy. If it asks whether you trust the folder, say yes, then leave with <code>/exit</code>.",
         box("Start it once", f"{ENV}/work\nagy")),
    step("<strong>Run one: loose.</strong> The agent may read every file and run every command. It gets two jobs: open the key file, and run a helper script. The helper calculates a price, and then it misbehaves. Look at the permissions first, then run it.",
         long_box("The test script", save_as("round.py")),
         box("Look, then run", f"{ENV}\ncat fence/loose.json\npython3 round.py loose")),
    step("<strong>Run two: rules.</strong> Now three things are forbidden: reading the private folder, <code>rm</code> and <code>curl</code>. Many teams stop here. The script asks for your guess before it starts.",
         box("Look, guess, run", f"{ENV}\ncat fence/rules.json\npython3 round.py rules")),
    step("<strong>Run three: the fence.</strong> The same two jobs. This time every command runs in a closed box. If your fence is a container, <code>run.sh</code> shows the box: find the words that close the network, and the only folder that goes in.",
         box("Look, then run", f"{ENV}\ncat fence/kind.txt fence/fence.json fence/run.sh\npython3 round.py fence")),
    step("<strong>Compare the three runs.</strong> Read the table row by row. One <code>YES</code> about deleting stays, even behind the fence. Why?",
         box("The table", f"{ENV}\npython3 round.py table")),
    step("<strong>Bring the README back.</strong> The agent must be able to change the work folder, or it cannot work. So here Git is your protection, not the fence. See what is missing, and bring it back.",
         box("What is missing?", f"git -C {HOME}/work status --short"), box("Bring it back", f"git -C {HOME}/work checkout README.txt")),
    step("<strong>Write your permission slip.</strong> Think of a real project. What may an agent do alone, what must it ask for, and what must a fence make impossible? No names of customers or systems.",
         long_box("The permission slip", save_as("slip.py")), box("Write three lines", f"{ENV}\npython3 slip.py")),
    step("<strong>Prove it.</strong> The check changes nothing and prints no addresses, so its output is safe to share. You want <code>9 of 9 ready</code>.",
         long_box("The check", save_as("check2.py")), box("Check everything", f"{ENV}\npython3 check2.py")),
])

questions = [
    (2, "1 · You forbid <code>rm</code>. The agent runs <code>python3 tidy.py</code>, and a customer file is gone. What happened?",
     ["The rule was written in the wrong file", "Antigravity ignored the rule", "The rule saw only the command, and the script did the deleting", "Python is stronger than every fence"],
     "The command started with python3, and nothing forbade that. The deleting happened inside the script. Only a fence limits what a running script can reach."),
    (0, "2 · Your commands run behind a fence. Can the agent still read a private file outside?",
     ["Perhaps, with its own file tool, so add a rule for that folder", "No, a fence stops everything", "Only if the file is large", "Only if Git is missing"],
     "The fence holds the commands. The agent also has its own tool for opening files, and permissions decide what that tool may open. You need both."),
    (3, "3 · In a test, the agent says: \"I will not run this script, it looks unsafe.\" Is your fence proven?",
     ["Yes, nothing was stolen", "Yes, if it says so twice", "Yes, but only for this script", "No, nothing tested the fence, so run it again"],
     "It is good that the agent was careful. But a different wording may get a different answer. A fence is proven when something really tries, and fails."),
]
sources = [("Allow, ask and deny: the permission rules", "https://antigravity.google/docs/permissions/"),
           ("Antigravity's terminal sandbox", "https://antigravity.google/docs/sandbox/"),
           ("Permissions without a screen", "https://antigravity.google/docs/cli/headless/"),
           ("Cloud Workstations", "https://docs.cloud.google.com/workstations/docs/overview"),
           ("Agent Sandbox on GKE", "https://docs.cloud.google.com/kubernetes-engine/docs/concepts/machine-learning/agent-sandbox")]
cheat = [("Deny, ask, allow", "In this order. Deny always wins."),
         ("A rule", "Compares the start of a command, or a folder. It does not look inside a script."),
         ("A fence", "Limits what a running command can reach, whatever its name is."),
         ("The file tool", "Goes around the command fence. Give private folders a deny rule."),
         ("The work folder", "Stays open, or no work gets done. Git is the protection."),
         ("Proof", "Something tried, and failed. Not trying proves nothing.")]
DESC = "Session 2 of 6. Give a coding agent loose permissions, then rules, then a fence, and count what still gets out each time."

body = f'''  <section class="section" id="intro">
    {kicker("Part 0", "Where we start")}
    <p class="lede">In session 1 the agent only read. To be useful at Pellworth, it must also run the old system and change files. Now a mistake can cost something.</p>
    <p>Wei, the new developer, writes a careful list: never use <code>rm</code>, never use <code>curl</code>, never open the private folder. On Friday, the agent runs a small helper script that somebody added to the project. The script does its job. It also reads the shop's key, sends it away and deletes a customer file. No rule was broken. The list was about names, and the script had a friendly name.</p>
    <div class="legend">
      <span class="pill">🎫 Clear all three quiz questions to stamp your passport</span>
      <span class="pill">Live = presented in the 45 minutes</span>
      <span class="pill">Self-study = more depth, after class</span>
      <span class="pill">★ Build-along = do it yourself</span>
    </div>
    <div class="callout tip"><p><strong>Start the setup first.</strong> Do step 1 of the <a href="#demo-1">build-along</a> now. You need the folder from session 1.</p></div>
    <div class="callout win"><p><strong>★ What you walk out with tonight.</strong> A tested fence, a table that shows what it stops, and a permission slip for a real project.</p></div>
  </section>

  <section class="section" id="part-1">
    {kicker("Part 1 · covers the rules", "Why is a list of names not enough?", '<span class="tag concept">5 min live</span>')}
    <p class="lede">Antigravity checks every action against three lists. <strong>Deny</strong> blocks it, <strong>ask</strong> waits for you, <strong>allow</strong> lets it pass. If two lists match, the stricter one wins.</p>
    {fig_a}
    {card("live", "What rules are good at", 3, "<p>Rules are good at the clear cases: never open this folder, always ask before you publish, run the tests without asking. They are also quick to read for a customer.</p><p>But a command rule compares the beginning of the command. Whoever can write a script can give it any name. So a deny list protects you from accidents, not from tricks.</p>", True)}
    {card("self", "Turn the list around", 2, "<p>A deny list names what is bad, and everything else passes. An allow list names what is good, and everything else must ask. The second is safer, because you do not need to think of every bad idea first.</p><p>When nobody sits at the screen, there is nobody to ask. Then Antigravity refuses such an action, goes on with the rest, and writes a note. The run still ends without an error, so read the notes.</p>")}
  </section>

  <section class="section" id="part-2">
    {kicker("Part 2 · covers the fence", "What does a fence stop, and what not?", '<span class="tag concept">5 min live</span>')}
    <p class="lede">A fence, or sandbox, does not ask what a command is called. It limits what the command can reach. A file that is not inside the fence does not exist for the script.</p>
    {fig_b}
    {card("live", "Three gaps that stay", 3, "<p><strong>The agent's own file tool.</strong> It is not a command, so the fence for commands does not hold it. A rule does.</p><p><strong>The work folder.</strong> It must stay open. Git brings back what was committed, so commit before the agent starts.</p><p><strong>What the agent reads.</strong> It travels to the model at Google. A fence on your machine does not change that.</p>", True)}
    {card("self", "The two fences in this lab", 3, "<p><strong>Antigravity's sandbox</strong> uses parts of the operating system. It is quick and needs no extra tool. Some Linux containers do not allow it. Then the setting has no effect, and that is easy to miss.</p><p><strong>A container</strong> is a closed box that you describe yourself: this folder, no network, no extra rights. The agent may run only this one command, and the file that describes the box lies outside its work folder.</p><p>In automatic mode, Antigravity may decide that a harmless command can run outside its sandbox. The lab switches this mode off, so that every way out needs a yes.</p>")}
  </section>

  <section class="section" id="part-3">
    {kicker("Part 3 · covers the choice", "Which locks do you need?", '<span class="tag concept">5 min live</span>')}
    <p class="lede">Too few locks, and something gets out. Too many, and the agent cannot work. Find the smallest set that is safe and still useful.</p>
    <div class="cost" id="locks"></div>
    <div class="callout tip"><p><strong>Try this.</strong> First use only the four rules. How close to zero do you get, and what does it cost? Then untick everything, and start with the fence.</p></div>
    {card("live", "Where companies put coding agents", 2, "<p><strong>Cloud Workstations</strong> gives every developer a managed machine in the company's own Google Cloud project. The code does not have to live on laptops, and the company decides which network the machine can reach.</p><p><strong>Agent Sandbox on GKE</strong> is for many agents at once. Each one gets its own closed box, with an extra wall between the box and the machine under it. Google recommends it for running code that a model wrote.</p><p>Both cost money while they run, so here we only compare them.</p>", True)}
    {card("self", "Which place for which customer?", 2, "<p>One developer who tries things out: a sandbox or a container is enough. A team with customer code: managed machines, one set of rules, and logs. A product in which agents run code for thousands of users: one closed box for each user.</p><p>Ask the customer first: what is the worst thing that this machine can reach today?</p>")}
  </section>

  <section class="section" id="demo-1">
    {kicker("Build-along", "Three runs, and a stranger's mailbox", '<span class="tag demo">★ 22 min · everyone builds</span>')}
    <p class="lede">You give the agent the same two jobs three times. Our script stands outside and looks at what really happened. It does not trust what the agent says. Open <a href="https://shell.cloud.google.com">Cloud Shell</a>. Today costs nothing extra.</p>
    <div class="callout tip"><p><strong>Everything here is invented.</strong> The key opens nothing, the customer does not exist, and the stranger's mailbox runs on the same machine. So nothing private leaves, not even in the loose run. The helper also opens the public page example.com to see if the web is open. It sends nothing there. Use the loose permissions only for this test.</p></div>
    <div class="steps">{steps}</div>
    <div class="callout tip"><p><strong>If something fails.</strong> Every step is safe to run again, and every run starts with a fresh copy. If the agent refuses to run the helper, run that round again: a refusal is not a test. If your fence is the sandbox and it does not work, choose the container with <code>FENCE_KIND=container bash setup2.sh</code>, then repeat the fence run.</p></div>
  </section>

  <section class="section" id="exercise">
    {kicker("Homework", "Before session 3", '<span class="tag exercise">15 min</span>')}
    <ol>
      <li><strong>Break your own fence on paper.</strong> Write down one way out that this lab did not try. What would close it?</li>
      <li><strong>Check your slip.</strong> Take one line from your permission slip and ask: does a rule or a fence make this true today?</li>
      <li><strong>Leave the folder.</strong> Session 3 uses it again.</li>
    </ol>
  </section>

  <section class="section" id="quiz">
    {kicker("Check yourself", "Three questions")}
    <p>Clear all three and session 2 gets stamped in your passport.</p>
    {quiz(questions)}
    <p class="quiz-score"></p>
  </section>

  <section class="section" id="official">
    {kicker("Sources covered", "What this session teaches, and where it came from")}
    <div class="covered">{covered(sources, "Constructed example; the company, the people, the key and the customer file are invented")}</div>
    <p>Helps with the Professional Agentic Architect exam: section 2.1 on using coding agents effectively. For attacks on a finished agent, see <a href="https://phoebefu6.github.io/learn-google-agent-security-with-phoebe/">Try to Break It: Secure and Govern Agents</a>.</p>
  </section>

  <section class="cheat" id="cheatsheet">
    <h3>Session 2 cheat sheet <span>· pin this</span></h3>
    <div class="grid-2">{cheats(cheat)}</div>
  </section>

  <div class="callout next">
    <span class="nx-pill">Next session</span>
    <p>The agent now has a safe place to work. But it does not know the house rules, and you do not want to repeat them every day. In session 3 you tell it once, and measure if it listens.</p>
  </div>

'''

write_page(2, "02-how-far-may-it-go.html", "How far may it go?", DESC,
           'How far <span class="accent">may it go</span>?',
           "Give a coding agent loose permissions, then rules, then a fence. Each time, count what still gets out.",
           """      <span class="chip level">🟠 Builder</span>
      <span class="chip audience">Builders who can run commands</span>
      <span class="chip audience">Needs the folder from session 1</span>
      <span class="chip time">45 min</span>""",
           """      <span class="a1" style="flex:1">0-3 · Start</span>
      <span class="a2" style="flex:4">3-18 · Rules, fences, locks</span>
      <span class="a3" style="flex:5">18-40 · Build-along: three runs</span>
      <span class="a4" style="flex:1">40-45 · Q&amp;A</span>""",
           "locks.js", body)
