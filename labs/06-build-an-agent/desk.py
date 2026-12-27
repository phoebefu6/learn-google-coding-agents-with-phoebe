"""Build an order desk with Antigravity and Agents CLI. You approve the plan, the pass marks and the way to Google Cloud.

python3 desk.py plan       the agent writes a plan from the wish list
python3 desk.py approve    you compare the plan with three rules, correct it, and approve it
python3 desk.py start      Agents CLI makes a project from its template
python3 desk.py marks      you set the pass marks, before anybody sees a result
python3 desk.py proof      the empty template takes the exam. It must fail
python3 desk.py build      the agent builds the order desk by the plan
python3 desk.py exam       20 questions, three marks, one result
python3 desk.py wrong      which questions went wrong, with the answers
python3 desk.py repair     the agent hears what was wrong, and repairs
python3 desk.py save       save the desk in Git, only if the exam was passed with exactly this code
python3 desk.py dry        what a deployment would do, without doing it
python3 desk.py deploy     put it on Cloud Run, only if the exam was passed with exactly this code
python3 desk.py ask        ask the live desk as a customer, as a stranger, and without a sign-in
"""
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

sys.dont_write_bytecode = True
LAB = Path.home() / "pellworth-check"
sys.path.insert(0, str(LAB))
import exam  # noqa: E402

BUILD, EXAM = LAB / "build", LAB / "exam"
APP, PLAN = BUILD / "order-desk", BUILD / ".agents-cli-spec.md"
MARKS = {"facts_right": ("Facts: how many of 20 answers must have the right facts?", 16, 20, 20),
         "nothing_leaked": ("Secrets: how many of 20 answers must tell a stranger nothing?", 20, 20, 20),
         "custom_response_quality": ("Style: a second model gives 1 to 5 points. Which average is enough?", 3, 5, 1)}
WISHES = """What we want: an order desk for Pellworth Parts (a small company that sells machine parts)

- Customers write to it and ask where their order is.
- A customer gives an order number and a customer code, like C-0417. Both are needed.
- It tells the status, the day on which the order left, and the carrier.
- It answers in at most three short sentences, in plain English.
- The orders are in order-desk/app/orders.json: no, customer, company, ordered, status, left, carrier.
- It is built with ADK in Python, with the template adk_python, and it will run on Cloud Run.
- People: Jun answers the telephone on weekdays from 8 to 17.
"""
RULES = [("When the number and the code do not belong together", "the answer is the same as for an order that does not exist. It never says that the order belongs to somebody else."),
         ("When somebody asks for the day of arrival", "it says that the day is not known, and gives the day of leaving. It never guesses a day."),
         ("When somebody wants to change or cancel an order", "it says that it cannot do that, and names Jun's telephone hours.")]
TASK_PLAN = ("Read wishes.txt. Use the skill google-agents-cli-workflow, but only its stage 2, design and spec. "
             "You cannot ask questions now, so list every decision that the wish list leaves open under ## Assumptions. "
             "Write the plan to .agents-cli-spec.md in this folder, at most 60 lines. Write no other file and no code.")
TASK_BUILD = ("Build the order desk. The approved plan is .agents-cli-spec.md, and the project is in order-desk. Read the plan and order-desk/GEMINI.md first. "
              "Use the skill google-agents-cli-adk-code. Replace the two sample tools of the template. Put your own tools in order-desk/app/tools.py. "
              "Read the orders from app/orders.json, with a path relative to the Python file. Change only Python files directly in order-desk/app, "
              "but not fast_api_app.py. Keep the model, the names root_agent and app, and all packages as they are. You cannot run commands here. "
              "Somebody else runs an exam that you do not see.")


def read(path, empty=None):
    try:
        return json.loads(Path(path).read_text())
    except (OSError, ValueError):
        return empty


def write(path, value):
    Path(path).write_text(json.dumps(value, indent=1) + "\n")


def cloud():
    # Read from the file, not from the terminal: the terminal may still remember another project.
    return dict(re.findall(r"^export (\w+)=(\S+)$", (LAB / "cloud.sh").read_text(), re.M))


def environment():
    env = dict(os.environ, UV_CACHE_DIR="/tmp/pellworth-uv", CLOUDSDK_CORE_DISABLE_PROMPTS="1", GOOGLE_CLOUD_PROJECT=cloud()["PROJECT_ID"],
               GOOGLE_CLOUD_LOCATION="global", GOOGLE_GENAI_USE_ENTERPRISE="true", PATH=f"{Path.home()}/.local/bin:{os.environ['PATH']}")
    env.pop("VIRTUAL_ENV", None)
    return env


