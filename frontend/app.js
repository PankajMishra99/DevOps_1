const $ = (id) => document.getElementById(id);
let refreshTimer;

async function getJson(path) {
  const response = await fetch(path, { headers: { Accept: "application/json" } });
  const data = await response.json();
  if (!response.ok) throw new Error(data.detail || `Request failed (${response.status})`);
  return data;
}

function formatBytes(bytes) {
  if (!Number.isFinite(bytes)) return "—";
  const units = ["B", "KB", "MB", "GB", "TB"];
  let value = bytes;
  let unit = 0;
  while (value >= 1024 && unit < units.length - 1) {
    value /= 1024;
    unit += 1;
  }
  return `${value.toFixed(unit === 0 ? 0 : 1)} ${units[unit]}`;
}

function formatUptime(seconds) {
  const total = Math.max(0, Math.floor(seconds));
  const days = Math.floor(total / 86400);
  const hours = Math.floor((total % 86400) / 3600);
  const minutes = Math.floor((total % 3600) / 60);
  return days ? `${days}d ${hours}h ${minutes}m` : `${hours}h ${minutes}m`;
}

function setMetric(id, meterId, value) {
  const safeValue = Math.min(100, Math.max(0, Number(value) || 0));
  $(id).textContent = safeValue.toFixed(1);
  $(meterId).style.width = `${safeValue}%`;
}

function renderOverview(data) {
  setMetric("cpu-value", "cpu-meter", data.cpu.usage_percent);
  setMetric("memory-value", "memory-meter", data.memory.usage_percent);
  setMetric("disk-value", "disk-meter", data.disk.usage_percent);
  $("cpu-cores").textContent = `${data.cpu.logical_cores ?? "—"} logical cores`;
  $("memory-detail").textContent = `${formatBytes(data.memory.used_bytes)} / ${formatBytes(data.memory.total_bytes)}`;
  $("disk-detail").textContent = `${formatBytes(data.disk.used_bytes)} / ${formatBytes(data.disk.total_bytes)}`;
  $("disk-path").textContent = data.disk.path;
  $("uptime-value").textContent = formatUptime(data.system_uptime_seconds);
  $("application-status").innerHTML = `<i class="health-light"></i> Application ${escapeHtml(data.application_status)}`;
  $("service-health").textContent = data.api_status === "healthy" ? "Healthy and responding" : data.api_status;
  $("api-status").innerHTML = `<i></i> API ${escapeHtml(data.api_status)}`;
  $("api-status").classList.remove("status-chip-error");
  $("last-updated").textContent = new Date(data.recorded_at).toLocaleTimeString();
  $("error-banner").hidden = true;
}

function renderHistory(records) {
  $("history-count").textContent = `${records.length} snapshots`;
  $("history-body").innerHTML = records.length
    ? records.map((item) => `<tr>
      <td>${escapeHtml(new Date(item.recorded_at).toLocaleString())}</td>
      <td>${Number(item.cpu_percent).toFixed(1)}%</td>
      <td>${Number(item.memory_percent).toFixed(1)}%</td>
      <td>${Number(item.disk_percent).toFixed(1)}%</td>
      <td><span class="health-light"></span> ${escapeHtml(item.application_status)}</td>
    </tr>`).join("")
    : '<tr><td colspan="5" class="empty">No saved snapshots yet.</td></tr>';
}

function renderLogs(items) {
  $("logs-body").innerHTML = items.length
    ? items.map((item) => `<tr>
      <td>${escapeHtml(new Date(item.timestamp).toLocaleTimeString())}</td>
      <td><span class="log-level ${escapeHtml(item.level)}">${escapeHtml(item.level)}</span></td>
      <td>${escapeHtml(item.logger)}</td>
      <td class="log-message" title="${escapeHtml(item.message)}">${escapeHtml(item.message)}</td>
    </tr>`).join("")
    : '<tr><td colspan="4" class="empty">No application events recorded yet.</td></tr>';
}

function escapeHtml(value) {
  return String(value).replace(/[&<>"']/g, (character) => ({
    "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;",
  })[character]);
}

async function refreshDashboard() {
  $("refresh-button").disabled = true;
  try {
    const overview = await getJson("/api/system/overview");
    renderOverview(overview);
    const [history, logs] = await Promise.all([
      getJson("/api/system/history?limit=12"),
      getJson("/api/logs?limit=20"),
    ]);
    renderHistory(history);
    renderLogs(logs.items);
  } catch (error) {
    $("api-status").classList.add("status-chip-error");
    $("api-status").innerHTML = "<i></i> API unavailable";
    $("service-health").textContent = "Could not reach API";
    $("error-banner").textContent = `Could not refresh system data: ${error.message}`;
    $("error-banner").hidden = false;
  } finally {
    $("refresh-button").disabled = false;
  }
}

$("refresh-button").addEventListener("click", refreshDashboard);
refreshDashboard();
refreshTimer = window.setInterval(refreshDashboard, 15000);
window.addEventListener("beforeunload", () => window.clearInterval(refreshTimer));
