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
let cursor = 100;

function status(text, warning = false) {
  $("#status").textContent = text;
  $("#status").classList.toggle("warning", warning);
}

function svg(parent, tag, attrs, text) {
  const node = document.createElementNS("http://www.w3.org/2000/svg", tag);
  for (const [key, value] of Object.entries(attrs)) node.setAttribute(key, value);
  if (text !== undefined) node.textContent = text;
  parent.append(node);
  return node;
}

const hidden = new Set();
for (const [key, name, color] of channels) {
  const button = document.createElement("button");
  button.textContent = name;
  button.style.setProperty("--color", color);
  button.setAttribute("aria-pressed", "true");
  button.onclick = () => {
    if (hidden.has(key)) hidden.delete(key);
    else if (hidden.size < channels.length - 1) hidden.add(key);
    button.setAttribute("aria-pressed", !hidden.has(key));
    drawChart();
  };
  $("#legend").append(button);
}

function drawChart() {
  const host = $("#chart");
  host.replaceChildren();
  if (!rows.length) {
    host.textContent = "Waiting for samples";
    return;
  }
  const width = Math.max(220, host.clientWidth);
  const chart = svg(host, "svg", {
    viewBox: "0 0 " + width + " 230", role: "img",
    "aria-label": "Raw ADC counts by sample, oldest to newest"
  });
  const x = i => 40 + (width - 68) * i / Math.max(1, rows.length - 1);
  const y = value => 198 - 184 * value / 1023;
  for (const tick of [0, 256, 512, 768, 1023]) {
    svg(chart, "line", {x1: 40, x2: width - 24, y1: y(tick), y2: y(tick), stroke: "#e0e9e7"});
    svg(chart, "text", {x: 29, y: y(tick) + 4, "text-anchor": "end"}, tick);
  }
  const divisions = Math.min(rows.length - 1, Math.max(1, Math.floor(width / 108)));
  for (let i = 0; i <= divisions; i++) {
    const j = Math.round(i * (rows.length - 1) / (divisions || 1));
    svg(chart, "text", {x: x(j), y: 223, "text-anchor": "middle"}, time(rows[j]));
  }
  for (const [key, name, color] of channels) {
    if (hidden.has(key)) continue;
    const points = rows.map((row, i) => x(i) + "," + y(row[key])).join(" ");
    svg(chart, "polyline", {points, fill: "none", stroke: color, "stroke-width": 2.2,
      "stroke-linejoin": "round", "aria-label": name});
    svg(chart, "circle", {cx: x(rows.length - 1), cy: y(rows.at(-1)[key]), r: 3.5, fill: color});
  }
}
new ResizeObserver(drawChart).observe($("#chart"));

function fingerprint(latest) {
  const host = $("#fingerprint");
  host.replaceChildren();
  if (!latest) return;
  const graph = svg(host, "svg", {viewBox: "0 0 280 188", role: "img",
    "aria-label": "Latest channel profile, 0 to 1023 ADC counts"});
  function point(i, radius) {
    const a = i * 2 * Math.PI / 5;
    return [140 + radius * Math.sin(a), 98 - radius * Math.cos(a)];
  }
  for (const radius of [17, 34, 51, 68]) {
    const points = channels.map((_, i) => point(i, radius)).join(" ");
    svg(graph, "polygon", {points, fill: "none", stroke: "#407069"});
  }
  const dots = channels.map(([key, name], i) => {
    const [x, y] = point(i, 68);
    svg(graph, "line", {x1: 140, y1: 98, x2: x, y2: y, stroke: "#407069"});
    const [tx, ty] = point(i, i === 0 ? 84 : 94);
    svg(graph, "text", {x: tx, y: ty + 4, "text-anchor": "middle"}, name);
    return point(i, latest[key] * 68 / 1023);
  });
  svg(graph, "polygon", {points: dots.join(" "), fill: "#b5ffa344", stroke: "#b5ffa3", "stroke-width": 2});
  for (const [cx, cy] of dots) svg(graph, "circle", {cx, cy, r: 3, fill: "#b5ffa3"});
}

let baseline;
$("#baseline").onclick = () => {
  baseline = baseline ? null : rows.at(-1);
  render();
};

function renderLog() {
  $("#export").disabled = rows.length === 0;
  $("#log tbody").replaceChildren(...rows.slice().reverse().map(row => {
    const tr = document.createElement("tr");
    const values = [row.time_utc.slice(0, 19).replace("T", " "), row.source,
      ...channels.map(([key]) => number(row[key])), row.prediction];
    for (const text of values) {
      const td = document.createElement("td");
      td.textContent = text;
      tr.append(td);
    }
    return tr;
  }));
}