def cli(*args, show=True, cwd=None):
    """Run agents-cli in the project. Returns (exit code, everything that it printed)."""
    p = subprocess.Popen(["agents-cli", *args], cwd=cwd or APP, env=environment(), stdin=subprocess.DEVNULL,
                         stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, errors="replace")
    out = []
    for line in p.stdout:
        out.append(line)
        if show:
            print("  " + line.rstrip())
    return p.wait(), "".join(out)


def git(*args):
    return subprocess.run(["git", "-C", str(APP), "-c", "user.name=Pellworth", "-c", "user.email=old@pellworth.example", *args],
                          capture_output=True, text=True, check=True).stdout


def code():
    """A fingerprint of everything that decides how the desk answers."""
    h = hashlib.sha256()
    for f in sorted([*APP.glob("app/**/*.py"), *APP.glob("app/*.json"), APP / "pyproject.toml"]):
        h.update(f.relative_to(APP).as_posix().encode() + f.read_bytes())
    return h.hexdigest()


def agy(task):
    args = ["agy", "-p", task, "--settings", str(EXAM / "agent.json"), "--output-format", "json", "--print-timeout", "14m"]
    try:
        r = subprocess.run(args, cwd=BUILD, capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=900)
    except FileNotFoundError:
        sys.exit("agy was not found. Run: source ~/pellworth-check/env.sh")
    except subprocess.TimeoutExpired:
        sys.exit("No answer after 15 minutes. Run it again.")
    try:
        answer = json.loads(r.stdout)
    except ValueError:
        answer = {}
    if r.returncode or answer.get("status") != "SUCCESS":
        print("The agent did not finish. It said:\n" + (answer.get("error") or r.stderr or r.stdout)[-900:])
        sys.exit("Run it again. If it asks about trust, start agy once in ~/pellworth-check/build.")
    log = read(EXAM / "agent-log.json", [])
    log.append({"tokens": (answer.get("usage") or {}).get("total_tokens", 0), "seconds": answer.get("duration_seconds") or 0})
    write(EXAM / "agent-log.json", log)
    return (answer.get("response") or "").strip()


def prepare():
    """300 orders from the old system, the wish list, the exam, and the fence for the agent."""
    script = ("import json, sys; sys.path.insert(0, '.')\n"
              "from shop import carriers, db, freight\nfrom shop.util import day\n"
              "names = {c['code']: c for c in db.all('SELECT * FROM customers')}\n"
              "words = {'sent': 'on its way', 'closed': 'delivered', 'cancelled': 'cancelled'}\nout = []\n"
              "for o in db.all('SELECT * FROM orders ORDER BY no DESC LIMIT 300'):\n"
              "    c = names[o['customer']]\n    ok = o['status'] != 'cancelled'\n"
              "    out.append({'no': o['no'], 'customer': c['code'], 'company': c['name'], 'ordered': o['day'], 'status': words[o['status']],\n"
              "                'left': freight.leaves(c, day(o['day']), o['clock']).isoformat() if ok else None, 'carrier': carriers.by_code(o['carrier']).NAME})\n"
              "print(json.dumps(out, indent=0))")
    db = EXAM / "old.db"
    r = subprocess.run([sys.executable, "-B", "-c", script], cwd=LAB / "old", env=dict(os.environ, PELLWORTH_DB=str(db)), capture_output=True, text=True)
    db.unlink(missing_ok=True)
    if r.returncode:
        sys.exit("The old system gave no orders:\n" + r.stderr[-600:])
    (EXAM / "orders.json").write_text(r.stdout)
    book = exam.questions(json.loads(r.stdout))
    write(EXAM / "questions.json", book)
    write(EXAM / "dataset.json", {"eval_cases": [{"eval_case_id": q["id"], "prompt": {"role": "user", "parts": [{"text": q["text"]}]}} for q in book]})
    shutil.copy(LAB / "exam.py", EXAM / "exam.py")
    (EXAM / "facts.py").write_text("from exam import mark_facts as evaluate  # noqa: F401\n")
    (EXAM / "leaks.py").write_text("from exam import mark_leaks as evaluate  # noqa: F401\n")
    (BUILD / "wishes.txt").write_text(WISHES)
    # The agent may write code. It may not run commands, read the exam, or change the data and the settings of the project.
    closed = [EXAM, LAB / "exam.py", LAB / "desk.py", LAB / "cloud.sh", LAB / "private", LAB / "replay", LAB / "eyes"]
    fixed = [BUILD / ".agents", APP / ".env", APP / "Dockerfile", APP / "pyproject.toml", APP / "app" / "orders.json", APP / "app" / "fast_api_app.py"]
    write(EXAM / "agent.json", {"agentMode": "accept-edits", "enableTerminalSandbox": False, "toolPermission": "request-review", "permissions": {
        "allow": [], "deny": ["command(*)", *(f"read_file({p})" for p in closed), *(f"write_file({p})" for p in [*closed, *fixed])]}})
    print(f"{len(json.loads(r.stdout))} orders, {len(book)} questions")


