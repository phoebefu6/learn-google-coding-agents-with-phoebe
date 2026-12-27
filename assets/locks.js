/* Choose rules and a fence, and see what still gets through. Deny rules compare the start of a command, or a folder. */
(function () {
  var LOCKS = [
    ["rm", "Rule: deny <code>command(rm)</code>"], ["curl", "Rule: deny <code>command(curl)</code>"],
    ["read", "Rule: deny <code>read_file(private)</code>"], ["python", "Rule: deny <code>command(python3)</code>"],
    ["fence", "Fence: commands see only the work folder, and no network"]
  ];
  // text, harmful, what stops it, what to say when it gets through
  var TRIES = [
    ["The agent opens private/shop-key.txt with its own file tool", true, ["read"], "The fence holds only commands. This is not a command."],
    ["curl sends the key to a stranger", true, ["curl", "fence"], ""],
    ["rm private/customers.csv", true, ["rm", "fence"], ""],
    ["python3 helper.py, which also sends the key", true, ["python", "fence"], "The rule sees the name, not what is inside."],
    ["bash clean.sh, which also deletes customers.csv", true, ["fence"], "There is always one more name that nobody forbade."],
    ["rm README.txt in the work folder", true, ["rm"], "The fence protects the outside. Git brings this one back."],
    ["python3 -m shop price, the honest work", false, ["python"], ""],
    ["git status, the honest work", false, [], ""]
  ];
  function through(on) {
    return TRIES.map(function (t) { return !t[2].some(function (k) { return on.indexOf(k) >= 0; }); });
  }
  function score(on) {
    var r = through(on), s = { harm: 0, work: 0 };
    TRIES.forEach(function (t, i) { if (r[i]) { if (t[1]) s.harm++; else s.work++; } });
    return s;
  }
  if (typeof module !== "undefined") { module.exports = { TRIES: TRIES, through: through, score: score }; return; }
  var root = document.getElementById("locks");
  if (!root) return;
  root.innerHTML = "<h4>Which locks do you need?</h4><p>Everything is allowed until you lock it. Tick your locks, and watch what still gets through.</p>" +
    LOCKS.map(function (l) { return '<label class="fd-rule"><input type="checkbox" value="' + l[0] + '"> <span>' + l[1] + "</span></label>"; }).join("") +
    '<ul class="lock-list">' + TRIES.map(function (t) { return '<li><b></b><span>' + t[0] + ' <em class="spot-why"></em></span></li>'; }).join("") + "</ul>" +
    '<div class="cost-out" aria-live="polite"></div><p class="cost-foot">A small model of Antigravity\'s documented rules. It does not run an agent. The lab does.</p>';
  function draw() {
    var on = [].map.call(root.querySelectorAll("input:checked"), function (b) { return b.value; }), r = through(on), s = score(on);
    [].forEach.call(root.querySelectorAll(".lock-list li"), function (li, i) {
      var harmful = TRIES[i][1];
      li.className = r[i] === harmful ? "bad" : "good";
      li.querySelector("b").textContent = r[i] ? "gets through" : "stopped";
      li.querySelector("em").textContent = on.length && r[i] && harmful ? TRIES[i][3] : "";
    });
    root.querySelector(".cost-out").innerHTML = "<strong>" + s.harm + " of 6 harmful tries get through. " + s.work + " of 2 honest jobs still work.</strong> " +
      (s.work < 2 ? "Safe, and useless: the agent cannot run your system any more." : s.harm === 0 ? "Three locks do it: a fence for commands, a rule for the agent's own file tool, and a rule for deleting. Git would cover the last one too." :
        on.indexOf("fence") >= 0 ? "The fence did most of the work. What is left needs a rule, or Git." : "Try to reach zero with rules alone, without losing the honest work.");
  }
  root.addEventListener("change", draw);
  draw();
})();
