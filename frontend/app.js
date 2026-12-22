"use strict";

const $ = selector => document.querySelector(selector);
const channels = [
  ["mq2", "MQ-2", "#147f67"],
  ["mq3", "MQ-3", "#8260cd"],
  ["mq5", "MQ-5", "#d66529"],
  ["mq7", "MQ-7", "#bc4286"],
  ["mq135", "MQ-135", "#3075d9"]
];
const time = row => row.time_utc.slice(11, 19);
const number = n => Number(n.toFixed(1)).toString();
const source = $("#source");
let rows = [];
let paused = false;
let generation = 0;
let timer;
let cursor = demoRows.length;

function status(text, warning = false) {
  $("#status").textContent = text;
  $("#status").classList.toggle("warning", warning);
}

function render() {
  const latest = rows.at(-1);
  $("#label").textContent = latest?.prediction ?? "Waiting";
  $("#model").textContent = latest ? latest.model + " model" : "No data";
  $("#clock").textContent = latest ? time(latest) + " UTC" : "";
  $("#score").textContent = latest?.score != null ? Math.round(latest.score * 100) + "% model score" : "";
  $("#count").textContent = rows.length + " samples";
  $("#cards").replaceChildren(...channels.map(([key, name, color]) => {
    const card = document.createElement("article");
    card.style.setProperty("--color", color);
    const title = document.createElement("h3");
    title.textContent = name;
    const value = document.createElement("strong");
    value.textContent = latest ? number(latest[key]) : "—";
    card.append(title, value);
    return card;
  }));
}

async function refresh() {
  clearTimeout(timer);
  const version = ++generation;
  if (paused) return;
  const demo = source.value === "demo";
  const limit = Number($("#window").value);
  $("#context").textContent = demo ? "Synthetic demo · No hardware connected to this view" : "Live inputs · Polling every 2 seconds";
  $("#message").hidden = true;
  try {
    if (demo) {
      rows = demoRows.slice(Math.max(0, cursor - limit), cursor);
      status("Demo");
    } else {
      const response = await fetch("/history?limit=" + limit + "&source=" + source.value, {
        cache: "no-store", signal: AbortSignal.timeout(6000)
      });
      if (!response.ok) throw new Error("History unavailable");
      const data = await response.json();
      if (version !== generation) return;
      rows = data.reverse();
      status(rows.length ? "Live" : "Waiting");
    }
  } catch {
    if (version !== generation) return;
    rows = [];
    status("Offline", true);
    $("#message").textContent = "Cannot reach the API. Start the local server or choose Demo recording.";
    $("#message").hidden = false;
  }
  render();
  timer = setTimeout(() => {
    if (demo) cursor = cursor % demoRows.length + 1;
    refresh();
  }, 2000);
}

function resume() {
  paused = false;
  $("#pause").textContent = "Pause";
  refresh();
}

$("#pause").onclick = () => {
  if (paused) return resume();
  paused = true;
  clearTimeout(timer);
  generation++;
  status("Paused");
  $("#pause").textContent = "Resume";
};
source.onchange = resume;
$("#window").onchange = resume;
if (location.protocol !== "file:" && location.hash !== "#demo") source.value = "";
refresh();
