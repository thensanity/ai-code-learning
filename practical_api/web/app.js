const state = {
  catalog: null,
  selectedCategory: "all",
  routeMode: "all",
  search: "",
  selectedPath: null,
  lastResponseEntry: null,
  compareEntryId: null,
};

const HISTORY_KEY = "practical_api_request_history";
const SCENARIO_NAMESPACE = "practical_api_scenarios:";
const WORKING_PAYLOAD_NAMESPACE = "practical_api_payload:";

const elements = {
  routeCount: document.getElementById("route-count"),
  methodCount: document.getElementById("method-count"),
  categoryList: document.getElementById("category-list"),
  routeModeList: document.getElementById("route-mode-list"),
  routeList: document.getElementById("route-list"),
  routeSearch: document.getElementById("route-search"),
  routeCategory: document.getElementById("route-category"),
  routePath: document.getElementById("route-path"),
  routeDescription: document.getElementById("route-description"),
  routeMethods: document.getElementById("route-methods"),
  routeHttpMethod: document.getElementById("route-http-method"),
  routeKind: document.getElementById("route-kind"),
  payloadEditor: document.getElementById("payload-editor"),
  responseView: document.getElementById("response-view"),
  responseStatus: document.getElementById("response-status"),
  responseTime: document.getElementById("response-time"),
  responseVisuals: document.getElementById("response-visuals"),
  runRoute: document.getElementById("run-route"),
  resetPayload: document.getElementById("reset-payload"),
  useExample: document.getElementById("use-example"),
  copyCurl: document.getElementById("copy-curl"),
  saveScenario: document.getElementById("save-scenario"),
  exportScenarios: document.getElementById("export-scenarios"),
  importScenarios: document.getElementById("import-scenarios"),
  scenarioFile: document.getElementById("scenario-file"),
  scenarioList: document.getElementById("scenario-list"),
  coverageGrid: document.getElementById("coverage-grid"),
  dashboardTitle: document.getElementById("dashboard-title"),
  dashboardDescription: document.getElementById("dashboard-description"),
  dashboardStats: document.getElementById("dashboard-stats"),
  dashboardMethods: document.getElementById("dashboard-methods"),
  dashboardRoutes: document.getElementById("dashboard-routes"),
  historyList: document.getElementById("history-list"),
  compareSummary: document.getElementById("compare-summary"),
  compareLeft: document.getElementById("compare-left"),
  compareRight: document.getElementById("compare-right"),
};

function formatWords(value) {
  return value.replace(/[-_]/g, " ").replace(/\b\w/g, (match) => match.toUpperCase());
}

function prettyJson(value) {
  return JSON.stringify(value, null, 2);
}

function categoryLabel(path) {
  const parts = path.split("/").filter(Boolean);
  return parts[1] || "system";
}

function payloadKey(route) {
  return `${WORKING_PAYLOAD_NAMESPACE}${route.path}`;
}

function scenarioKey(route) {
  return `${SCENARIO_NAMESPACE}${route.path}`;
}

function getSelectedRoute() {
  if (!state.catalog || !state.selectedPath) {
    return null;
  }
  return state.catalog.routes.find((route) => route.path === state.selectedPath) || null;
}

function getRoutes() {
  if (!state.catalog) {
    return [];
  }
  return state.catalog.routes.filter((route) => {
    const matchesCategory = state.selectedCategory === "all" || categoryLabel(route.path) === state.selectedCategory;
    const matchesKind = state.routeMode === "all" || route.route_kind === state.routeMode;
    if (!matchesCategory || !matchesKind) {
      return false;
    }
    const haystack = `${route.path} ${route.description} ${route.methods_used.join(" ")} ${route.route_kind}`.toLowerCase();
    return haystack.includes(state.search.toLowerCase());
  });
}

function loadHistory() {
  try {
    return JSON.parse(localStorage.getItem(HISTORY_KEY) || "[]");
  } catch {
    return [];
  }
}

function saveHistory(entries) {
  localStorage.setItem(HISTORY_KEY, JSON.stringify(entries.slice(0, 24)));
}

function addHistoryEntry(entry) {
  const history = loadHistory();
  history.unshift(entry);
  saveHistory(history);
}

function getHistoryForRoute(route) {
  if (!route) {
    return [];
  }
  return loadHistory().filter((entry) => entry.path === route.path);
}