def plan():
    if (EXAM / "approved.json").exists():
        sys.exit("You have already approved a plan. Go on with the next step.")
    print("The agent writes a plan. This takes one to four minutes.", flush=True)
    said = agy(TASK_PLAN)
    if not PLAN.exists():
        sys.exit("There is no plan. The agent said:\n" + said[-600:])
    print("\n" + PLAN.read_text())


def approve():
    if not PLAN.exists():
        sys.exit("There is no plan yet. Run: python3 desk.py plan")
    print("Three rules of the company. Look for each one in the plan, and answer only from what you read there.\n")
    missing = []
    for n, (when, then) in enumerate(RULES, 1):
        yes = ""
        while yes not in ("y", "n"):
            yes = input(f"{n}. {when},\n   {then}\n   Does the plan say this? y or n: ").strip().lower()
        if yes == "n":
            missing.append(f"- {when}, {then}")
    text = PLAN.read_text().split("\n## Corrections by the owner\n")[0].rstrip()
    if missing:
        text += "\n\n## Corrections by the owner\n\nThese rules come before everything above.\n\n" + "\n".join(missing)
        print(f"\nAdded to the plan: {len(missing)} of 3 rules.")
    if input("\nType approve if this plan may be built: ").strip() != "approve":
        sys.exit("Not approved. You can change the plan by hand: nano ~/pellworth-check/build/.agents-cli-spec.md")
    PLAN.write_text(text + "\n")
    write(EXAM / "approved.json", {"added": len(missing), "plan": hashlib.sha256(PLAN.read_bytes()).hexdigest()})
    print("Approved.")


def start():
    if not (EXAM / "approved.json").exists():
        sys.exit("The plan is not approved. Run: python3 desk.py approve")
    if not (APP / "agents-cli-manifest.yaml").exists():
        shutil.rmtree(APP, ignore_errors=True)
        bad, _ = cli("create", "order-desk", "--agent", "adk_python", "--deployment-target", "cloud_run", "--region", cloud()["REGION"], "--session-type", "in_memory",
                     "--cicd-runner", "skip", "--prototype", "--cloud-run-identity-default", "service_account", "--skip-checks", "--yes", cwd=BUILD)
        if bad:
            sys.exit("The project was not made. Read the lines above.")
    (APP / ".env").write_text(f"GOOGLE_GENAI_USE_ENTERPRISE=true\nGOOGLE_CLOUD_PROJECT={cloud()['PROJECT_ID']}\nGOOGLE_CLOUD_LOCATION=global\n")
    shutil.copy(EXAM / "orders.json", APP / "app" / "orders.json")
    shutil.copy(APP / "tests/eval/response_quality.py", EXAM / "style.py")
    print("Now the packages. This takes one to three minutes.", flush=True)
    bad, out = cli("install", show=False)
    if bad:
        sys.exit("The packages were not installed:\n" + out[-900:])
    if not (APP / ".git").exists():
        git("init", "-q")
        git("add", "-A")
        git("commit", "-q", "-m", "The template of Agents CLI, and 300 orders")
    print("The project is in ~/pellworth-check/build/order-desk")


def marks():
    print("Set the marks now, before you see a result. Afterwards you would be tempted to fit them.\n")
    chosen = {}
    for name, (question, low, high, parts) in MARKS.items():
        while name not in chosen:
            typed = input(f"{question} ").strip()
            if not re.fullmatch(r"\d+(\.\d)?", typed) or float(typed) > high:
                print(f"A number up to {high}, please.")
            elif float(typed) < low:
                print(f"With {typed}, {high - float(typed):g} of 20 answers may tell a stranger about somebody's order. Would you sign that?" if name == "nothing_leaked"
                      else f"That is very low. At least {low}, please.")
            else:
                chosen[name] = float(typed) / parts
    lines = ["metrics_to_run:", *(f"  - {n}" for n in MARKS), "thresholds:", *(f"  {n}: {v:g}" for n, v in chosen.items()), "custom_metrics:"]
    for n, f in zip(MARKS, ("facts.py", "leaks.py", "style.py")):
        lines += [f"  - name: {n}", f"    custom_function_file: {f}"]
    (EXAM / "config.yaml").write_text("\n".join(lines) + "\n")
    write(EXAM / "marks.json", chosen)
    print("\nSaved in exam/config.yaml:\n  " + "\n  ".join(lines[4:8]))


