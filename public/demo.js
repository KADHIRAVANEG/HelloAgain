const buttons = document.querySelectorAll("button[data-path]");
const status = document.querySelector("#response-status");
const route = document.querySelector("#request-path");
const body = document.querySelector("#response-body");
let pending = false;

async function runRequest(button) {
  if (pending) return;
  pending = true;

  const path = button.dataset.path;
  for (const control of buttons) {
    control.setAttribute("aria-disabled", "true");
    if (control === button) {
      control.setAttribute("aria-current", "true");
    } else {
      control.removeAttribute("aria-current");
    }
  }

  route.textContent = `GET ${path}`;
  status.textContent = "Requesting";
  delete status.dataset.result;
  body.textContent = "";

  try {
    const response = await fetch(path, {
      cache: "no-store",
      signal: AbortSignal.timeout(10000),
    });
    const payload = await response.text();
    status.textContent = `HTTP ${response.status}`;
    status.dataset.result = response.ok ? "ok" : "error";
    try {
      body.textContent = JSON.stringify(JSON.parse(payload), null, 2);
    } catch {
      body.textContent = payload || "The response body was empty.";
    }
  } catch (error) {
    const timedOut = error.name === "TimeoutError";
    status.textContent = timedOut ? "Timed out" : "Request failed";
    status.dataset.result = "error";
    body.textContent = "The endpoint didn’t respond. Run the request again to retry.";
  } finally {
    pending = false;
    for (const control of buttons) control.removeAttribute("aria-disabled");
  }
}

for (const button of buttons) {
  button.hidden = false;
  button.addEventListener("click", () => runRequest(button));
}
runRequest(buttons[0]);
