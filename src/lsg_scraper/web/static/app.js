"use strict";
// The script of the lsg-scraper page. It asks the server for the run's status
// every second and shows it, and the Start button asks the server to start a run.
// Every value from the server is shown with textContent, never as HTML: text
// from the site could contain < and >, and as HTML it could run code (O-44).

const POLL_INTERVAL_MS = 1000;
const START_HEADER = "X-LSG-Scraper";
const START_HEADER_VALUE = "start";

// What the data table shows now, so it is rebuilt only when this changes.
let drawnColumnsKey = null;
let drawnRowCount = -1;

function byId(id) { return document.getElementById(id); }

// ---- Small helpers ----

// A table cell (td or th) holding the value as plain text.
function makeCell(tagName, value) {
  const cell = document.createElement(tagName);
  cell.textContent = value === null || value === undefined ? "" : String(value);
  return cell;
}

// A table row of td cells, with an optional class name.
function makeRow(values, className) {
  const row = document.createElement("tr");
  if (className) {
    row.className = className;
  }
  row.replaceChildren(...values.map((value) => makeCell("td", value)));
  return row;
}

// "5 of 60", or just "5" while the total is not known yet.
function progressText(done, total) {
  return total === null ? String(done) : `${done} of ${total}`;
}

// ---- Showing the status ----

function showStatusLine(status) {
  const statusText = byId("status-text");
  statusText.textContent = status.status_text;
  // The state as a class lets the styles colour "succeeded" and "failed".
  statusText.className = `status ${status.state}`;
}

function showProgress(status) {
  byId("pages-progress").textContent = progressText(status.pages_done, status.pages_total);
  byId("rows-progress").textContent = progressText(
    status.rows_collected,
    status.expected_total_rows,
  );
  byId("current-url").textContent = status.current_url ?? "";
  byId("result-message").textContent = status.result_message ?? "";
}

function updateStartButton(state) {
  const hasSites = byId("site-select").options.length > 0;
  byId("start-button").disabled = state === "running" || !hasSites;
}

// One row per code letter, then a Total row once the expected total is known.
function showCountCheck(status) {
  const rows = status.prefix_counts.map((count) => {
    const matches = count.expected === count.found;
    return makeRow(
      [count.letter, count.expected, count.found, matches ? "yes" : "no"],
      matches ? "match" : "mismatch",
    );
  });
  if (status.prefix_counts.length > 0 && status.expected_total_rows !== null) {
    const matches = status.expected_total_rows === status.rows_collected;
    rows.push(
      makeRow(
        ["Total", status.expected_total_rows, status.rows_collected, matches ? "yes" : "no"],
        matches ? "match" : "mismatch",
      ),
    );
  }
  byId("count-body").replaceChildren(...rows);
}

function showChecks(status) {
  const rows = status.checks.map((check) =>
    makeRow(
      [check.name, check.passed ? "passed" : "failed", check.expected, check.found, check.detail],
      check.passed ? "match" : "mismatch",
    ),
  );
  byId("check-body").replaceChildren(...rows);
}

// The data table can hold 1200 rows and the status arrives every second, so it
// is rebuilt only when the columns or the number of rows changed.
function showData(status) {
  const columnsKey = JSON.stringify(status.columns);
  if (columnsKey === drawnColumnsKey && status.rows.length === drawnRowCount) {
    return;
  }
  const headerRow = document.createElement("tr");
  headerRow.replaceChildren(...status.columns.map((name) => makeCell("th", name)));
  byId("data-head").replaceChildren(headerRow);
  byId("data-body").replaceChildren(...status.rows.map((values) => makeRow(values, "")));
  drawnColumnsKey = columnsKey;
  drawnRowCount = status.rows.length;
}

function showStatus(status) {
  showStatusLine(status);
  showProgress(status);
  updateStartButton(status.state);
  showCountCheck(status);
  showChecks(status);
  showData(status);
}

// ---- Asking the server ----

// Asks for the status, shows it, and only then plans the next request,
// so two requests never overlap even when the server is slow.
async function poll() {
  try {
    const answer = await fetch("/status", { cache: "no-store" });
    if (!answer.ok) {
      throw new Error(`HTTP ${answer.status}`);
    }
    showStatus(await answer.json());
  } catch (error) {
    byId("status-text").textContent = `The UI server cannot be reached (${error.message}).`;
  }
  window.setTimeout(poll, POLL_INTERVAL_MS);
}

function showStartError(message) {
  const startError = byId("start-error");
  startError.textContent = `Could not start: ${message}`;
  startError.hidden = false;
  byId("start-button").disabled = false;
}

// Sends POST /start. A run that started shows through the next poll.
async function startRun() {
  const startButton = byId("start-button");
  const startError = byId("start-error");
  startButton.disabled = true;
  startError.textContent = "";
  startError.hidden = true;
  try {
    const answer = await fetch("/start", {
      method: "POST",
      headers: { "Content-Type": "application/json", [START_HEADER]: START_HEADER_VALUE },
      body: JSON.stringify({ site_id: byId("site-select").value }),
    });
    if (!answer.ok) {
      // The server explains a refusal in the "error" field of its JSON answer.
      const body = await answer.json().catch(() => ({}));
      showStartError(body.error ?? `HTTP ${answer.status}`);
    }
  } catch (error) {
    showStartError(error.message);
  }
}

byId("start-button").addEventListener("click", startRun);
poll();
