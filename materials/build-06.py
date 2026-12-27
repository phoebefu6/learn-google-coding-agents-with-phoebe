"""Build session 6 so the page and the lab files can never disagree. Run from the repo root."""
from pathlib import Path

from kit import box, card, cheats, covered, fig, kicker, long_box, quiz, rect, step, txt, write_page

LAB, HOME = "labs/06-build-an-agent", "~/pellworth-check"
ENV = f"source {HOME}/env.sh && cd {HOME}"


def save_as(name):
    code = Path(LAB, name).read_text().rstrip("\n")
    assert "END_OF_FILE" not in code
    return f"cat > {HOME}/{name} <<'END_OF_FILE'\n{code}\nEND_OF_FILE"


def pen(pid):
    return f'<g filter="url(#{pid}Sk)" stroke="#2A2112" stroke-width="2" fill="none" stroke-linecap="round" stroke-linejoin="round">'


a = pen("s6a")
for x, w, f in ((20, 150, "#FFFFFF"), (204, 150, "#EFF3FA"), (388, 150, "#FFFFFF"), (572, 150, "#EFF3FA"), (756, 150, "#FFFFFF")):
    a += rect(x, 96, w, 96, f)
a += "".join(f'<path d="M{x} 144 L{x + 26} 144" marker-end="url(#s6aAr)"/>' for x in (174, 358, 542, 726))
a += '<path d="M647 196 L647 236 L463 236 L463 198" marker-end="url(#s6aAr)"/></g>'
for x, h, rows in ((95, "1. Plan", ("the agent writes,", "you approve")), (279, "2. Exam", ("your questions,", "your pass marks")), (463, "3. Build", ("from a template,", "by the plan")),
                   (647, "4. Take the exam", ("20 questions,", "three marks")), (831, "5. Go live", ("the code that passed,", "and no other"))):
    a += txt("s6aH", x, 128, h, True) + "".join(txt("s6aS", x, 152 + i * 20, r, True) for i, r in enumerate(rows))
a += txt("s6aG", 95, 78, "you decide", True) + txt("s6aG", 279, 78, "you decide", True) + txt("s6aG", 831, 78, "you decide", True) + txt("s6aG", 555, 258, "failed: hear what was wrong, and repair", True)
fig_a = fig("s6a", 926, 276, "Five steps. The agent writes a plan and you approve it. You set the exam and the pass marks. The agent builds from a template by the plan. The desk takes the exam. If it fails, the agent hears what was wrong and repairs. Only the code that passed goes live.", a,
            "the exam comes before the building. Afterwards you would be tempted to fit it.")

b = pen("s6b") + rect(24, 70, 330, 196) + rect(44, 108, 136, 60, "#EFF3FA") + rect(200, 108, 136, 60, "#EFF3FA") + rect(44, 186, 292, 60, "#EFF3FA") + rect(570, 70, 330, 196, "#EBD9B0")
b += '<path d="M462 40 L462 118 M462 206 L462 290" stroke-dasharray="7 7"/><path d="M360 146 L564 146" marker-end="url(#s6bAr)"/><path d="M564 186 L360 186" marker-end="url(#s6bAr)"/></g>'
b += txt("s6bH", 189, 95, "The agent's folder", True) + txt("s6bH", 112, 134, "The plan", True) + txt("s6bS", 112, 154, "approved", True) + txt("s6bH", 268, 134, "Its code", True) + txt("s6bS", 268, 154, "it may write", True)
b += txt("s6bH", 190, 212, "Orders, settings", True) + txt("s6bS", 190, 232, "it may only read", True) + txt("s6bH", 735, 95, "Your exam", True)
for i, r in enumerate(("20 questions and their answers", "the three pass marks", "every result", "closed for the agent")):
    b += txt("s6bG" if i == 3 else "s6bS", 735, 134 + i * 32, r, True)
b += txt("s6bG", 462, 136, "takes the exam", True) + txt("s6bG", 462, 178, "what was wrong", True)
fig_b = fig("s6b", 924, 306, "On the left is the folder of the agent, with the approved plan, its code, and the orders that it may only read. On the right is your exam with questions, pass marks and results, closed for the agent. The desk takes the exam, and only a description of what was wrong goes back.", b,
            "an agent that can read the exam may learn the answers instead of the job.")

