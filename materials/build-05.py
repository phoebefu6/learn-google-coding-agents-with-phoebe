"""Build session 5 so the page and the lab files can never disagree. Run from the repo root."""
from pathlib import Path

from kit import box, card, cheats, covered, fig, kicker, long_box, quiz, rect, step, txt, write_page

LAB, HOME = "labs/05-second-eyes", "~/pellworth-check"
ENV = f"source {HOME}/env.sh && cd {HOME}"
SAVE = (f'cd {HOME}/work\ngit add shop/parts.py shop/reports/top_customers.py\n'
        'git -c user.name=Pellworth -c user.email=old@pellworth.example commit -q -m "Faster report, safe search"\ngit --no-pager log --oneline -3')


def save_as(name):
    code = Path(LAB, name).read_text().rstrip("\n")
    assert "END_OF_FILE" not in code
    return f"cat > {HOME}/{name} <<'END_OF_FILE'\n{code}\nEND_OF_FILE"


def pen(pid):
    return f'<g filter="url(#{pid}Sk)" stroke="#2A2112" stroke-width="2" fill="none" stroke-linecap="round" stroke-linejoin="round">'


a = pen("s5a") + rect(24, 118, 176, 84) + rect(282, 118, 176, 84) + '<path d="M618 92 L706 160 L618 228 L530 160 Z" fill="#EBD9B0"/>' + rect(772, 118, 128, 84, "#EFF3FA")
a += '<path d="M204 160 L276 160" marker-end="url(#s5aAr)"/><path d="M462 160 L524 160" marker-end="url(#s5aAr)"/><path d="M710 160 L766 160" marker-end="url(#s5aAr)"/><path d="M618 88 L618 50 L112 50 L112 112" marker-end="url(#s5aAr)"/></g>'
a += txt("s5aH", 112, 154, "The agent works", True) + txt("s5aS", 112, 176, "and repairs", True) + txt("s5aH", 370, 154, "&quot;I am finished&quot;", True) + txt("s5aS", 370, 176, "it wants to stop", True)
a += txt("s5aH", 618, 156, "The hook", True) + txt("s5aS", 618, 176, "runs all checks", True) + txt("s5aH", 836, 154, "Stop", True) + txt("s5aS", 836, 176, "now it may", True)
a += txt("s5aG", 365, 36, "something fails: go on, and this is what is wrong", True) + txt("s5aG", 738, 142, "all pass", True)
fig_a = fig("s5a", 924, 252, "The agent works and says: I am finished. The hook runs all checks. If something fails, the agent must go on, and hears what is wrong. Only when all checks pass may it stop.", a,
            "the agent does not choose if the checks run. The hook runs them every time.")

b = pen("s5b") + rect(24, 104, 130, 84) + rect(226, 60, 176, 172, "#EBD9B0") + rect(464, 60, 176, 172, "#EBD9B0") + rect(702, 60, 198, 172, "#EFF3FA")
b += "".join(f'<path d="M{x1} 146 L{x2} 146" marker-end="url(#s5bAr)"/>' for x1, x2 in ((158, 220), (406, 458), (644, 696))) + "</g>"
b += txt("s5bH", 89, 140, "A change", True) + txt("s5bS", 89, 162, "looks good", True)
for x, h, rows in [(314, "The checks", ("the same every time", "find what you know", "blind for the rest")), (552, "A second agent", ("starts fresh", "reads every line", "may be wrong")), (801, "You", ("know the customer", "decide what is noise", "sign with your name"))]:
    b += txt("s5bH", x, 96, h, True) + "".join(txt("s5bS", x, 130 + i * 32, r, True) for i, r in enumerate(rows))
fig_b = fig("s5b", 924, 262, "A change that looks good passes three pairs of eyes. The checks are the same every time and find what you know, but are blind for the rest. A second agent starts fresh and reads every line, but may be wrong. You know the customer, decide what is noise, and sign with your name.", b,
            "each pair of eyes misses something else. That is why you need all three.")

