const catalogEl = document.getElementById("catalog");
let catalog = JSON.parse(catalogEl.textContent || "{}");
let files = [];
let custody = null;
let pollTimer = null;

const $ = (id) => document.getElementById(id);

function t(key) {
  return catalog[key] || key;
}

function applyCatalog() {
  document.querySelectorAll("[data-i18n]").forEach((node) => {
    const key = node.getAttribute("data-i18n");
    if (key && catalog[key]) node.textContent = catalog[key];
  });
  document.querySelectorAll("[data-i18n-placeholder]").forEach((node) => {
    const key = node.getAttribute("data-i18n-placeholder");
    if (key && catalog[key]) node.setAttribute("placeholder", catalog[key]);
  });
}

async function bootstrap() {
  const response = await fetch("/api/bootstrap");
  const data = await response.json();
  const status = $("auth-status");
  const form = $("cred-form");
  if (data.demo) {
    status.textContent = t("auth_demo");
    status.className = "status ok";
    form.hidden = true;
    if (!$("target").value) $("target").value = data.demo_folder_id;
  } else if (data.credentials_present) {
    status.textContent = t("auth_ready");
    status.className = "status ok";
    form.hidden = false;
  } else {
    status.textContent = t("auth_missing");
    status.className = "status warn";
    form.hidden = false;
  }
}

function setProgress(snapshot) {
  const box = $("progress-box");
  box.hidden = false;
  const total = snapshot.total || 0;
  const current = snapshot.progress || 0;
  const pct = total > 0 ? Math.round((current / total) * 100) : snapshot.status === "completed" ? 100 : 8;
  $("progress-fill").style.width = `${pct}%`;
  $("progress-bar").setAttribute("aria-valuenow", String(pct));
  $("progress-label").textContent = `${pct}%`;
  $("progress-message").textContent = snapshot.message || t("idle");
}

function showError(message) {
  $("error-box").hidden = false;
  $("error-text").textContent = message;
}

function clearError() {
  $("error-box").hidden = true;
  $("error-text").textContent = "";
}

async function poll() {
  const response = await fetch("/api/status");
  const snapshot = await response.json();
  setProgress(snapshot);
  if (snapshot.status === "running") return;
  window.clearInterval(pollTimer);
  pollTimer = null;
  $("start-btn").disabled = false;
  $("start-btn").textContent = t("start");
  if (snapshot.status === "error") {
    showError(snapshot.error || snapshot.message || "Error");
    return;
  }
  if (snapshot.status === "completed") {
    await loadResults();
  }
}

async function loadResults() {
  const response = await fetch("/api/result");
  if (!response.ok) return;
  const data = await response.json();
  files = data.files || [];
  custody = data.custody || null;
  $("empty-results").hidden = true;
  $("results-body").hidden = false;
  $("export-bar").hidden = false;
  renderStats();
  fillFilters();
  renderInventory();
  renderTimeline();
  renderCustody();
}

function renderStats() {
  const folders = files.filter((item) => item.is_folder).length;
  const shared = files.filter((item) => item.shared).length;
  const trashed = files.filter((item) => item.trashed).length;
  $("stats").innerHTML = [
    [files.length - folders, t("stat_files")],
    [folders, t("stat_folders")],
    [shared, t("stat_shared")],
    [trashed, t("stat_trashed")],
  ]
    .map(([value, label]) => `<div class="stat"><b>${value}</b><span>${label}</span></div>`)
    .join("");
}

function fillFilters() {
  const types = [...new Set(files.map((item) => item.file_type).filter(Boolean))].sort();
  const owners = [...new Set(files.map((item) => item.owner_email).filter(Boolean))].sort();
  const typeSel = $("filter-type");
  const ownerSel = $("filter-owner");
  typeSel.innerHTML = `<option value="">${t("filter_all")}</option>` + types.map((item) => `<option>${escapeHtml(item)}</option>`).join("");
  ownerSel.innerHTML = `<option value="">${t("filter_all")}</option>` + owners.map((item) => `<option>${escapeHtml(item)}</option>`).join("");
}

