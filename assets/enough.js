/* How many old orders are enough? Real result: which of Pellworth's 1,000 orders notice which break. materials/make-enough.py fills HITS. */
(function () {
  var HITS = [["The special line for C-0417 is gone",[39,44,46,182,378,447,454,525,543,702,861,870,872,913]],["The fee also at exactly 40.00",[]],["The highest discount is 15, not 12",[5,14,30,37,45,52,60,74,79,85,86,87,88,89,96,100,101,112,114,116,120,127,135,146,148,158,175,181,182,198,211,219,229,230,232,238,243,246,249,250,252,254,266,272,273,278,281,282,284,290,293,294,296,299,304,306,312,319,343,347,351,375,385,387,393,396,398,402,414,421,425,432,436,445,447,453,456,457,462,463,465,476,478,480,481,484,487,494,496,510,517,526,530,531,546,547,555,556,562,567,576,581,583,588,592,601,607,613,623,648,670,680,685,687,702,703,707,714,720,724,730,731,736,744,754,768,770,771,784,793,796,801,805,830,835,840,848,855,859,866,867,870,871,872,880,888,889,900,906,909,914,922,935,943,955,958,963,967,969,975,983,988,992,993]],["No extra percent for belts in Malaysia",[93,98,115,116,118,129,144,153,200,216,223,226,227,231,235,271,283,298,299,318,335,342,375,376,441,452,455,486,499,543,551,554,561,579,638,641,644,646,650,670,690,702,733,761,767,796,823,837,861,878,951,958,964,976,986,989,991]],["Cheaper motors from 6 pieces, not 5",[11,18,41,61,571,921,988,992]],["Big discount from 101 pieces, not 100",[0,2,18,42,64,66,68,73,85,89,98,116,118,148,149,153,156,179,186,205,226,229,231,261,280,286,287,299,301,307,327,337,341,351,352,377,381,384,393,400,409,427,438,441,466,483,485,497,502,522,526,546,548,553,561,562,566,571,573,574,578,598,600,613,615,624,645,659,681,691,698,699,705,708,718,744,748,749,758,765,766,767,796,802,803,808,812,814,824,826,831,833,857,876,920,934,958,966,971,992,999]],["Discount on service hours too",[27,43,67,168,195,204,208,209,260,276,284,347,402,445,472,481,586,606,624,629,645,679,708,745,763,783,803,819,836,840,857,899,906,942,949,950,958,961,969,994]],["Express costs the same as normal",[11,21,52,60,63,79,105,106,129,134,146,157,161,165,167,168,170,186,187,189,202,208,213,224,230,266,267,272,280,301,303,313,320,336,339,341,355,394,410,416,420,426,443,453,456,466,473,479,481,509,521,537,546,551,561,567,576,582,585,590,596,606,627,637,640,642,646,654,667,679,684,694,707,720,721,724,727,737,748,752,754,757,766,783,789,835,850,854,861,874,881,885,890,891,895,905,912,913,916,933,940,941,943,950,954,966,969,971,991,996,997]]];
  var EDGE = 1; // the break that only the order of your own can notice
  var SIZES = [10, 25, 50, 100, 200, 500, 1000];
  // size orders from the list, evenly mixed and always the same for the same draw
  function pick(size, draw) {
    var chosen = {}, x = 17 + draw * 389, n = 0;
    while (n < size) { x = (x * 421 + 1663) % 7875; if (x < 1000 && !chosen[x]) { chosen[x] = true; n++; } }
    return chosen;
  }
  function noticed(size, draw, own) {
    var chosen = pick(size, draw);
    return HITS.map(function (h, i) { return h[1].filter(function (o) { return chosen[o]; }).length + (own && i === EDGE ? 1 : 0); });
  }
  if (typeof module !== "undefined") { module.exports = { HITS: HITS, SIZES: SIZES, noticed: noticed }; return; }
  var root = document.getElementById("enough");
  if (!root) return;
  var draws = 0;
  root.innerHTML = "<h4>How many old orders are enough?</h4><p>We broke Pellworth's price code in eight small ways. Choose how many old orders you replay, and see which breaks they notice.</p>" +
    '<label>Old orders: <span class="enough-n"></span><input type="range" min="0" max="6" value="1" step="1" aria-label="Number of old orders"></label>' +
    '<label class="fd-rule"><input type="checkbox"> <span>Add one order of my own, with goods of exactly 40.00</span></label>' +
    '<p><button type="button" class="btn">Take other orders</button></p>' +
    '<ul class="lock-list">' + HITS.map(function (h) { return "<li><b></b><span>" + h[0] + ' <em class="spot-why"></em></span></li>'; }).join("") + "</ul>" +
    '<div class="cost-out" aria-live="polite"></div><p class="cost-foot">Calculated with the real code of the lab. The orders and the company are invented.</p>';
  function draw() {
    var size = SIZES[+root.querySelector("input[type=range]").value], own = root.querySelector("input[type=checkbox]").checked, r = noticed(size, draws, own);
    var n = r.filter(Boolean).length;
    root.querySelector(".enough-n").textContent = size.toLocaleString("en-US");
    [].forEach.call(root.querySelectorAll(".lock-list li"), function (li, i) {
      li.className = r[i] ? "good" : "bad";
      li.querySelector("b").textContent = r[i] ? "noticed" : "missed";
      li.querySelector("em").textContent = r[i] ? r[i] + (r[i] === 1 ? " order differs" : " orders differ") : "";
    });
    root.querySelector(".cost-out").innerHTML = "<strong>" + n + " of 8 breaks are noticed.</strong> " +
      (n === 8 ? "Many old orders, and one that you thought of yourself." : size === 1000 ? "No customer ever ordered for exactly 40.00. More old orders cannot help. You must think of that one." :
        r[0] ? "Take other orders of the same number. Is the result the same?" : "The special line for C-0417 is gone, and nobody noticed.");
  }
  root.addEventListener("input", draw);
  root.querySelector("button").addEventListener("click", function () { draws++; draw(); });
  draw();
})();