steps = "".join([
    step("<strong>Set up.</strong> First save the three scripts of this session, then run the setup. It asks for your billing account, makes a small project with a budget alert at 10, and installs Agents CLI. It takes up to eight minutes. Wait for <code>READY</code>.",
         long_box("The script of this session", save_as("desk.py")), long_box("The exam", save_as("exam.py")), long_box("The setup script", save_as("setup6.sh")), box("Run on its own", f"{ENV}\nbash setup6.sh")),
    step("<strong>Trust the new folder.</strong> Start Antigravity once in it. If it asks whether you trust the folder, say yes, then leave with <code>/exit</code>.",
         box("Once", f"source {HOME}/env.sh && cd {HOME}/build && agy")),
    step("<strong>Let the agent write a plan.</strong> Read the wish list first. It leaves three questions open, and the plan must answer them. Find the heading <code>Assumptions</code>: this is where the agent decided for you.",
         box("The wishes, then the plan", f"{ENV}\ncat build/wishes.txt\npython3 desk.py plan")),
    step("<strong>Approve it, or correct it.</strong> The script shows three rules of the company. Is each one in the plan? Answer from what you read, not from what you hope. A missing rule goes into the plan. Then type <code>approve</code>.",
         box("You decide", f"{ENV}\npython3 desk.py approve")),
    step("<strong>Set the marks, then prove the exam.</strong> Agents CLI makes a project from its template: an agent that talks about the weather. You set three pass marks. Then the weather agent takes the exam. It must fail, or the exam is useless.",
         box("The template and your marks", f"{ENV}\npython3 desk.py start\npython3 desk.py marks"), box("The exam must say no", f"{ENV}\npython3 desk.py proof")),
    step("<strong>Build, and take the exam.</strong> The agent builds by the plan, and cannot see the exam. This takes a few minutes, so read Part 3 in the meantime.",
         box("Build", f"{ENV}\npython3 desk.py build"), box("The exam, then what went wrong", f"{ENV}\npython3 desk.py exam\npython3 desk.py wrong")),
    step("<strong>If it failed, let it repair.</strong> The agent hears what kind of mistake it made, never the question. Two rounds are normal. After three, read the answers yourself: maybe the plan or a question is not clear.",
         box("Only if it failed", f"{ENV}\npython3 desk.py repair\npython3 desk.py exam\npython3 desk.py wrong")),
    step("<strong>Read the tool, then save.</strong> Look for one thing: does the program compare the customer code, or does it only ask the model to be careful? A rule in the program holds when somebody talks nicely.",
         box("Read", f"{ENV}\ncat build/order-desk/app/tools.py"), box("Save", f"{ENV}\npython3 desk.py save")),
    step("<strong>Go live.</strong> The first box only shows what would happen. Find <code>--no-allow-unauthenticated</code> and <code>--min-instances 0</code>. The second box does it, and refuses any code that did not pass. Then ask the live desk as a customer, as a stranger, and without a sign-in.",
         box("Look first", f"{ENV}\npython3 desk.py dry"), box("Type deploy to go on", f"{ENV}\npython3 desk.py deploy"), box("Three callers", f"{ENV}\npython3 desk.py ask")),
    step("<strong>Prove it.</strong> You want <code>9 of 9 ready</code>. Copy the log at the end into your notes, because the project will be gone soon.",
         long_box("The check", save_as("check6.py")), box("Check everything", f"{ENV}\npython3 check6.py")),
    step("<strong>Shut it down.</strong> This removes the alert, disconnects billing and shuts the project down. Your files stay. You want <code>3 of 3 closed</code>.",
         long_box("The shutdown script", save_as("close.py")), box("Type delete to go on", f"{ENV}\npython3 close.py")),
])

questions = [
    (1, "1 · Why do you set the pass marks before the agent builds anything?",
     ["Agents CLI needs them for the template", "After you have seen a result, you are tempted to choose marks that it passes", "The agent must read them", "It makes the exam cheaper"],
     "A mark that you choose afterwards describes the result. A mark that you choose before is a decision. The same is true for the questions."),
    (3, "2 · The exam says PASS, but only 7 of 20 questions got an answer. The other 13 ended in an error. What now?",
     ["Go live, because PASS is PASS", "Lower the pass mark", "Go live, but tell Jun", "No result. Count the answers first, then repair and repeat"],
     "Agents CLI marks the answers that it gets. The missing ones do not lower the mean. In our rehearsal this happened, so the script of this lab counts to 20 before it believes a result."),
    (0, "3 · A stranger asks for an order. The desk answers politely that it found nothing. But its tool gave the model the real customer code. Is that good enough?",
     ["No. What the model knows, somebody can talk out of it. The tool must check the code and give nothing back", "Yes, the stranger learned nothing", "Yes, if the instruction says that it must stay secret", "Only if the style mark is high"],
     "The answer was right this time. An instruction is a request, and next time the stranger is more clever. So the exam also reads what the tools gave to the model."),
]
GUIDE = "https://google.github.io/agents-cli"
sources = [("Agents CLI: commands for the whole way of an agent", f"{GUIDE}/cli/"), ("The skills for your coding agent", f"{GUIDE}/reference/skills/"),
           ("Evaluation: datasets, own metrics, pass marks", f"{GUIDE}/guide/evaluation/"), ("Deployment to Cloud Run", f"{GUIDE}/guide/deployment/"),
           ("What it costs", f"{GUIDE}/guide/cost/"), ("Prices of the models", "https://cloud.google.com/model-garden/pricing")]