$("#export").onclick = () => {
  const fields = ["id", "time_utc", "source", ...channels.map(([key]) => key), "prediction", "model", "score"];
  const lines = rows.map(row => fields.map(key => row[key]).join(","));
  const blob = new Blob([[fields.join(","), ...lines, ""].join("\r\n")], {type: "text/csv"});
  const link = document.createElement("a");
  link.download = "enose-" + (source.value || "all") + ".csv";
  link.href = URL.createObjectURL(blob);
  link.click();
  setTimeout(() => URL.revokeObjectURL(link.href), 1000);
};

function render() {
  $("#seek").value = cursor;
  $("#position").textContent = cursor + " / " + demoRows.length;
  drawChart();
  renderLog();
  const latest = rows.at(-1);
  fingerprint(latest);
  $("#baseline").disabled = !latest && !baseline;
  $("#baseline").textContent = baseline ? "Clear baseline · " + time(baseline) : "Set baseline";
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
    const detail = document.createElement("small");
    if (latest && baseline) {
      const diff = latest[key] - baseline[key];
      detail.textContent = (diff > 0 ? "+" : "") + number(diff) + " vs baseline";
    } else if (latest) {
      const series = rows.map(row => row[key]);
      detail.textContent = "Range " + number(Math.min(...series)) + " – " + number(Math.max(...series));
    }
    const meter = document.createElement("meter");
    meter.max = 1023;
    meter.value = latest?.[key] ?? 0;
    meter.setAttribute("aria-label", name + " ADC");
    card.append(title, value, meter, detail);
    if (latest) {
      const clipped = [0, 1023].includes(latest[key]);
      const flat = rows.length >= 10 && rows.slice(-10).every(row => row[key] === latest[key]);
      if (clipped || flat) {
        const flag = document.createElement("small");
        flag.className = "flag";
        flag.textContent = clipped ? "At ADC limit" : "10 identical values";
        card.append(flag);
      }
    }
    return card;
  }));
}

async function refresh() {
  clearTimeout(timer);
  const version = ++generation;
  if (paused) return;
  const demo = source.value === "demo";
  const limit = Number($("#window").value);
  $("#playback").hidden = !demo;
  $("#context").textContent = demo ? "Demo recording · Synthetic data · Raw ADC counts" : "Live inputs · Polling every 2 seconds";
  if (demo) $("#message").hidden = true;
  try {
    if (demo) {
      rows = demoRows.slice(Math.max(0, cursor - limit), cursor);
      status("Demo");
      if (cursor === demoRows.length) {
        paused = true;
        $("#pause").textContent = "Replay";
        status("Demo ended");
      }
    } else {
      const response = await fetch("/history?limit=" + limit + "&source=" + source.value, {
        cache: "no-store", signal: AbortSignal.timeout(6000)
      });
      if (!response.ok) throw new Error("History unavailable");
      const data = await response.json();
      if (version !== generation) return;
      rows = data.reverse();
      if (rows.length) $("#context").textContent = "Latest source · " + rows.at(-1).source + " · Raw ADC counts · Refreshes every 2 s";
      const age = rows.length ? Date.now() - Date.parse(rows.at(-1).time_utc) : 0;
      const stale = age > 15000 || age < -15000 || !Number.isFinite(age);
      status(stale ? "Stale" : rows.length ? "Live" : "Waiting", stale);
      $("#message").hidden = rows.length > 0 && !stale;
      if (!rows.length || stale) {
        $("#message").textContent = stale ? "Last recorded readings only. Check the sender and system clocks." :
          "No readings yet. Select Demo recording above or connect a sender.";
        $("#message").hidden = false;
      }
    }
  } catch {
    if (version !== generation) return;
    rows = [];
    status("Offline", true);
    $("#message").textContent = "Cannot reach the API. Start the local server or choose Demo recording.";
    $("#message").hidden = false;
  }
  render();
  if (paused) return;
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
  if (paused) {
    if (source.value === "demo" && cursor === demoRows.length) cursor = 1;
    return resume();
  }
  paused = true;
  clearTimeout(timer);
  generation++;
  status("Paused");
  $("#pause").textContent = "Resume";
};
source.onchange = () => {
  baseline = null;
  cursor = 100;
  rows = [];
  render();
  resume();
};
$("#seek").oninput = event => {
  if (source.value !== "demo") return;
  clearTimeout(timer);
  generation++;
  paused = true;
  cursor = Number(event.target.value);
  rows = demoRows.slice(Math.max(0, cursor - Number($("#window").value)), cursor);
  status("Paused");
  $("#pause").textContent = cursor === demoRows.length ? "Replay" : "Resume";
  render();
};
$("#window").onchange = resume;
if (location.protocol === "file:") {
  for (const option of source.options) option.disabled = option.value !== "demo";
} else if (location.hash !== "#demo") source.value = "";
refresh();