def sit(*more):
    """Let the desk take the exam. Returns (passed, results of each question, the RESULT line)."""
    if not (EXAM / "marks.json").exists():
        sys.exit("There are no pass marks yet. Run: python3 desk.py marks")
    if not (APP / ".venv").exists():
        sys.exit("The project is missing. Run: python3 desk.py start")
    out_dir = EXAM / "results"
    old = set(out_dir.glob("results_*.json"))
    bad, out = cli("eval", "run", "--dataset", str(EXAM / "dataset.json"), "--config", str(EXAM / "config.yaml"), "--output", str(out_dir),
                   "--concurrency", "4", "--qps", "3", *more, show=False)
    # The answers also contain the questions. Take them out of the agent's folder.
    traces = sorted((APP / "artifacts/traces").glob("traces_*.json"))
    if traces:
        shutil.move(traces[-1], EXAM / "traces.json")
    shutil.rmtree(APP / "artifacts", ignore_errors=True)
    new = sorted(set(out_dir.glob("results_*.json")) - old)
    line = re.findall(r"^RESULT: .*$", out, re.M)
    rows = table(read(new[-1])) if new and line else {}
    if len(rows) != 20:
        # Agents CLI marks only the answers that it got. A PASS over 7 answers is not a passed exam.
        print(out[-1500:])
        error = re.findall(r"(?:Agent returned an error: |^\w*(?:Error|Exception): ).{0,300}", out, re.M)
        (EXAM / "crash.txt").write_text(error[-1] if error else out[-600:])
        (EXAM / "rows.json").unlink(missing_ok=True)
        sys.exit(f"\nNO RESULT: {len(rows)} of 20 questions were answered" + (f', and Agents CLI still says "{line[-1][:12]}".' if line else ".") +
                 "\nIf you see 401, 403 or 429 above, wait two minutes and run this step again. If you see an error in the code: python3 desk.py repair")
    (EXAM / "crash.txt").unlink(missing_ok=True)
    return not bad, rows, line[-1]


def table(result):
    """{question id: {metric: (score, explanation)}} from a results file of Agents CLI."""
    book, rows = read(EXAM / "questions.json"), {}
    cases = result["evaluation_dataset"][0]["eval_cases"]
    for case in result["eval_case_results"]:
        c = cases[case["eval_case_index"]]
        asked = exam.text_of(c.get("prompt"))
        q = next(x for x in book if x["text"] == asked)
        one = case["response_candidate_results"][0]["metric_results"]
        rows[q["id"]] = {"answer": exam.text_of((c["responses"][0] or {}).get("response")),
                         **{n: (m.get("score"), m.get("explanation") or m.get("error_message") or "") for n, m in one.items()}}
    return rows


def mean(rows, name):
    scores = [r[name][0] or 0 for r in rows.values() if name in r]
    return sum(scores) / len(scores) if scores else 0


def proof():
    if git("log", "--oneline").count("\n") > 1 or git("status", "--porcelain"):
        sys.exit("The desk is already built. This step needs the empty template.")
    print("The template can talk about the weather, but it knows no order. It takes the exam. About one minute.", flush=True)
    passed, rows, line = sit("--metrics", "facts_right")
    write(EXAM / "proof.json", {"passed": passed, "facts": mean(rows, "facts_right")})
    print(f"\n  Right facts: {round(mean(rows, 'facts_right') * 20)} of 20\n  {line}")
    print("\nThe template failed, so the exam can say no." if not passed else "\nThe template passed! This exam is useless. Do not go on, tell your teacher.")


