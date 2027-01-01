// The finding on the home page. Text comes from the sample report.
const cases = {
  token: {
    say: "A stranger writes their own login token, claiming to be an admin.",
    request: "POST /api/auth/refresh\nAuthorization: Bearer <header>.<sub:2, role:admin>.forged",
    open: ["200 OK", "The server signs it. They are now an admin."],
    fixed: ["401", "The server checks the signature and refuses."],
    before: "claims = jwt.decode(old);",
    after: "claims = jwt.verify(old, JWT_SECRET, { algorithms: ['HS256'] });",
  },
  command: {
    say: "Someone adds their own command to the end of a file name.",
    request: "GET /api/reports/export?file=x;sleep 2 #",
    open: ["2,056 ms", "The server paused for two seconds. It ran the command."],
    fixed: ["400", "The file name is not allowed. Nothing runs."],
    before: "// the file name is joined into a shell command",
    after: "if (!/^[A-Za-z0-9_-]+\\.html$/.test(file))\n  return res.status(400)",
  },
  invoice: {
    say: "Alice is signed in. She asks for an invoice that belongs to Bob.",
    request: "GET /api/invoices/102",
    open: ["200 OK", '{"id":102,"user_id":2,"amount":900}'],
    fixed: ["404", "Alice can’t see it, or tell that it exists."],
    before: "WHERE id = ?",
    after: "WHERE id = ? AND user_id = ?",
  },
};

const box = document.getElementById("finding");
if (box) {
  const get = (name) => box.querySelector(`[data-${name}]`);
  const fix = get("fix");
  const picks = [...box.querySelectorAll("[data-case]")];
  let current = "token";
  let fixed = false;
  const draw = () => {
    const c = cases[current];
    const [status, result] = fixed ? c.fixed : c.open;
    get("say").textContent = c.say;
    get("request").textContent = c.request;
    get("status").textContent = status;
    get("result").textContent = result;
    get("code").textContent = fixed ? c.after : c.before;
    get("state").dataset.state = fixed ? "fixed" : "open";
    fix.textContent = fixed ? "Undo the fix" : "Apply the fix";
    picks.forEach((b) => b.setAttribute("aria-pressed", b.dataset.case === current));
  };
  picks.forEach((b) => b.addEventListener("click", () => { current = b.dataset.case; fixed = false; draw(); }));
  fix.removeAttribute("aria-pressed");
  fix.addEventListener("click", () => { fixed = !fixed; draw(); });
  box.classList.add("ready");
}

// Recover the text one byte at a time, from the end, once it is on screen.
const bytes = document.getElementById("bytes");
if (bytes && !matchMedia("(prefers-reduced-motion: reduce)").matches) {
  const cells = [...bytes.children];
  new IntersectionObserver((seen, watch) => {
    if (!seen.some((s) => s.isIntersecting)) return;
    watch.disconnect();
    cells.forEach((c) => { c.textContent = c.dataset.hex; c.classList.remove("got"); });
    cells.reverse().forEach((c, n) => setTimeout(() => { c.textContent = c.dataset.plain; c.classList.add("got"); }, 500 + n * 90));
  }, { threshold: 0.5 }).observe(bytes);
}

// Load YouTube only when someone asks for the video.
document.querySelectorAll("[data-video]").forEach((v) => {
  v.querySelector("a").addEventListener("click", (event) => {
    if (event.ctrlKey || event.metaKey) return;
    event.preventDefault();
    const frame = document.createElement("iframe");
    frame.src = `https://www.youtube-nocookie.com/embed/${v.dataset.video}?autoplay=1`;
    frame.title = "Video lesson";
    frame.allow = "autoplay; fullscreen; encrypted-media; picture-in-picture";
    frame.referrerPolicy = "strict-origin-when-cross-origin";
    v.replaceChildren(frame);
    frame.focus();
  });
});

// Keep the lesson list out of the way on phones.
if (matchMedia("(max-width: 900px)").matches) {
  document.querySelectorAll(".lessons details").forEach((d) => { d.open = false; });
}

// Copy buttons for commands.
if (navigator.clipboard) {
  document.querySelectorAll(".prose pre:not(.mermaid)").forEach((pre) => {
    const wrap = document.createElement("div");
    wrap.className = "code";
    pre.replaceWith(wrap);
    const b = document.createElement("button");
    b.type = "button";
    b.textContent = "Copy";
    b.addEventListener("click", async () => {
      await navigator.clipboard.writeText(pre.textContent.trim());
      b.textContent = "Copied";
      setTimeout(() => { b.textContent = "Copy"; }, 1500);
    });
    wrap.append(pre, b);
  });
}