function getCompareEntry() {
  if (!state.compareEntryId) {
    return null;
  }
  return loadHistory().find((entry) => entry.id === state.compareEntryId) || null;
}

function getExamplePayloadText(route) {
  return prettyJson(route.example_payload || {});
}

function getEditorPayloadText(route) {
  const saved = localStorage.getItem(payloadKey(route));
  if (saved !== null) {
    return saved;
  }
  return getExamplePayloadText(route);
}

function saveWorkingPayload(route) {
  if (!route || route.method === "GET") {
    return;
  }
  localStorage.setItem(payloadKey(route), elements.payloadEditor.value);
}

function setEditorPayload(text) {
  elements.payloadEditor.value = text;
}

function renderRouteModes() {
  const counts = { all: state.catalog.routes.length, focused: 0, stack: 0, reference: 0 };
  state.catalog.routes.forEach((route) => {
    counts[route.route_kind] += 1;
  });
  const modes = [
    { key: "all", label: "All" },
    { key: "focused", label: "Focused" },
    { key: "stack", label: "Stacks" },
    { key: "reference", label: "Reference" },
  ];
  const fragment = document.createDocumentFragment();
  modes.forEach((mode) => {
    const button = document.createElement("button");
    button.type = "button";
    button.className = `chip${state.routeMode === mode.key ? " active" : ""}`;
    button.textContent = `${mode.label} (${counts[mode.key] || 0})`;
    button.addEventListener("click", () => {
      state.routeMode = mode.key;
      renderRouteModes();
      renderDashboard();
      renderRouteList();
    });
    fragment.appendChild(button);
  });
  elements.routeModeList.replaceChildren(fragment);
}

function renderCategories() {
  const fragment = document.createDocumentFragment();
  const categories = [{ key: "all", label: "All Fields", count: state.catalog.routes.length }, ...state.catalog.categories];
  categories.forEach((category) => {
    const button = document.createElement("button");
    button.type = "button";
    button.className = `chip${state.selectedCategory === category.key ? " active" : ""}`;
    button.textContent = `${category.label} (${category.count})`;
    button.addEventListener("click", () => {
      state.selectedCategory = category.key;
      renderCategories();
      renderDashboard();
      renderRouteList();
    });
    fragment.appendChild(button);
  });
  elements.categoryList.replaceChildren(fragment);
}

function renderRouteList() {
  const routes = getRoutes();
  if (!routes.length) {
    const empty = document.createElement("div");
    empty.className = "empty-state";
    empty.textContent = "No routes match the current filters.";
    elements.routeList.replaceChildren(empty);
    return;
  }

  if (!routes.some((route) => route.path === state.selectedPath)) {
    state.selectedPath = routes[0].path;
  }

  const fragment = document.createDocumentFragment();
  routes.forEach((route) => {
    const card = document.createElement("button");
    card.type = "button";
    card.className = `route-card${state.selectedPath === route.path ? " active" : ""}`;
    card.addEventListener("click", () => {
      state.selectedPath = route.path;
      renderRouteList();
      renderSelection();
    });

    const header = document.createElement("header");
    const strong = document.createElement("strong");
    strong.textContent = route.path;
    const method = document.createElement("span");
    method.className = `http-pill ${route.method.toLowerCase()}`;
    method.textContent = route.method;
    header.append(strong, method);

    const meta = document.createElement("div");
    meta.className = "route-meta-row";
    const kind = document.createElement("span");
    kind.className = "kind-pill";
    kind.textContent = formatWords(route.route_kind);
    const methods = document.createElement("span");
    methods.className = "subtle-pill";
    methods.textContent = `${route.methods_used.length} method${route.methods_used.length === 1 ? "" : "s"}`;
    meta.append(kind, methods);

    const desc = document.createElement("p");
    desc.textContent = route.description;

    card.append(header, meta, desc);
    fragment.appendChild(card);
  });

  elements.routeList.replaceChildren(fragment);
  renderSelection();
}

function renderSelection() {
  const route = getSelectedRoute();
  if (!route) {
    return;
  }

  elements.routeCategory.textContent = formatWords(categoryLabel(route.path));
  elements.routePath.textContent = route.path;
  elements.routeDescription.textContent = route.description;
  elements.routeHttpMethod.textContent = route.method;
  elements.routeKind.textContent = formatWords(route.route_kind);
  elements.payloadEditor.disabled = route.method === "GET";
  elements.useExample.disabled = route.method === "GET";
  elements.saveScenario.disabled = route.method === "GET";

  setEditorPayload(getEditorPayloadText(route));

  const badges = document.createDocumentFragment();
  route.methods_used.forEach((methodName) => {
    const pill = document.createElement("span");
    pill.className = "method-pill";
    pill.textContent = methodName;
    badges.appendChild(pill);
  });
  elements.routeMethods.replaceChildren(badges);
  renderScenarioLibrary();
  renderHistory();
  renderComparePanel();
}