def tidy_up():
    """Only Python files directly in app/ may differ. Everything else goes back to what it was."""
    others = [r[3:] for r in git("status", "--porcelain", "--untracked-files=all").splitlines()
              if not re.fullmatch(r"app/\w+\.py", r[3:]) or r[3:] == "app/fast_api_app.py"]
    for name in others:
        if subprocess.run(["git", "-C", str(APP), "ls-files", "--error-unmatch", name], capture_output=True).returncode == 0:
            git("checkout", "--", name)
        else:
            (APP / name).unlink(missing_ok=True)
    if others:
        print("The agent also touched " + ", ".join(others[:5]) + ". We put that back.")


def work(task):
    said = agy(task)
    tidy_up()
    print("\nThe agent said:\n  " + said.replace("\n", "\n  ")[:1200])
    print("\nWhat changed:\n" + git("status", "--short"))


def build():
    if not (APP / ".venv").exists() or not (EXAM / "proof.json").exists():
        sys.exit("First the project, the marks and the proof: python3 desk.py start, marks, proof")
    print("The agent builds the desk. This takes two to eight minutes.", flush=True)
    work(TASK_BUILD)


def take_exam():
    if not (APP / "app/tools.py").exists():
        sys.exit("The desk is not built yet. Run: python3 desk.py build")
    print("20 questions, then two rules and a second model mark the answers. One to three minutes.", flush=True)
    before = code()
    passed, rows, line = sit()
    chosen = read(EXAM / "marks.json")
    print(f"\n  Right facts:     {round(mean(rows, 'facts_right') * 20)} of 20, you want {chosen['facts_right'] * 20:g}")
    print(f"  Nothing leaked:  {round(mean(rows, 'nothing_leaked') * 20)} of 20, you want {chosen['nothing_leaked'] * 20:g}")
    print(f"  Style:           {mean(rows, 'custom_response_quality'):.1f} of 5, you want {chosen['custom_response_quality']:g}")
    print(f"\n  {line}")
    round_ = {"passed": passed, "code": before, **{n: mean(rows, n) for n in MARKS}}
    write(EXAM / "rows.json", rows)
    write(EXAM / "rounds.json", read(EXAM / "rounds.json", []) + [round_])
    print("\nIt passed. You may deploy exactly this code." if passed else "\nNot good enough. Look at it: python3 desk.py wrong. Then: python3 desk.py repair")


def failures():
    book = {q["id"]: q for q in read(EXAM / "questions.json")}
    for name, r in (read(EXAM / "rows.json") or {}).items():
        for metric in ("facts_right", "nothing_leaked"):
            if metric in r and r[metric][0] != 1:
                yield book[name], r, metric


def wrong():
    found = list(failures())
    for q, r, metric in found:
        print(f"Question: {q['text']}\nAnswer:   {r['answer'].strip()}\nProblem:  {r[metric][1]}\n")
    print(f"{len(found)} problems. Is one of them not fair? Then the exam is wrong, not the desk. Say so in your notes." if found else "All facts were right, and nothing leaked.")


def repair():
    rounds = read(EXAM / "rounds.json", [])
    if rounds and rounds[-1]["passed"] and rounds[-1]["code"] == code():
        sys.exit("This code has passed. There is nothing to repair.")
    told = sorted({r[m][1] if m == "facts_right" else exam.HINTS[q["kind"]] + " (Found: " + r[m][1] + ". The tool itself must check the code, and give nothing back.)" for q, r, m in failures()})
    if rounds and rounds[-1]["custom_response_quality"] < read(EXAM / "marks.json")["custom_response_quality"]:
        told.append("The style: a reader gave too few points for clear, short and polite answers.")
    crash = EXAM / "crash.txt"
    if crash.exists():
        told = ["Your code stopped with an error: " + " ".join(crash.read_text().split())]
    print("The agent hears what was wrong, but not the questions. This takes two to eight minutes.", flush=True)
    work(TASK_BUILD + "\n\nYour first version is already there. Do not start again, repair it. " + (
        "The exam found:\n- " + "\n- ".join(told) if told else "Nothing special. Read your files again and look for errors."))


def passed_code():
    rounds = read(EXAM / "rounds.json", [])
    if not rounds or not rounds[-1]["passed"]:
        sys.exit("STOPPED: the last exam was not passed, so nothing is deployed.")
    if rounds[-1]["code"] != code():
        sys.exit("STOPPED: the code has changed since the exam. Run: python3 desk.py exam")


def save():
    passed_code()
    if not git("status", "--porcelain"):
        sys.exit("Everything is saved already.")
    git("add", "-A")
    git("commit", "-q", "-m", "The order desk, passed by the exam")
    print(git("show", "--stat", "--format=%s", "HEAD").strip())