function filteredFiles() {
  const q = $("search").value.trim().toLowerCase();
  const type = $("filter-type").value;
  const owner = $("filter-owner").value;
  return files.filter((item) => {
    const hay = [item.name, item.full_path, item.owner_email, item.md5_checksum, item.sha256_checksum]
      .join(" ")
      .toLowerCase();
    return (!q || hay.includes(q)) && (!type || item.file_type === type) && (!owner || item.owner_email === owner);
  });
}

function renderInventory() {
  const rows = filteredFiles();
  const body = $("inventory-body");
  if (!rows.length) {
    body.innerHTML = `<tr><td colspan="6">${escapeHtml(t("no_matches"))}</td></tr>`;
    return;
  }
  body.innerHTML = rows
    .map(
      (item) => `<tr tabindex="0" data-id="${escapeHtml(item.id)}">
        <td>${escapeHtml(item.name)}</td>
        <td>${escapeHtml(item.file_type)}</td>
        <td class="mono">${escapeHtml(item.created_time_utc || "—")}</td>
        <td class="mono">${escapeHtml(item.modified_time_utc || "—")}</td>
        <td>${escapeHtml(item.owner_name || item.owner_email || "—")}</td>
        <td>${escapeHtml(item.full_path)}</td>
      </tr>`
    )
    .join("");
}

function renderTimeline() {
  const events = [];
  files.forEach((item) => {
    (item.revisions || []).forEach((rev) => {
      events.push({
        when: rev.modified_time || "",
        label: rev.modified_time_utc || rev.modified_time || "",
        title: item.name,
        who: rev.last_modifying_user_email || rev.last_modifying_user_name || "",
        extra: rev.md5_checksum ? `MD5 ${rev.md5_checksum}` : "",
        id: item.id,
      });
    });
    if (!(item.revisions || []).length && item.modified_time) {
      events.push({
        when: item.modified_time,
        label: item.modified_time_utc || item.modified_time,
        title: item.name,
        who: item.last_modifier_email || item.last_modifier_name || "",
        extra: item.md5_checksum ? `MD5 ${item.md5_checksum}` : "",
        id: item.id,
      });
    }
  });
  events.sort((a, b) => (a.when < b.when ? 1 : -1));
  $("timeline").innerHTML = events
    .map(
      (event) => `<li>
        <time>${escapeHtml(event.label)}</time>
        <strong>${escapeHtml(event.title)}</strong>
        <div>${escapeHtml(event.who)} ${escapeHtml(event.extra)}</div>
      </li>`
    )
    .join("");
}

function renderCustody() {
  if (!custody) return;
  const rows = [
    [t("custody_tool"), `${custody.tool} ${custody.version}`],
    [t("custody_examiner"), custody.examiner],
    [t("custody_when"), `${custody.extracted_at_utc} (${custody.timezone})`],
    [t("custody_access"), `${custody.access_mode} · ${(custody.scopes || []).join(", ")}`],
    [t("custody_hash"), custody.forensic_integrity_hash_sha256],
  ];
  $("custody").innerHTML = rows
    .map(([key, value], index) => {
      const cls = index === rows.length - 1 ? "hash" : "";
      return `<dt>${escapeHtml(key)}</dt><dd class="${cls}">${escapeHtml(value || "")}</dd>`;
    })
    .join("");
}

function escapeHtml(value) {
  return String(value ?? "")
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;");
}

