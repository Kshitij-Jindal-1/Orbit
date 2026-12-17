const chips = [
  "TV ka volume 20 karo",
  "mute the tv",
  "go home",
  "open YouTube on tv",
  "turn off the tv",
  "delete all files on my laptop",
];

const findButton = document.querySelector("#find");
const found = document.querySelector("#found");
const pairForm = document.querySelector("#pair-form");
const pairError = document.querySelector("#pair-error");
const result = document.querySelector("#result");
const confirmBox = document.querySelector("#confirm");
const confirmText = document.querySelector("#confirm-text");
const text = document.querySelector("#text");
let pending = "";

document.querySelector("#chips").innerHTML = chips
  .map((item) => `<button type="button" data-chip="${item}">${item}</button>`)
  .join("");

document.querySelector("#chips").addEventListener("click", (event) => {
  const chip = event.target.closest("button");
  if (!chip) return;
  text.value = chip.dataset.chip;
  send(false);
});

findButton.addEventListener("click", async () => {
  const body = await post("/api/discover", {});
  found.hidden = false;
  found.innerHTML = `<p><strong>${body.name}</strong> looks like Android TV (${Math.round(body.confidence * 100)}%). Identity ${body.identity}. The brand was not asked.</p>`;
  pairForm.hidden = false;
  const state = await getState();
  if (state.pairing_code) {
    found.insertAdjacentHTML(
      "beforeend",
      `<p>The TV is showing <strong>${state.pairing_code}</strong>. On a real set you would read this off the screen.</p>`,
    );
  }
});

pairForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  const body = await post("/api/pair", { code: document.querySelector("#code").value });
  pairError.hidden = body.ok;
  pairError.textContent = body.ok ? "" : body.message;
  if (body.ok) render(await getState());
});

document.querySelector("#command-form").addEventListener("submit", (event) => {
  event.preventDefault();
  send(false);
});

document.querySelector("#confirm-yes").addEventListener("click", () => send(true));
document.querySelector("#confirm-no").addEventListener("click", () => {
  confirmBox.hidden = true;
  result.textContent = "Cancelled. The TV was not changed.";
});

document.querySelector("#pad").addEventListener("click", async (event) => {
  const button = event.target.closest("button");
  if (!button || button.disabled) return;
  const body = await post("/api/key", { key: button.dataset.key });
  result.textContent = body.message;
  render(await getState());
});

async function send(confirmed) {
  pending = text.value;
  const body = await post("/api/command", { text: pending, confirmed });
  confirmBox.hidden = body.status !== "confirm";
  if (body.status === "confirm") {
    confirmText.textContent = body.message;
    result.textContent = "Waiting for you.";
    return;
  }
  result.textContent = body.message;
  render(await getState());
}

async function post(url, payload) {
  const response = await fetch(url, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  return response.json();
}

async function getState() {
  const response = await fetch("/api/state");
  return response.json();
}

function render(state) {
  const paired = state.paired;
  document.querySelectorAll("#pad button").forEach((button) => {
    button.disabled = !paired;
  });
  document.querySelector("#tier").hidden = !paired;
  document.querySelector("#tv-state").hidden = !paired;
  document.querySelector("#remote-note").textContent = paired
    ? "Keys go out as RemoteKeyInject. Volume 20 is reached by volume keys, because the protocol has no absolute level."
    : "Pair a TV to enable the pad.";
  if (paired && state.tv) {
    document.querySelector("#st-power").textContent = state.tv.power ? "On" : "Off";
    document.querySelector("#st-volume").textContent = state.tv.muted
      ? `${state.tv.volume} muted`
      : String(state.tv.volume);
    document.querySelector("#st-app").textContent = state.tv.app;
  }
  const caps = document.querySelector("#caps");
  const empty = document.querySelector("#cap-empty");
  empty.hidden = paired;
  caps.innerHTML = (state.capabilities || [])
    .map(
      (cap) =>
        `<li><span class="level">${cap.level}</span> ${cap.name}. ${cap.notes}</li>`,
    )
    .join("");
  document.querySelector("#audit").innerHTML = (state.audit || [])
    .slice()
    .reverse()
    .map(
      (row) =>
        `<li>${row.outcome} · ${row.tool || "—"} · ${row.detail}</li>`,
    )
    .join("");
  if (paired) pairForm.hidden = true;
}

getState().then(render);