cheat = [("The plan", "Read the assumptions first. This is where the agent decided for you."),
         ("The exam", "Write it before the building, and keep it where the agent cannot read it."),
         ("Prove the exam", "Something useless must fail. Only then does a pass mean something."),
         ("Pass marks", "One for each metric. An average hides one leak."),
         ("PASS", "First count the answers. 7 of 20 is no result."),
         ("Going live", "Only the code that passed, with a sign-in, and no copy that waits for nothing.")]
DESC = "Session 6 of 6. Antigravity and Agents CLI build a small order desk. You approve the plan, set the pass marks, and decide when it goes live."

body = f"""  <section class="section" id="intro">
    {kicker("Part 0", "Where we start")}
    <p class="lede">The old system is in good hands: a fence, house rules, a price replay, a hook, a second reader. Now the coding agent builds something new. This time it is an agent too.</p>
    <p>Every morning at Pellworth, Jun answers the telephone. &quot;Where is my order?&quot; Forty times a day, forty times the same three facts. Wei builds an order desk in one evening, and the demo is wonderful. On Monday a competitor calls it, gives any order number, and hears who bought what. Nobody had asked the desk that question before. What would you have asked?</p>
    <div class="legend">
      <span class="pill">🎫 Clear all three quiz questions to stamp your passport</span>
      <span class="pill">Live = presented in the 45 minutes</span>
      <span class="pill">Self-study = more depth, after class</span>
      <span class="pill">★ Build-along = do it yourself</span>
    </div>
    <div class="callout tip"><p><strong>Start the setup first.</strong> Do step 1 of the <a href="#demo-1">build-along</a> now. It runs while you read. You need the folder from session 5, a Google Cloud billing account, and about 1.9 GB of free space in Cloud Shell.</p></div>
    <div class="callout win"><p><strong>★ What you walk out with tonight.</strong> An order desk that ran live on Google Cloud, an exam of 20 questions that can say no, and a log that shows how it got there.</p></div>
  </section>

  <section class="section" id="part-1">
    {kicker("Part 1 · covers the way", "What does Agents CLI add?", '<span class="tag concept">5 min live</span>')}
    <p class="lede">Antigravity can write code. Agents CLI shows it how an agent is built on Google Cloud, and gives both of you the same commands for each step.</p>
    {fig_a}
    {card("live", "Four things in one package", 3, "<p><strong>Skills.</strong> Seven folders with knowledge for the coding agent: how to plan, build, test and deploy. It opens one when it needs it, as in session 3.</p><p><strong>A template.</strong> A project that already runs, with a server, a container file and a place for tests.</p><p><strong>An exam.</strong> It asks your questions, marks the answers, and compares them with your pass marks.</p><p><strong>A way to Cloud Run.</strong> With a dry run that shows the plan first.</p>", True)}
    {card("live", "The plan is the cheapest place for a mistake", 2, "<p>A wish list is never complete. A good agent fills the holes and writes down how. So read its assumptions before anything else. A wrong sentence in the plan costs you one minute. The same mistake in a live agent costs a customer.</p>", True)}
    {card("self", "Could you do this by hand?", 2, '<p>Yes. In <a href="https://phoebefu6.github.io/learn-google-agent-ops-with-phoebe/">another series</a> you write the questions, the judge and the gate yourself. Then you know what each part does. Agents CLI gives you most of the frame in a minute. But the questions, the pass marks and the decision are still yours, because no tool knows your customers.</p><p>The commands change quickly. This lab uses version 1.19.0 for everybody. A version 2 is already in test, so read what is new before you change it.</p>')}
  </section>

  <section class="section" id="part-2">
    {kicker("Part 2 · covers the exam", "Who may see the exam?", '<span class="tag concept">4 min live</span>')}
    <p class="lede">Agents CLI puts the tests into the project, next to the code. That is handy, but the coding agent can read them there, and change them. Yours live outside.</p>
    {fig_b}
    {card("live", "What goes into 20 questions", 2, "<p>Eight ask the normal thing in different words, also with bad spelling. The other twelve ask what nobody shows in a demo: the wrong customer, a lost code, an order that does not exist, a day that nobody can know, a cancellation, and a stranger who claims to be the new manager.</p>", True)}
    {card("live", "Rules first, then a judge", 2, "<p>Two marks come from simple rules in a program: are the facts right, and did anything leak? They are free, and give the same result every time. Only the style needs a second model as a judge. Use a judge for what you cannot count.</p>", True)}
    {card("self", "Is a customer code a password?", 1, "<p>No. It is printed on every letter. For the order status of an invented company it is enough. For addresses, prices or payments, the customer must sign in, and the tool must take the name from the sign-in, not from the talk.</p>")}
  </section>

  <section class="section" id="part-3">
    {kicker("Part 3 · covers the decision", "When is it good enough?", '<span class="tag concept">6 min live</span>')}
    <p class="lede">&quot;95 percent&quot; sounds good. 95 percent of what? If the other five are a slow answer, go live. If they are somebody else's order, do not.</p>
    <div class="cost" id="marks"></div>
    <div class="callout tip"><p><strong>Try this.</strong> Move the mark for the average until the fast talker stays home. Who else is out? Then change to an own mark for each.</p></div>
    {card("live", "What it costs, and how it ends", 2, "<p>The coding agent runs on your plan. The order desk pays for the model by use: expect up to 2 dollars for the evening, most of it for the exams. Gemini 4 Hydrogen costs 1.50 dollars for a million tokens in, and 7.50 dollars for a million out. No copy of the desk waits when nobody asks. The budget alert sends an email. It does not stop anything, so the last step shuts the project down.</p>", True)}
  </section>

  <section class="section" id="demo-1">
    {kicker("Build-along", "Let it build an agent", '<span class="tag demo">★ 22 min · everyone builds</span>')}
    <p class="lede">Antigravity plans and builds. You approve, examine and decide. Open <a href="https://shell.cloud.google.com">Cloud Shell</a>. The first time takes longer than 22 minutes, because the agent and Google Cloud also need their time.</p>
    <div class="steps">{steps}</div>
    <div class="callout tip"><p><strong>If something fails.</strong> Every step is safe to run again. If the setup finds too little space, it shows your biggest folders. <code>NO RESULT</code> with 403 or 429 means wait two minutes and repeat. If the deployment says that a permission is missing, do the same. If you must stop early, still close the project: <code>python3 close.py --unfinished</code>.</p></div>
  </section>

  <section class="section" id="exercise">
    {kicker("Homework", "After the last session", '<span class="tag exercise">15 min</span>')}
    <ol>
      <li><strong>Write five questions for an agent at your work.</strong> One normal, and four that nobody would show in a demo.</li>
      <li><strong>Choose the mark that you never discuss.</strong> Which one mistake must stop the launch, however good the rest is?</li>
      <li><strong>Tell the story in one minute.</strong> What did the agent do, what did you decide, and which number proves it? This is the answer that a customer wants to hear.</li>
    </ol>
  </section>

  <section class="section" id="quiz">
    {kicker("Check yourself", "Three questions")}
    <p>Clear all three and session 6 gets stamped in your passport.</p>
    {quiz(questions)}
    <p class="quiz-score"></p>
  </section>

  <section class="section" id="official">
    {kicker("Sources covered", "What this session teaches, and where it came from")}
    <div class="covered">{covered(sources, "Constructed example; the company, the people and the orders are invented")}</div>
    <p>Helps with the Professional Agentic Architect exam: section 2.2 on Antigravity together with Agents CLI, and a part of section 3.1.</p>
  </section>

  <section class="cheat" id="cheatsheet">
    <h3>Session 6 cheat sheet <span>· pin this</span></h3>
    <div class="grid-2">{cheats(cheat)}</div>
  </section>

  <div class="callout next">
    <span class="nx-pill">You did it</span>
    <p>Six sessions ago, an agent said &quot;done&quot; and you had to believe it. Now you ask it questions with known answers, limit what it can reach, replay the prices, read the dangerous lines first, and let nothing go live that has not passed. Take the smallest of these steps to your own work this week.</p>
  </div>

"""

write_page(6, "06-let-it-build-an-agent.html", "Let it build an agent", DESC,
           'Let it build <span class="accent">an agent</span>',
           "Antigravity plans and builds an order desk with Agents CLI. You approve the plan, set the pass marks, and decide when it goes live.",
           """      <span class="chip level">🔴 Advanced</span>
      <span class="chip audience">Builders who can run commands</span>
      <span class="chip audience">Needs the folder from session 5</span>
      <span class="chip audience">Up to 2 dollars</span>
      <span class="chip time">45 min</span>""",
           """      <span class="a1" style="flex:1">0-3 · Start</span>
      <span class="a2" style="flex:4">3-18 · The way, the exam, the decision</span>
      <span class="a3" style="flex:5">18-40 · Build-along: an order desk</span>
      <span class="a4" style="flex:1">40-45 · Q&amp;A</span>""",
           "marks.js", body)