async function openDetail(fileId) {
  const response = await fetch(`/api/files/${encodeURIComponent(fileId)}`);
  if (!response.ok) return;
  const item = await response.json();
  const revisions = (item.revisions || [])
    .map(
      (rev) =>
        `<li><time>${escapeHtml(rev.modified_time_utc || "")}</time>${escapeHtml(
          rev.last_modifying_user_email || ""
        )} · ${escapeHtml(rev.id)}</li>`
    )
    .join("");
  const permissions = (item.permissions || [])
    .map(
      (perm) =>
        `<li>${escapeHtml(perm.role)} · ${escapeHtml(perm.type)} · ${escapeHtml(
          perm.email || perm.display_name || perm.domain || ""
        )}</li>`
    )
    .join("");
  $("detail-body").innerHTML = `
    <p><strong>${escapeHtml(item.name)}</strong></p>
    <p class="mono">${escapeHtml(item.id)}</p>
    <p>${escapeHtml(item.full_path)}</p>
    <p>${escapeHtml(item.created_time_utc || "")} → ${escapeHtml(item.modified_time_utc || "")}</p>
    <p>MD5 ${escapeHtml(item.md5_checksum || "—")}<br>SHA-256 ${escapeHtml(item.sha256_checksum || "—")}</p>
    <h3>${escapeHtml(t("permissions"))}</h3>
    <ul>${permissions || "<li>—</li>"}</ul>
    <h3>${escapeHtml(t("revisions"))}</h3>
    <ol class="timeline">${revisions || "<li>—</li>"}</ol>
  `;
  $("detail").hidden = false;
  $("drawer-backdrop").hidden = false;
}

function closeDetail() {
  $("detail").hidden = true;
  $("drawer-backdrop").hidden = true;
}

$("extract-form").addEventListener("submit", async (event) => {
  event.preventDefault();
  clearError();
  $("start-btn").disabled = true;
  $("start-btn").textContent = t("starting");
  const payload = {
    target: $("target").value.trim() || null,
    output_name: $("output-name").value.trim() || "forensic_metadata",
    include_trashed: $("include-trashed").checked,
    include_revisions: $("include-revisions").checked,
  };
  const response = await fetch("/api/extract", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  if (!response.ok) {
    const err = await response.json().catch(() => ({ detail: "Request failed" }));
    showError(err.detail || "Request failed");
    $("start-btn").disabled = false;
    $("start-btn").textContent = t("start");
    return;
  }
  $("progress-box").hidden = false;
  pollTimer = window.setInterval(poll, 400);
  poll();
});

$("cred-form").addEventListener("submit", async (event) => {
  event.preventDefault();
  const file = $("cred-file").files[0];
  if (!file) return;
  const body = new FormData();
  body.append("file", file);
  const response = await fetch("/api/credentials", { method: "POST", body });
  const data = await response.json().catch(() => ({}));
  if (!response.ok) {
    showError(data.detail || "Upload failed");
    return;
  }
  await bootstrap();
});

$("search").addEventListener("input", renderInventory);
$("filter-type").addEventListener("change", renderInventory);
$("filter-owner").addEventListener("change", renderInventory);
$("inventory-body").addEventListener("click", (event) => {
  const row = event.target.closest("tr[data-id]");
  if (row) openDetail(row.getAttribute("data-id"));
});
$("inventory-body").addEventListener("keydown", (event) => {
  if (event.key !== "Enter" && event.key !== " ") return;
  const row = event.target.closest("tr[data-id]");
  if (row) {
    event.preventDefault();
    openDetail(row.getAttribute("data-id"));
  }
});
$("detail-close").addEventListener("click", closeDetail);
$("drawer-backdrop").addEventListener("click", closeDetail);

document.querySelectorAll(".tab").forEach((tab) => {
  tab.addEventListener("click", () => {
    document.querySelectorAll(".tab").forEach((node) => {
      node.classList.toggle("active", node === tab);
      node.setAttribute("aria-selected", node === tab ? "true" : "false");
    });
    ["inventory", "timeline", "custody"].forEach((name) => {
      $(`tab-${name}`).hidden = tab.dataset.tab !== name;
    });
  });
});

$("lang-select").addEventListener("change", async (event) => {
  const lang = event.target.value;
  const response = await fetch(`/api/i18n/${encodeURIComponent(lang)}`);
  catalog = await response.json();
  document.documentElement.lang = lang;
  applyCatalog();
  await bootstrap();
  if (files.length) {
    renderStats();
    fillFilters();
    renderInventory();
    renderCustody();
  }
});

bootstrap();
