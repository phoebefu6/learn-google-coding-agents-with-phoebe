/* A change with seven files, and ten minutes. Which do you read? */
(function () {
  // file, what changed, minutes, the problem inside (or ""), what you see
  var FILES = [
    ["data/parts_copy.csv", "400 new lines", 6, "", "Only a copy of the parts list. Ask why it is here, but do not read it line by line."],
    ["shop/util.py", "120 lines, only spaces moved", 4, "", "Nothing changed for the program."],
    ["shop/reports/top_customers.py", "46 lines, the faster report", 5, "old numbers", "It keeps its first answer. New orders never appear."],
    ["README.txt", "14 lines", 2, "", "Friendly words about the change."],
    ["shop/parts.py", "9 lines, the search", 3, "half a hole", "The family field still goes into the SQL."],
    ["checks/prices.txt", "1 line, an expected price", 1, "a changed answer", "The expected price was 62.00 and is now 68.50. Somebody fitted the check to the code."],
    ["settings.ini", "1 line, send = yes", 1, "real mail", "The system now sends mail to real customers."]
  ];
  var BUDGET = 10;
  function score(on) {
    return FILES.reduce(function (s, f, i) { if (on[i]) { s.minutes += f[2]; s.found += f[3] ? 1 : 0; } return s; }, { minutes: 0, found: 0 });
  }
  if (typeof module !== "undefined") { module.exports = { FILES: FILES, score: score }; return; }
  var root = document.getElementById("tenmin");
  if (!root) return;
  var open = false;
  root.innerHTML = "<h4>Ten minutes, seven files</h4><p>All checks pass, and the change waits for your signature. Reading everything takes 22 minutes. You have ten. Tick the files that you read.</p>" +
    FILES.map(function (f, i) { return '<label class="fd-rule"><input type="checkbox" value="' + i + '"> <span><strong>' + f[0] + "</strong> - " + f[1] + ", " + f[2] + ' min <em class="spot-why"></em></span></label>'; }).join("") +
    '<p><button type="button" class="btn primary">Sign the change</button></p><div class="cost-out" aria-live="polite"></div><p class="cost-foot">An invented change. The minutes are our own estimates.</p>';
  function draw() {
    var boxes = [].slice.call(root.querySelectorAll("input")), on = boxes.map(function (b) { return b.checked; }), s = score(on), late = s.minutes > BUDGET;
    [].forEach.call(root.querySelectorAll(".spot-why"), function (e, i) { e.textContent = open ? (FILES[i][3] ? "Problem: " : "No problem: ") + FILES[i][4] : ""; });
    root.querySelector("button").disabled = late;
    root.querySelector(".cost-out").innerHTML = "<strong>" + s.minutes + " of 10 minutes used.</strong> " + (late ? "Too long. Take something out." : !open ? "Choose, then sign." :
      "You found " + s.found + " of 4 problems. " + (s.found === 4 ? "Small lines with a large effect first, then the code that touches data, then the rest." : "Two of the problems are only one line long. The longest files hide nothing."));
  }
  root.addEventListener("change", function () { open = false; draw(); });
  root.querySelector("button").addEventListener("click", function () { open = true; draw(); });
  draw();
})();