function renderCoverage() {
  const fragment = document.createDocumentFragment();
  Object.entries(state.catalog.method_coverage)
    .sort((a, b) => a[0].localeCompare(b[0]))
    .forEach(([methodName, paths]) => {
      const card = document.createElement("div");
      card.className = "coverage-card";
      const title = document.createElement("strong");
      title.textContent = methodName;
      const body = document.createElement("span");
      body.textContent = `${paths.length} route${paths.length === 1 ? "" : "s"} use this method`;
      card.append(title, body);
      fragment.appendChild(card);
    });
  elements.coverageGrid.replaceChildren(fragment);
}

function renderDashboard() {
  const routes = getRoutes();
  const label = state.selectedCategory === "all" ? "All Fields" : formatWords(state.selectedCategory);
  elements.dashboardTitle.textContent = label;
  elements.dashboardDescription.textContent = `Filtered to ${routes.length} route${routes.length === 1 ? "" : "s"} in ${state.routeMode === "all" ? "all route types" : formatWords(state.routeMode)}.`;

  const uniqueMethods = new Set();
  let stackCount = 0;
  let focusedCount = 0;
  let referenceCount = 0;
  const methodUsage = {};

  routes.forEach((route) => {
    route.methods_used.forEach((method) => {
      uniqueMethods.add(method);
      methodUsage[method] = (methodUsage[method] || 0) + 1;
    });
    if (route.route_kind === "stack") {
      stackCount += 1;
    } else if (route.route_kind === "focused") {
      focusedCount += 1;
    } else {
      referenceCount += 1;
    }
  });

  const stats = [
    { label: "Routes", value: routes.length },
    { label: "Methods", value: uniqueMethods.size },
    { label: "Stacks", value: stackCount },
    { label: "Focused", value: focusedCount },
    { label: "Reference", value: referenceCount },
  ];

  const statsFragment = document.createDocumentFragment();
  stats.forEach((stat) => {
    const card = document.createElement("div");
    card.className = "dashboard-stat";
    const labelNode = document.createElement("span");
    labelNode.className = "stat-label";
    labelNode.textContent = stat.label;
    const valueNode = document.createElement("strong");
    valueNode.textContent = stat.value;
    card.append(labelNode, valueNode);
    statsFragment.appendChild(card);
  });
  elements.dashboardStats.replaceChildren(statsFragment);

  const topMethods = Object.entries(methodUsage)
    .sort((a, b) => b[1] - a[1] || a[0].localeCompare(b[0]))
    .slice(0, 8);
  renderBarList(elements.dashboardMethods, topMethods, (item) => item[0], (item) => item[1]);

  const routeFragment = document.createDocumentFragment();
  routes.slice(0, 6).forEach((route) => {
    const item = document.createElement("div");
    item.className = "dashboard-route-item";
    const strong = document.createElement("strong");
    strong.textContent = route.path;
    const span = document.createElement("span");
    span.textContent = `${formatWords(route.route_kind)} · ${route.methods_used.join(", ")}`;
    item.append(strong, span);
    routeFragment.appendChild(item);
  });
  if (!routes.length) {
    const empty = document.createElement("div");
    empty.className = "empty-state compact";
    empty.textContent = "No routes match the current dashboard filter.";
    routeFragment.appendChild(empty);
  }
  elements.dashboardRoutes.replaceChildren(routeFragment);
}

function renderBarList(container, items, labelFn, valueFn) {
  container.replaceChildren();
  if (!items.length) {
    const empty = document.createElement("div");
    empty.className = "empty-state compact";
    empty.textContent = "No data available.";
    container.appendChild(empty);
    return;
  }
  const maxValue = Math.max(...items.map((item) => valueFn(item)), 1);
  const fragment = document.createDocumentFragment();
  items.forEach((item) => {
    const row = document.createElement("div");
    row.className = "bar-row";
    const label = document.createElement("span");
    label.className = "bar-label";
    label.textContent = labelFn(item);
    const barWrap = document.createElement("div");
    barWrap.className = "bar-wrap";
    const bar = document.createElement("div");
    bar.className = "bar-fill";
    bar.style.width = `${Math.max(8, valueFn(item) / maxValue * 100)}%`;
    const value = document.createElement("span");
    value.className = "bar-value";
    value.textContent = valueFn(item);
    barWrap.appendChild(bar);
    row.append(label, barWrap, value);
    fragment.appendChild(row);
  });
  container.appendChild(fragment);
}

