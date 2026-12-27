/* Eight things to tell an agent. Which place for each? The meter shows what the agent must read before every task. */
(function () {
  // text, best place, words in full, words that are always read in its best place, why
  var ITEMS = [
    ["Never change an old invoice. Write a new one.", "rules", 9, "Short, always true, and nobody could guess it."],
    ["How to write a new report, in 14 steps", "skill", 600, "Long, and needed only for reports."],
    ["How much of a part is in stock right now", "mcp", 60, "It changes every hour. A file would be old tomorrow."],
    ["Write clean and readable code.", "none", 5, "The agent tries this anyway, and no script can check it."],
    ["How to close the month, in 9 steps", "skill", 450, "Long, and needed once a month."],
    ["Every error text starts with PW-", "rules", 6, "Short, and true for every file."],
    ["Where a parcel is, from the carrier's system", "mcp", 70, "It lives in another system. The agent needs a tool to ask."],
    ["A list of all 49 files and what they do", "none", 700, "The agent can look. Your list is wrong after the next change."]
  ];
  var LABEL = 25; // words of a skill's name and description
  var NAMES = { rules: "Rules file", skill: "Skill", mcp: "MCP server", none: "Nowhere" };
  function always(place, words) { return place === "rules" ? words : place === "skill" ? LABEL : place === "mcp" ? 60 : 0; }
  function score(picks) {
    var s = { done: 0, ok: 0, words: 0 };
    ITEMS.forEach(function (t, i) { if (picks[i]) { s.done++; s.ok += picks[i] === t[1] ? 1 : 0; s.words += always(picks[i], t[2]); } });
    return s;
  }
  if (typeof module !== "undefined") { module.exports = { ITEMS: ITEMS, score: score }; return; }
  var root = document.getElementById("places");
  if (!root) return;
  var ALL = ITEMS.reduce(function (n, t) { return n + t[2]; }, 0), BEST = score(ITEMS.map(function (t) { return t[1]; })).words;
  root.innerHTML = "<h4>Where does it belong?</h4><p>Choose a place for each one. The bar shows how many words the agent must read before every task.</p>" +
    ITEMS.map(function (t, i) {
      return '<label class="house-row"><span>' + t[0] + '</span><select data-i="' + i + '"><option value="">Choose</option>' +
        Object.keys(NAMES).map(function (k) { return '<option value="' + k + '">' + NAMES[k] + "</option>"; }).join("") + '</select><em class="spot-why"></em></label>';
    }).join("") + '<div class="cost-out" aria-live="polite"><p class="place-say"></p><div class="cost-bar"><i></i></div></div>' +
    '<p class="cost-foot">The word counts are our own estimates for this exercise: a skill shows about ' + LABEL + " words until it is needed, and a tool about 60.</p>";
  function draw() {
    var picks = [].map.call(root.querySelectorAll("select"), function (s) { return s.value; }), s = score(picks);
    [].forEach.call(root.querySelectorAll(".spot-why"), function (e, i) {
      e.textContent = !picks[i] ? "" : (picks[i] === ITEMS[i][1] ? "Good place. " : "Better: " + NAMES[ITEMS[i][1]].toLowerCase() + ". ") + ITEMS[i][3];
    });
    var bar = root.querySelector(".cost-bar i");
    bar.style.width = Math.max(1, 100 * s.words / ALL) + "%";
    bar.style.background = "var(--indigo)";
    root.querySelector(".place-say").innerHTML = "<strong>" + s.words + " words before every task.</strong> " + (s.done < 8 ? s.done + " of 8 placed." :
      s.ok + " of 8 are in a good place. With all eight in the rules file, it would be " + ALL + " words. In the best places, it is " + BEST + ".");
  }
  root.addEventListener("change", draw);
  draw();
})();
