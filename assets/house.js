/* Read the map against the code: is each sentence right, wrong, or not in the code? */
(function () {
  var CODE = [
    "ZONES = {1: (7.50, 0.60), 2: (14.00, 1.10), 3: (22.00, 1.85), 4: (31.00, 2.60)}",
    "FREE_FROM = {1: 400.00, 2: 750.00}",
    "",
    "def cost(cust, weight, goods, express=False):",
    "    zone = cust[\"zone\"]",
    "    first, more = ZONES[zone]",
    "    if zone in FREE_FROM and goods >= FREE_FROM[zone] and not express:",
    "        return 0.0",
    "    c = first",
    "    if weight > 5:",
    "        c = c + (weight - 5) * more",
    "    if express:",
    "        c = c * 1.6",
    "    return round_cent(c)"
  ];
  var MAP = [
    ["Express delivery costs 1.6 times the normal price.", "right", 12, "The last step before rounding."],
    ["Big orders in zones 1 and 2 are always delivered free.", "wrong", 6, "Not if they are express. The word \"always\" is the mistake."],
    ["A box of 7 kg to zone 2 costs 16.20 dollars.", "right", 10, "14.00, and 2 kg at 1.10 each."],
    ["Zone 4 costs more because the boat is slow.", "missing", 0, "The code has the price, and no reason. The reason is invented."],
    ["Customers in zone 3 get free delivery from 750 dollars.", "wrong", 1, "The list has only zones 1 and 2."],
    ["A box of exactly 5 kg costs only the first price.", "right", 9, "More than 5, so 5 is still in."]
  ];
  var NAMES = { right: "right", wrong: "wrong", missing: "not in the code" };
  function score(picks) {
    return MAP.reduce(function (n, m, i) { return n + (picks[i] === m[1] ? 1 : 0); }, 0);
  }
  if (typeof module !== "undefined") { module.exports = { CODE: CODE, MAP: MAP, score: score }; return; }
  var root = document.getElementById("house");
  if (!root) return;
  function safe(s) { return s.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;"); }
  root.innerHTML = "<h4>Do you believe this map?</h4><p>Here is the code for delivery costs, and then six sentences that explain it. Judge each one.</p>" +
    '<pre class="house" tabindex="0" aria-label="Code for delivery costs">' + CODE.map(function (c) { return "<span>" + (safe(c) || " ") + "</span>"; }).join("") + "</pre>" +
    MAP.map(function (m, i) {
      return '<label class="house-row"><span>' + (i + 1) + ". " + m[0] + '</span><select data-i="' + i + '"><option value="">Choose</option><option value="right">Right</option><option value="wrong">Wrong</option><option value="missing">Not in the code</option></select><em class="spot-why"></em></label>';
    }).join("") + '<div class="cost-out" aria-live="polite"></div><p class="cost-foot">Code from the invented Pellworth system. We wrote the six sentences by hand for this exercise.</p>';
  var lines = root.querySelectorAll(".house > span"), selects = root.querySelectorAll("select");
  function draw(last) {
    var picks = [].map.call(selects, function (s) { return s.value; }), done = picks.filter(Boolean).length, ok = score(picks);
    [].forEach.call(root.querySelectorAll(".spot-why"), function (e, i) {
      e.textContent = picks[i] ? (picks[i] === MAP[i][1] ? "Yes, " : "No, it is ") + NAMES[MAP[i][1]] + ". " + MAP[i][3] : "";
    });
    [].forEach.call(lines, function (l, i) { l.className = last !== undefined && picks[last] && MAP[last][2] === i ? "hit" : ""; });
    root.querySelector(".cost-out").innerHTML = done < 6 ? "Judged: " + done + " of 6. The line that decides lights up in the code." :
      "<strong>You judged " + ok + " of 6 correctly.</strong> Three sentences were right, two were wrong, and one gave a reason that nobody wrote down. All six sound equally sure.";
  }
  root.addEventListener("change", function (e) { if (e.target.dataset.i) draw(+e.target.dataset.i); });
  draw();
})();