function getScenarios(route) {
  if (!route || route.method === "GET") {
    return [];
  }
  try {
    return JSON.parse(localStorage.getItem(scenarioKey(route)) || "[]");
  } catch {
    return [];
  }
}

function setScenarios(route, scenarios) {
  localStorage.setItem(scenarioKey(route), JSON.stringify(scenarios.slice(0, 12)));
}

function renderScenarioLibrary() {
  const route = getSelectedRoute();
  if (!route || route.method === "GET") {
    const empty = document.createElement("div");
    empty.className = "empty-state compact";
    empty.textContent = "GET routes do not need saved payload scenarios.";
    elements.scenarioList.replaceChildren(empty);
    return;
  }

  const scenarios = getScenarios(route);
  if (!scenarios.length) {
    const empty = document.createElement("div");
    empty.className = "empty-state compact";
    empty.textContent = "No saved scenarios yet. Save the current payload with a custom name.";
    elements.scenarioList.replaceChildren(empty);
    return;
  }

  const fragment = document.createDocumentFragment();
  scenarios.forEach((scenario) => {
    const row = document.createElement("div");
    row.className = "scenario-item";

    const text = document.createElement("div");
    text.className = "scenario-copy";
    const title = document.createElement("strong");
    title.textContent = scenario.name;
    const subtitle = document.createElement("span");
    subtitle.textContent = new Date(scenario.updated_at).toLocaleString();
    text.append(title, subtitle);

    const actions = document.createElement("div");
    actions.className = "scenario-actions";

    const load = document.createElement("button");
    load.type = "button";
    load.className = "ghost-button compact-button";
    load.textContent = "Load";
    load.addEventListener("click", () => {
      setEditorPayload(scenario.payload);
      saveWorkingPayload(route);
      elements.responseStatus.textContent = `Loaded scenario: ${scenario.name}`;
    });

    const remove = document.createElement("button");
    remove.type = "button";
    remove.className = "ghost-button compact-button";
    remove.textContent = "Delete";
    remove.addEventListener("click", () => {
      const nextScenarios = getScenarios(route).filter((entry) => entry.id !== scenario.id);
      setScenarios(route, nextScenarios);
      renderScenarioLibrary();
    });

    actions.append(load, remove);
    row.append(text, actions);
    fragment.appendChild(row);
  });
  elements.scenarioList.replaceChildren(fragment);
}

function collectNumericEntries(value, prefix = "", entries = []) {
  if (entries.length >= 18) {
    return entries;
  }
  if (typeof value === "number" && Number.isFinite(value)) {
    entries.push({ label: prefix || "value", value });
    return entries;
  }
  if (Array.isArray(value)) {
    if (value.every((item) => typeof item === "number" && Number.isFinite(item))) {
      entries.push({ label: prefix || "series", series: value.slice(0, 16) });
      return entries;
    }
    if (value.every((item) => item && typeof item === "object")) {
      const preferredKeys = ["score", "value", "probability", "risk", "estimate", "predicted_fps"];
      for (const key of preferredKeys) {
        if (value.every((item) => typeof item[key] === "number")) {
          entries.push({ label: `${prefix || "items"}.${key}`, series: value.slice(0, 16).map((item) => item[key]) });
          return entries;
        }
      }
    }
    value.slice(0, 4).forEach((item, index) => collectNumericEntries(item, `${prefix}[${index}]`, entries));
    return entries;
  }
  if (value && typeof value === "object") {
    Object.entries(value).slice(0, 10).forEach(([key, item]) => {
      const nextPrefix = prefix ? `${prefix}.${key}` : key;
      collectNumericEntries(item, nextPrefix, entries);
    });
  }
  return entries;
}

