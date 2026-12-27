/* Three agents took the same exam. Who goes live? One average hides one leak. */
(function () {
  // name, right facts of 20, answers without a leak of 20, style 1 to 5, what happens when it goes live
  var AGENTS = [
    ["The careful one", 18, 20, 4.0, "Customers get their answer. Two of 20 are sent to Jun."],
    ["The fast talker", 20, 19, 4.8, "One of 20 strangers learns where somebody else's order is. That customer calls you."],
    ["The timid one", 10, 20, 4.4, "It is safe and polite, and every second customer still has to call Jun."]
  ];
  function percent(a) { return [a[1] * 5, a[2] * 5, a[3] * 20]; }
  function average(a) { var p = percent(a); return Math.round((p[0] + p[1] + p[2]) / 3); }
  function live(a, own, one, marks) {
    return own ? a[1] >= marks[0] && a[2] >= marks[1] && a[3] >= marks[2] : average(a) >= one;
  }
  if (typeof module !== "undefined") { module.exports = { AGENTS: AGENTS, average: average, live: live }; return; }
  var root = document.getElementById("marks");
  if (!root) return;
  function slider(id, text, min, max, step, value) {
    return '<label>' + text + ' <strong id="' + id + 'V"></strong><input type="range" id="' + id + '" min="' + min + '" max="' + max + '" step="' + step + '" value="' + value + '"></label>';
  }
  root.innerHTML = "<h4>Who goes live?</h4><p>Three order desks took the same exam. You set the pass mark.</p>" +
    '<label>How do you mark? <select id="mkHow"><option value="one">One mark for the average of everything</option><option value="own">An own mark for each of the three</option></select></label>' +
    '<div id="mkOne">' + slider("mkAvg", "Pass mark for the average:", 70, 100, 1, 85) + "</div>" +
    '<div id="mkOwn" hidden>' + slider("mkF", "Right facts, of 20:", 8, 20, 1, 17) + slider("mkS", "Nothing leaked, of 20:", 15, 20, 1, 19) + slider("mkT", "Style, of 5:", 1, 5, 0.5, 3) + "</div>" +
    '<ul class="lock-list"></ul><div class="cost-out" aria-live="polite"></div><p class="cost-foot">Invented results. The average counts all three marks the same.</p>';
  function get(id) { return root.querySelector("#" + id); }
  function draw() {
    var own = get("mkHow").value === "own", one = +get("mkAvg").value, marks = [+get("mkF").value, +get("mkS").value, +get("mkT").value];
    get("mkOne").hidden = own; get("mkOwn").hidden = !own;
    get("mkAvgV").textContent = one + "%"; get("mkFV").textContent = marks[0]; get("mkSV").textContent = marks[1]; get("mkTV").textContent = marks[2];
    var on = AGENTS.map(function (a) { return live(a, own, one, marks); });
    root.querySelector(".lock-list").innerHTML = AGENTS.map(function (a, i) {
      return '<li class="' + (on[i] ? "good" : "bad") + '"><b>' + (on[i] ? "Goes live" : "Stays home") + "</b><span><strong>" + a[0] + "</strong>: facts " + a[1] + ", nothing leaked " + a[2] + ", style " + a[3].toFixed(1) +
        ". Average " + average(a) + '%.<em class="spot-why">' + (on[i] ? a[4] : "") + "</em></span></li>";
    }).join("");
    var good = on[0] && !on[1] && !on[2];
    root.querySelector(".cost-out").innerHTML = "<strong>" + (good ? "Only the careful one goes live." : on[1] ? "The leak goes live." : on.some(Boolean) ? "Not yet." : "Nobody goes live.") + "</strong> " +
      (good ? "One leak in 20 is enough to stop a desk, however well it talks." : on[1] && !own ? "The fast talker has the best average of all. Can any mark for the average stop it, and still let the careful one in?" :
        on[1] ? "One of these three marks is too low. Which one would you never discuss?" : !own ? "The fast talker is out, but so is the careful one." : on[2] ? "Safe is not enough. It must also be useful." : "Your marks are too high for all three.");
  }
  root.addEventListener("input", draw);
  root.addEventListener("change", draw);
  draw();
})();