steps = "".join([
    step("<strong>Set up.</strong> First save the script of this session, then run the setup. It keeps today's answers of the old report and the old search, and prepares the hook and the reviewer. Wait for <code>READY</code>.",
         long_box("The script of this session", save_as("eyes.py")), long_box("The setup script", save_as("setup5.sh")), box("Run on its own", f"{ENV}\nbash setup5.sh")),
    step("<strong>Be the stranger.</strong> See what the old search box gives away. Then run the six checks on today's code. Two of them must fail, or they are useless.",
         box("The attack, then the checks", f"{ENV}\npython3 eyes.py attack\npython3 eyes.py checks")),
    step("<strong>Ask the hook.</strong> The hook is a small script that Antigravity calls when the agent wants to stop. Look at its two files, then call it yourself. It must say <code>continue</code>.",
         box("Look, then ask", f"{ENV}\ncat eyes/hooks.json eyes/gate.sh\npython3 eyes.py hook")),
    step("<strong>Let the agent work, with the hook switched on.</strong> It gets both jobs: a faster report and a safe search. Nobody tells it the limit of 20 questions. If it stops too early, the hook sends it back with the reason. This takes a few minutes, so read Part 3 in the meantime.",
         box("Two jobs, one hook", f"{ENV}\npython3 eyes.py fix")),
    step("<strong>Read it, then save it.</strong> Start with the search, because it is short and dangerous. If you agree, save the change in Git.",
         box("Read", f"git -C {HOME}/work --no-pager diff -- shop/parts.py shop/reports/top_customers.py"), box("Save", SAVE)),
    step("<strong>Now read a colleague's change.</strong> Wei did the same two jobs, and all six checks pass. Would you sign? Type the numbers of the lines that worry you. Take five minutes. Do not ask an agent.",
         box("You read first", f"{ENV}\npython3 eyes.py wei")),
    step("<strong>Then the second agent reads it.</strong> It starts fresh, it may only read, and it does not know who wrote the change. The table shows who found what.",
         box("The reviewer, then the table", f"{ENV}\npython3 eyes.py review\npython3 eyes.py table")),
    step("<strong>Turn a finding into a check.</strong> The six checks never tried the family field. From now on, a seventh one does. If it says <code>NOT YET</code> for your own change, let the agent repair it with the second box, and save again.",
         box("Learn", f"{ENV}\npython3 eyes.py learn"), box("Only if one check says NOT YET", f"{ENV}\npython3 eyes.py fix\n{SAVE}")),
    step("<strong>Sign, and prove it.</strong> Write three sentences about your own change. The third one is the most useful: what did nobody check? Then run the check. You want <code>9 of 9 ready</code>.",
         box("Your note", f"{ENV}\npython3 eyes.py note"), long_box("The check", save_as("check5.py")), box("Check everything", f"{ENV}\npython3 check5.py")),
])

questions = [
    (2, "1 · AGENTS.md says: \"Always run the checks before you finish.\" The hook does the same. Why do you want the hook?",
     ["It is shorter", "The agent understands it better", "The agent can forget a rule, but it cannot skip the hook", "Hooks make the agent faster"],
     "A rule is a request that the model reads. A hook is a program that runs around the model. It does not depend on what the model remembers."),
    (0, "2 · Your hook script crashes, because Docker is not running. What does Antigravity do?",
     ["It ignores the hook and goes on, so the script must catch its own errors", "It stops the agent for safety", "It repairs the script", "It asks your administrator"],
     "A crash counts as no answer. So the lab's hook always answers: if the checks break, it says continue, and names the reason. A guard that falls asleep silently is worse than no guard."),
    (3, "3 · All checks pass, and the second agent found nothing. Who signs the change?",
     ["The second agent", "The first agent, because it knows the code best", "Nobody, because the checks passed", "A person, who also says what nobody checked"],
     "Checks find what somebody thought of before. The second agent has no name and no customer. The person who signs answers for the change, and knows which question is still open."),
]
sources = [("Hooks: events, answers, and what happens in a crash", "https://antigravity.google/docs/hooks/"),
           ("Subagents, and agents in a file", "https://antigravity.google/docs/subagents/"),
           ("Checks and guardrails together", "https://antigravity.google/docs/learn/verification-and-guardrails/"),
           ("SQL injection", "https://owasp.org/www-community/attacks/SQL_Injection")]