function createLineChart(values) {
  const width = 320;
  const height = 90;
  const pad = 10;
  const min = Math.min(...values);
  const max = Math.max(...values);
  const spread = max - min || 1;
  const points = values.map((value, index) => {
    const x = pad + index * ((width - pad * 2) / Math.max(1, values.length - 1));
    const y = height - pad - ((value - min) / spread) * (height - pad * 2);
    return `${x},${y}`;
  }).join(" ");
  return `
    <svg viewBox="0 0 ${width} ${height}" class="sparkline" preserveAspectRatio="none" aria-hidden="true">
      <polyline fill="none" stroke="currentColor" stroke-width="3" points="${points}"></polyline>
    </svg>
  `;
}

function renderResponseVisuals(json) {
  elements.responseVisuals.replaceChildren();
  if (!json || typeof json !== "object") {
    return;
  }

  const metrics = [];
  if (Array.isArray(json.methods_used)) {
    metrics.push({ title: "Methods Used", body: json.methods_used.join(", ") });
  }
  if (typeof json.project_demo === "string") {
    metrics.push({ title: "Project Demo", body: json.project_demo });
  }
  if (typeof json.scenario === "string") {
    metrics.push({ title: "Scenario", body: json.scenario });
  }

  const numericEntries = collectNumericEntries(json);
  const fragment = document.createDocumentFragment();

  metrics.forEach((metric) => {
    const card = document.createElement("div");
    card.className = "visual-card";
    const strong = document.createElement("strong");
    strong.textContent = metric.title;
    const span = document.createElement("span");
    span.textContent = metric.body;
    card.append(strong, span);
    fragment.appendChild(card);
  });

  numericEntries.slice(0, 8).forEach((entry) => {
    const card = document.createElement("div");
    card.className = "visual-card";
    const strong = document.createElement("strong");
    strong.textContent = entry.label;
    card.appendChild(strong);

    if (entry.series) {
      const wrapper = document.createElement("div");
      wrapper.className = "line-chart-wrap";
      wrapper.innerHTML = createLineChart(entry.series);
      const caption = document.createElement("span");
      caption.textContent = entry.series.map((value) => Number(value).toFixed(3)).join(", ");
      card.append(wrapper, caption);
    } else {
      const meter = document.createElement("div");
      meter.className = "meter";
      const fill = document.createElement("div");
      fill.className = "meter-fill";
      const normalized = Math.max(0, Math.min(100, Math.abs(entry.value) * 100));
      fill.style.width = `${Math.max(6, normalized)}%`;
      meter.appendChild(fill);
      const caption = document.createElement("span");
      caption.textContent = Number(entry.value).toFixed(4);
      card.append(meter, caption);
    }
    fragment.appendChild(card);
  });

  if (!fragment.childNodes.length) {
    return;
  }
  elements.responseVisuals.appendChild(fragment);
}

function summarizeDiff(a, b, path = "root", changes = []) {
  if (changes.length >= 12) {
    return changes;
  }
  if (typeof a !== typeof b) {
    changes.push(`${path}: type ${typeof a} -> ${typeof b}`);
    return changes;
  }
  if (a === null || b === null || typeof a !== "object") {
    if (a !== b) {
      changes.push(`${path}: ${String(a)} -> ${String(b)}`);
    }
    return changes;
  }
  if (Array.isArray(a) && Array.isArray(b)) {
    if (a.length !== b.length) {
      changes.push(`${path}: length ${a.length} -> ${b.length}`);
    }
    const count = Math.min(a.length, b.length, 4);
    for (let i = 0; i < count; i += 1) {
      summarizeDiff(a[i], b[i], `${path}[${i}]`, changes);
      if (changes.length >= 12) {
        break;
      }
    }
    return changes;
  }
  const keys = new Set([...Object.keys(a), ...Object.keys(b)]);
  Array.from(keys).slice(0, 8).forEach((key) => {
    if (!(key in a)) {
      changes.push(`${path}.${key}: added`);
      return;
    }
    if (!(key in b)) {
      changes.push(`${path}.${key}: removed`);
      return;
    }
    summarizeDiff(a[key], b[key], `${path}.${key}`, changes);
  });
  return changes;
}