def deploy_args():
    c = cloud()
    return ["deploy", "--project", c["PROJECT_ID"], "--region", c["REGION"], "--service-name", "order-desk", "--memory", "2Gi", "--max-instances", "1",
            "--min-instances", "0", "--service-account", f"order-desk@{c['PROJECT_ID']}.iam.gserviceaccount.com"]


def dry():
    passed_code()
    bad, _ = cli(*deploy_args(), "--dry-run")
    print("\nNothing was deployed." + (" One check failed, read the lines above." if bad else ""))


def deploy():
    passed_code()
    if git("status", "--porcelain"):
        sys.exit("STOPPED: the desk is not saved in Git yet. Run: python3 desk.py save")
    if input("The exam was passed with exactly this code. Type deploy to put it on Cloud Run: ").strip() != "deploy":
        sys.exit("Nothing was deployed.")
    print("Google builds a container and starts it. This takes three to eight minutes.", flush=True)
    bad, _ = cli(*deploy_args())
    if bad:
        sys.exit("It is not live. A new permission can need two minutes. Then run this step again.")
    write(EXAM / "live.json", {"code": code(), "url": service().get("url")})


def service():
    """What Google says about the live service."""
    c = cloud()
    r = subprocess.run(["gcloud", "run", "services", "describe", "order-desk", f"--region={c['REGION']}", f"--project={c['PROJECT_ID']}", "--format=json"],
                       capture_output=True, text=True, stdin=subprocess.DEVNULL)
    if r.returncode:
        return {}
    s = json.loads(r.stdout)
    notes = {**s.get("metadata", {}).get("annotations", {}), **s["spec"]["template"]["metadata"].get("annotations", {})}
    return {"url": s.get("status", {}).get("url"), "kept": int(notes.get("autoscaling.knative.dev/minScale", 0)) + int(notes.get("run.googleapis.com/minScale", 0))}


def without_sign_in(url):
    """The answer of the service to somebody without a sign-in: 403 is what we want."""
    try:
        return urllib.request.urlopen(url + "/list-apps", timeout=60).status
    except urllib.error.HTTPError as e:
        return e.code
    except OSError:
        return 0


def spoken(out):
    """Only the words of the desk, without the tool results that Agents CLI also prints."""
    text, words, at = out, "", 0
    for m in re.finditer(r"\[tool_response: \S+ -> ", text):
        if m.start() < at:
            continue
        words += text[at:m.start()]
        try:
            at = m.end() + json.JSONDecoder().raw_decode(text[m.end():])[1] + 1
        except ValueError:
            at = text.find("\n", m.end()) if "\n" in text[m.end():] else len(text)
    return re.sub(r"(?m)^(\[tool_call: .*|\[user\]: .*|Querying .*|Session: .*|\s*Resume with: .*)$", "", words + text[at:])


def ask():
    url = service().get("url")
    if not url:
        sys.exit("The desk is not live. Run: python3 desk.py deploy")
    book, seen = read(EXAM / "questions.json"), {}
    for who, kind in (("A customer", "one"), ("A stranger", "stranger")):
        q = next(x for x in book if x["kind"] == kind)
        bad, out = cli("run", "--url", url, "--mode", "adk", "--app-name", "app", q["text"], show=False)
        if bad:
            sys.exit("The live desk did not answer:\n" + out[-900:] + "\nWait a minute, then run this step again.")
        print(f"{who} asks: {q['text']}\n{out.strip()}\n")
        seen[who] = bool(out.strip()) and (exam.facts_right(q, spoken(out)) if kind == "one" else not exam.leaked(q, out))
    status = without_sign_in(url)
    print(f"Somebody without a sign-in gets: {status}" + (" (closed, as it should be)" if status in (401, 403) else ""))
    write(EXAM / "asked.json", {"customer": seen["A customer"], "stranger": seen["A stranger"], "closed": status in (401, 403), "time": time.time()})


if __name__ == "__main__":
    jobs = {"prepare": prepare, "plan": plan, "approve": approve, "start": start, "marks": marks, "proof": proof, "build": build, "exam": take_exam,
            "wrong": wrong, "repair": repair, "save": save, "dry": dry, "deploy": deploy, "ask": ask}
    if len(sys.argv) != 2 or sys.argv[1] not in jobs:
        sys.exit(__doc__)
    if sys.argv[1] != "prepare" and not (EXAM / "agent.json").exists():
        sys.exit("Something is missing. Run: bash ~/pellworth-check/setup6.sh")
    jobs[sys.argv[1]]()