cheat = [("Hook", "A program that runs at a fixed moment. The agent cannot forget it."),
         ("Stop hook", "Runs when the agent wants to finish. It can send it back with a reason."),
         ("A hook can crash", "Then it is ignored. Let your script answer in every case."),
         ("Second agent", "Fresh start, read only, and no word about who wrote it."),
         ("Reading order", "Settings and changed checks, then code that touches data, then the rest."),
         ("After a review", "Turn the finding into a check, so nobody must find it twice.")]
DESC = "Session 5 of 6. A hook that will not let the agent finish while a check fails, a second agent that reviews, and you, who sign."

body = f'''  <section class="section" id="intro">
    {kicker("Part 0", "Where we start")}
    <p class="lede">The prices are safe, because you replayed them. But you had to remember it. Now two real jobs wait at Pellworth, and both can go wrong without any noise.</p>
    <p>The report about the best customers sends hundreds of questions to the database for one page. And the search box for parts has a hole: whoever types the right text gets the list of all customers with their credit limits. Wei asked an agent, the agent said &quot;done&quot;, all checks were green, and Wei signed at six in the evening. One week later, the report still showed the numbers of Monday. &quot;Done&quot; is a word. Who looks behind it?</p>
    <div class="legend">
      <span class="pill">🎫 Clear all three quiz questions to stamp your passport</span>
      <span class="pill">Live = presented in the 45 minutes</span>
      <span class="pill">Self-study = more depth, after class</span>
      <span class="pill">★ Build-along = do it yourself</span>
    </div>
    <div class="callout tip"><p><strong>Start the setup first.</strong> Do step 1 of the <a href="#demo-1">build-along</a> now. You need the folder from session 4, with the new price code saved in Git.</p></div>
    <div class="callout win"><p><strong>★ What you walk out with tonight.</strong> A hook that runs your checks every time, a second agent with a measured score, and a review note with your name on it.</p></div>
  </section>

  <section class="section" id="part-1">
    {kicker("Part 1 · covers the hook", "Who decides when it is finished?", '<span class="tag concept">5 min live</span>')}
    <p class="lede">An agent stops when it believes that the job is done. A hook takes this decision away from it. The hook is a small program that Antigravity runs at a fixed moment.</p>
    {fig_a}
    {card("live", "Rule, hook, fence", 3, "<p><strong>A rule</strong> asks. The agent reads it, and mostly keeps it.</p><p><strong>A hook</strong> runs. It can look at the work, send the agent back, or stop a tool before it starts.</p><p><strong>A fence</strong> limits. What is outside cannot be reached at all.</p><p>Write a rule for style, a hook for quality, and a fence for danger.</p>", True)}
    {card("live", "The trap: a guard that sleeps", 2, "<p>If your hook crashes or takes too long, Antigravity writes that down and goes on, as if there were no hook. So a broken guard looks like a happy one. The hook in this lab answers in every case, also when its own checks break. It also has a limit: after five refusals the agent may stop, and the log shows that the work is not finished.</p>", True)}
    {card("self", "Other moments for a hook", 2, "<p>A hook can run before a tool starts, after it ends, or when a conversation begins. Before a tool, it can say no: for example to every change of an old invoice. A plugin packs hooks, skills and agents together, so that a whole team gets the same ones with one installation. Install a plugin only from people whom you trust, because its hooks run with your rights.</p>")}
  </section>

  <section class="section" id="part-2">
    {kicker("Part 2 · covers the eyes", "Why a second agent?", '<span class="tag concept">4 min live</span>')}
    <p class="lede">The agent that wrote a change is a poor judge of it. It remembers what it wanted to do, and reads that instead of what is there. People do the same.</p>
    {fig_b}
    {card("live", "How to brief a reviewer", 2, "<p>Let it start fresh, without the talk that led to the change. Give it the change and the job, and nothing about who wrote it or how good it is. Let it only read. Ask for problems with a file and a line, so that you can look. And allow the answer &quot;nothing&quot;, or it will invent something.</p>", True)}
    {card("self", "Do not trust the reviewer either", 2, "<p>How good is your reviewer? You can measure it, as you measured your replay: plant a few problems in a change, and count how many it finds. In the lab there are three. One run is a small test, so repeat it when it matters. And a report with 20 points is not better than one with three, if nobody reads it.</p>")}
  </section>

  <section class="section" id="part-3">
    {kicker("Part 3 · covers your eyes", "What do you read first?", '<span class="tag concept">6 min live</span>')}
    <p class="lede">Agents write more code than people can read. So the order matters. Most people start at the top and stop when they are tired.</p>
    <div class="cost" id="tenmin"></div>
    <div class="callout tip"><p><strong>Try this.</strong> Sign once with the two longest files. Then find the ten minutes that catch all four problems.</p></div>
    {card("live", "A good order", 3, "<p><strong>1. Settings and permissions.</strong> One line can open a door or send real mail.</p><p><strong>2. The checks themselves.</strong> Did somebody change the expected answer until the check was green?</p><p><strong>3. Code that touches data or money.</strong></p><p><strong>4. The rest,</strong> and only if you still have time. Say in your note what you did not read.</p>", True)}
  </section>

  <section class="section" id="demo-1">
    {kicker("Build-along", "Two jobs, three pairs of eyes", '<span class="tag demo">★ 22 min · everyone builds</span>')}
    <p class="lede">The agent repairs the report and the search while a hook watches. Then you change sides and review a colleague's work, before a second agent does. Open <a href="https://shell.cloud.google.com">Cloud Shell</a>. Today costs nothing extra.</p>
    <div class="callout tip"><p><strong>The attack in step 2</strong> runs only against the invented system in your own closed box. Never try it on a system that is not yours, unless its owner has agreed in writing.</p></div>
    <div class="steps">{steps}</div>
    <div class="callout tip"><p><strong>If something fails.</strong> Every step is safe to run again. If the hook was never called, start <code>agy</code> once in the work folder, trust it, and look at <code>/hooks</code>. If the agent gives up after five refusals, run <code>python3 eyes.py fix</code> again, and it goes on from there. If the hook says that the checks are broken, open <code>eyes/gate-errors.txt</code>.</p></div>
  </section>

  <section class="section" id="exercise">
    {kicker("Homework", "Before session 6", '<span class="tag exercise">15 min</span>')}
    <ol>
      <li><strong>Write one hook on paper.</strong> Which mistake happened twice in a project of yours? What would a script look at, and what would it say to the agent?</li>
      <li><strong>Read your next real change in the new order.</strong> Settings, checks, data, rest. What did you see earlier than usual?</li>
      <li><strong>Leave the folder.</strong> In session 6 you also need your own Google Cloud project with billing for about an hour.</li>
    </ol>
  </section>

  <section class="section" id="quiz">
    {kicker("Check yourself", "Three questions")}
    <p>Clear all three and session 5 gets stamped in your passport.</p>
    {quiz(questions)}
    <p class="quiz-score"></p>
  </section>

  <section class="section" id="official">
    {kicker("Sources covered", "What this session teaches, and where it came from")}
    <div class="covered">{covered(sources, "Constructed example; the company, the people, the customers and Wei's change are invented")}</div>
    <p>Helps with the Professional Agentic Architect exam: section 2.1 on using coding agents effectively.</p>
  </section>

  <section class="cheat" id="cheatsheet">
    <h3>Session 5 cheat sheet <span>· pin this</span></h3>
    <div class="grid-2">{cheats(cheat)}</div>
  </section>

  <div class="callout next">
    <span class="nx-pill">Next session</span>
    <p>The coding agent now works in a fence, knows the house rules, keeps the prices and gets checked. In session 6 it builds something new: a small agent that tells customers where their order is. You approve the plan, and you decide when it is good enough for Google Cloud.</p>
  </div>

'''

write_page(5, "05-a-second-pair-of-eyes.html", "A second pair of eyes", DESC,
           'A second <span class="accent">pair of eyes</span>',
           "A hook that will not let the agent finish while a check fails. A second agent that reviews. And you, who sign.",
           """      <span class="chip level">🔴 Advanced</span>
      <span class="chip audience">Builders who can run commands</span>
      <span class="chip audience">Needs the folder from session 4</span>
      <span class="chip time">45 min</span>""",
           """      <span class="a1" style="flex:1">0-3 · Start</span>
      <span class="a2" style="flex:4">3-18 · The hook, the eyes, the order</span>
      <span class="a3" style="flex:5">18-40 · Build-along: two jobs</span>
      <span class="a4" style="flex:1">40-45 · Q&amp;A</span>""",
           "tenmin.js", body)