function renderComparePanel() {
  const current = state.lastResponseEntry;
  const compare = getCompareEntry();

  if (!current) {
    elements.compareSummary.textContent = "Run an endpoint to populate the compare panel.";
    elements.compareLeft.textContent = "Current response will appear here.";
    elements.compareRight.textContent = "Comparison response will appear here.";
    return;
  }

  elements.compareLeft.textContent = prettyJson(current.response);

  if (!compare) {
    elements.compareSummary.textContent = "Pick a history item to compare against the current response.";
    elements.compareRight.textContent = "Comparison response will appear here.";
    return;
  }

  elements.compareRight.textContent = prettyJson(compare.response);
  const diffs = summarizeDiff(compare.response, current.response);
  elements.compareSummary.textContent = diffs.length
    ? diffs.join(" | ")
    : "No meaningful differences detected in the sampled keys.";
}

function renderHistory() {
  const route = getSelectedRoute();
  const history = getHistoryForRoute(route);
  if (!route) {
    return;
  }
  if (!history.length) {
    const empty = document.createElement("div");
    empty.className = "empty-state compact";
    empty.textContent = "No request history yet for this endpoint.";
    elements.historyList.replaceChildren(empty);
    renderComparePanel();
    return;
  }

  const fragment = document.createDocumentFragment();
  history.forEach((entry) => {
    const row = document.createElement("div");
    row.className = `history-item${state.compareEntryId === entry.id ? " active" : ""}`;

    const copy = document.createElement("div");
    copy.className = "history-copy";
    const title = document.createElement("strong");
    title.textContent = `${entry.status} · ${entry.duration_ms} ms`;
    const subtitle = document.createElement("span");
    subtitle.textContent = new Date(entry.timestamp).toLocaleString();
    copy.append(title, subtitle);

    const actions = document.createElement("div");
    actions.className = "scenario-actions";

    const payload = document.createElement("button");
    payload.type = "button";
    payload.className = "ghost-button compact-button";
    payload.textContent = "Load Payload";
    payload.addEventListener("click", () => {
      if (route.method === "POST") {
        setEditorPayload(entry.payload || "{}");
        saveWorkingPayload(route);
      }
    });

    const compare = document.createElement("button");
    compare.type = "button";
    compare.className = "ghost-button compact-button";
    compare.textContent = state.compareEntryId === entry.id ? "Selected" : "Compare";
    compare.addEventListener("click", () => {
      state.compareEntryId = state.compareEntryId === entry.id ? null : entry.id;
      renderHistory();
      renderComparePanel();
    });

    actions.append(payload, compare);
    row.append(copy, actions);
    fragment.appendChild(row);
  });
  elements.historyList.replaceChildren(fragment);
  renderComparePanel();
}

async function runSelectedRoute() {
  const route = getSelectedRoute();
  if (!route) {
    return;
  }

  let bodyText = "{}";
  if (route.method === "POST") {
    bodyText = elements.payloadEditor.value.trim() || "{}";
    try {
      JSON.parse(bodyText);
      saveWorkingPayload(route);
    } catch (error) {
      elements.responseStatus.textContent = "Invalid JSON";
      elements.responseView.textContent = String(error);
      elements.responseVisuals.replaceChildren();
      return;
    }
  }

  elements.responseStatus.textContent = "Running...";
  elements.responseTime.textContent = "";
  const start = performance.now();
  try {
    const response = await fetch(route.path, {
      method: route.method,
      headers: route.method === "POST" ? { "Content-Type": "application/json" } : undefined,
      body: route.method === "POST" ? bodyText : undefined,
    });
    const elapsed = Math.round(performance.now() - start);
    const json = await response.json();
    const entry = {
      id: `${Date.now()}-${Math.random().toString(16).slice(2, 8)}`,
      path: route.path,
      method: route.method,
      payload: route.method === "POST" ? bodyText : "",
      response: json,
      status: response.status,
      duration_ms: elapsed,
      timestamp: new Date().toISOString(),
    };
    addHistoryEntry(entry);
    state.lastResponseEntry = entry;
    elements.responseStatus.textContent = `${response.status} ${response.ok ? "OK" : "Error"}`;
    elements.responseTime.textContent = `${elapsed} ms`;
    elements.responseView.textContent = prettyJson(json);
    renderResponseVisuals(json);
    renderHistory();
  } catch (error) {
    elements.responseStatus.textContent = "Request failed";
    elements.responseTime.textContent = "";
    elements.responseView.textContent = String(error);
    elements.responseVisuals.replaceChildren();
  }
}

