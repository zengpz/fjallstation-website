// The home page: a click on a call shows the example data of that call.
// The text comes in like the output of a language model. The data is in the page (see build.py).

(function () {
  const SPEED = 0.6; // characters for each millisecond
  const PAUSE = 400 * SPEED; // the wait before the next speaker of a chat, as characters

  const data = JSON.parse(document.getElementById("examples").textContent);
  const box = document.getElementById("example");
  const screen = box.querySelector("pre");
  const calls = document.querySelectorAll(".calls button");
  const still = window.matchMedia("(prefers-reduced-motion: reduce)");

  let part = null; // the call that is open: "corpus", "instruct" or "env"
  let index = 0; // the row of its example data
  let run = 0; // a new run stops the run before it
  let atOnce = false;

  function show() {
    const set = data[part];
    const row = set.rows[index];
    const mine = ++run;
    atOnce = still.matches;

    box.querySelector(".id").textContent = row.id;
    box.querySelector(".shows").textContent = set.shows;
    box.querySelector(".count").textContent = index + 1 + " of " + set.rows.length;

    // Each part of the row: a label (the speaker of a chat) and the text, both empty at the start.
    screen.textContent = "";
    screen.scrollTop = 0;
    let total = 0;
    const parts = row.parts.map(function ([label, text], i) {
      const head = document.createElement("b");
      head.textContent = (i ? "\n\n" : "") + (label ? label + "\n" : "");
      head.hidden = true;
      const node = document.createTextNode("");
      screen.append(head, node);
      if (i) total += PAUSE;
      const from = total;
      total += text.length;
      return { head, node, text, from };
    });
    const cursor = document.createElement("span");
    cursor.className = "cursor";
    screen.append(cursor);

    const start = performance.now();
    function frame(now) {
      if (mine !== run) return;
      const count = atOnce ? total : Math.min(total, Math.floor((now - start) * SPEED));
      for (const p of parts) {
        p.head.hidden = count < p.from;
        p.node.data = p.text.slice(0, Math.max(0, count - p.from));
      }
      if (count < total) requestAnimationFrame(frame);
      else cursor.classList.add("rest"); // the text is complete: the cursor stays and blinks
    }
    requestAnimationFrame(frame);
  }

  // A call: the first click opens its example data, the second click closes it.
  calls.forEach(function (call) {
    call.addEventListener("click", function () {
      part = part === call.dataset.part ? null : call.dataset.part;
      index = 0;
      calls.forEach(function (other) {
        other.setAttribute("aria-expanded", String(other.dataset.part === part));
      });
      box.hidden = part === null;
      if (part === null) run++;
      else show();
    });
  });

  // The arrows: the example before and the next example.
  box.querySelectorAll("button").forEach(function (arrow) {
    arrow.addEventListener("click", function () {
      const count = data[part].rows.length;
      index = (index + Number(arrow.dataset.step) + count) % count;
      show();
    });
  });

  // A click on the text shows all of it at once.
  screen.addEventListener("click", function () {
    atOnce = true;
  });
})();