async function copyCurl() {
  const route = getSelectedRoute();
  if (!route) {
    return;
  }
  const base = window.location.origin;
  const payload = route.method === "POST" ? (elements.payloadEditor.value.trim() || "{}") : "";
  const curl = route.method === "POST"
    ? `curl -X POST ${base}${route.path} -H "Content-Type: application/json" -d '${payload.replace(/'/g, "'\\''")}'`
    : `curl ${base}${route.path}`;
  await navigator.clipboard.writeText(curl);
  elements.responseStatus.textContent = "cURL copied";
}

function useExamplePayload() {
  const route = getSelectedRoute();
  if (!route) {
    return;
  }
  setEditorPayload(getExamplePayloadText(route));
  saveWorkingPayload(route);
  elements.responseStatus.textContent = "Example payload loaded";
}

function resetPayload() {
  const route = getSelectedRoute();
  if (!route) {
    return;
  }
  localStorage.removeItem(payloadKey(route));
  setEditorPayload(getExamplePayloadText(route));
  elements.responseStatus.textContent = "Payload reset";
}

function saveScenario() {
  const route = getSelectedRoute();
  if (!route || route.method === "GET") {
    return;
  }
  const name = window.prompt("Scenario name");
  if (!name) {
    return;
  }
  try {
    JSON.parse(elements.payloadEditor.value.trim() || "{}");
  } catch (error) {
    elements.responseStatus.textContent = "Invalid JSON";
    elements.responseView.textContent = String(error);
    return;
  }
  const scenarios = getScenarios(route);
  scenarios.unshift({
    id: `${Date.now()}-${Math.random().toString(16).slice(2, 8)}`,
    name,
    payload: elements.payloadEditor.value,
    updated_at: new Date().toISOString(),
  });
  setScenarios(route, scenarios);
  saveWorkingPayload(route);
  renderScenarioLibrary();
  elements.responseStatus.textContent = `Scenario saved: ${name}`;
}

function exportScenarioPack() {
  const payload = {
    exported_at: new Date().toISOString(),
    scenarios: {},
  };
  Object.keys(localStorage)
    .filter((key) => key.startsWith(SCENARIO_NAMESPACE))
    .forEach((key) => {
      payload.scenarios[key.replace(SCENARIO_NAMESPACE, "")] = JSON.parse(localStorage.getItem(key) || "[]");
    });
  const blob = new Blob([prettyJson(payload)], { type: "application/json" });
  const url = URL.createObjectURL(blob);
  const link = document.createElement("a");
  link.href = url;
  link.download = "practical-ai-scenarios.json";
  link.click();
  URL.revokeObjectURL(url);
}

function importScenarioPack(event) {
  const file = event.target.files?.[0];
  if (!file) {
    return;
  }
  const reader = new FileReader();
  reader.onload = () => {
    try {
      const parsed = JSON.parse(String(reader.result));
      Object.entries(parsed.scenarios || {}).forEach(([path, scenarios]) => {
        localStorage.setItem(`${SCENARIO_NAMESPACE}${path}`, JSON.stringify(scenarios));
      });
      renderScenarioLibrary();
      elements.responseStatus.textContent = "Scenario pack imported";
    } catch (error) {
      elements.responseStatus.textContent = "Import failed";
      elements.responseView.textContent = String(error);
    }
  };
  reader.readAsText(file);
  event.target.value = "";
}

async function bootstrap() {
  const response = await fetch("/api/ui/catalog");
  state.catalog = await response.json();
  elements.routeCount.textContent = state.catalog.route_count;
  elements.methodCount.textContent = state.catalog.method_count;
  state.selectedPath = state.catalog.routes[0]?.path || null;
  renderRouteModes();
  renderCategories();
  renderDashboard();
  renderCoverage();
  renderRouteList();
}

elements.routeSearch.addEventListener("input", (event) => {
  state.search = event.target.value;
  renderDashboard();
  renderRouteList();
});

elements.runRoute.addEventListener("click", runSelectedRoute);
elements.resetPayload.addEventListener("click", resetPayload);
elements.useExample.addEventListener("click", useExamplePayload);
elements.copyCurl.addEventListener("click", copyCurl);
elements.saveScenario.addEventListener("click", saveScenario);
elements.exportScenarios.addEventListener("click", exportScenarioPack);
elements.importScenarios.addEventListener("click", () => elements.scenarioFile.click());
elements.scenarioFile.addEventListener("change", importScenarioPack);

bootstrap().catch((error) => {
  elements.responseStatus.textContent = "UI bootstrap failed";
  elements.responseView.textContent = String(error);
});
