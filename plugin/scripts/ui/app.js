"use strict";
const $ = (id) => document.getElementById(id);
let token = location.hash.slice(1) || sessionStorage.getItem("router-token") || "";
if (token) sessionStorage.setItem("router-token", token);
history.replaceState(null, "", "/");
let loginState = null, loginTimer = null, lastStatus = null, lastOptions = null, currentNoticeKey = null;

const I18N = {
  en: {
    toggle: "简体中文",
    badge: "Local-only · macOS",
    tagline: "Subscription-first routing with API standby. Switch credentials while keeping one conversation group.",
    connecting: "Connecting…",
    refresh: "Refresh",
    s1_title: "1  Credential source",
    cc_desc: "Changes to accounts or official API keys in CC Switch sync automatically within ~5 seconds. Sign-ins and refreshes stay owned by CC Switch — no separate login needed here.",
    local_desc: "Authorize subscription accounts here. Each sign-in is refreshed independently by this router without copying Codex or CC Switch refresh tokens.",
    login_btn: "Sign in with ChatGPT subscription",
    open_login: "Open sign-in page",
    add_key_summary: "Add an official API standby key (usage-billed)",
    key_label_title: "Label",
    key_label_placeholder: "e.g. Work API",
    key_value_title: "API Key",
    save_local: "Save locally",
    key_privacy: "Keys stay strictly on this Mac and never appear in Codex chats or this page's status list.",
    s2_title: "2  Enable automatic routing",
    mode_label: "Routing policy",
    mode_plan_first: "Subscription first, API standby if unavailable",
    mode_api_only: "API only",
    model_label: "Default model",
    models_refresh: "Refresh model catalog",
    activate_desc: "In linked mode, CC Switch writes and restores the connection config. In standalone mode, RouteFuse backs up and writes it directly. Existing official threads are backed up and grouped under custom; active threads migrate automatically after closing. Restart Codex after first activation.",
    activate_btn: "Enable routing & unify history",
    s3_title: "3  Restore & disable",
    restore_desc: "Restore the pre-activation connection config and original official thread grouping. Conversation text and newly added messages are preserved; threads created while routing stay in the custom group.",
    restore_btn: "Restore original config",
    restore_caveat: "Encrypted reasoning state may not be portable across accounts or API projects. Once output has started, RouteFuse never replays the same request on another credential.",
    footer: "0.3.0-beta.7 · RouteFuse · Credentials and history stay on this Mac; model requests go only to providers you authorize.",
    status_active: "Automatic routing active",
    status_ready: "Service ready, waiting to enable",
    current_model: (m) => "Current model: " + (m || "Not set"),
    cc_connected: "Connected to CC Switch Companion",
    cc_stale: "CC Switch disconnected — stale credential leases withdrawn",
    cc_waiting: "Waiting for CC Switch Companion",
    acc_reauth: "Re-authenticate in CC Switch",
    acc_unavailable: "Unavailable — check account in CC Switch",
    acc_waiting: "Waiting for lease",
    acc_cooling: "Quota cooldown — waiting for reset",
    acc_linked: "Linked",
    acc_login: "Sign-in required",
    acc_disabled: "Disabled",
    acc_available: "Available",
    acc_added: "Added",
    key_cc: "CC Switch API standby",
    key_saved: "Saved",
    remove: "Remove",
    confirm_remove_key: "Remove this API key from the local router?",
    model_keep: (m) => "Keep current model (" + m + ")",
    model_choose: "Select a default model",
    model_note_missing: "The current model is not in the active catalog yet. Refresh the catalog or inspect your accounts. Your requested model is preserved during failover.",
    model_note_ok: "Sets the default model; you can change models freely in Codex. Credential and Plan/API failover always preserves the requested model.",
    history_default: "History is backed up and unified automatically on first activation.",
    history_summary: (m, p) => "History backed up. Migrated " + m + ", waiting for " + p + " active thread(s) to close.",
    notice_models_updated: "Model catalog updated. Restart Codex to load the refreshed list.",
    notice_key_saved: "API key saved locally.",
    notice_login_open: "Complete sign-in in the browser window; your account will appear here automatically.",
    notice_login_ok: "Sign-in complete.",
    notice_login_err: "Sign-in did not complete. Please retry.",
    notice_activated: "Routing configured. Restart Codex to use the unified custom history group. Active threads migrate after closing.",
    confirm_restore: "Restore the pre-activation config and original official thread grouping? New messages are preserved.",
    notice_restore_pending: "Config restored, but some threads are still active. Close them and run restore again.",
    notice_restore_done: "Original config restored. Restart Codex.",
    err_failed: "Operation failed",
  },
  zh: {
    toggle: "EN",
    badge: "本机运行 · macOS",
    tagline: "订阅优先，API 备用。切换账号，保留同一组对话。",
    connecting: "正在连接…",
    refresh: "刷新",
    s1_title: "1　账号来源",
    cc_desc: "在 CC Switch 联动版新增、删除账号或更换官方 API Key 后，这里约 5 秒自动同步。登录与刷新由 CC Switch 管理，无需在这里重新登录。",
    local_desc: "在这里重新授权订阅账号。每份登录由本路由独立刷新；不会复制 Codex 或 CC Switch 的登录令牌。",
    login_btn: "登录 ChatGPT 订阅账号",
    open_login: "打开登录页面",
    add_key_summary: "添加官方 API 备用 Key（按用量计费）",
    key_label_title: "名称",
    key_label_placeholder: "例如：工作 API",
    key_value_title: "API Key",
    save_local: "保存到本机",
    key_privacy: "Key 只保存在这台电脑，不会出现在 Codex 对话或此页面的状态列表中。",
    s2_title: "2　启用自动路由",
    mode_label: "路由策略",
    mode_plan_first: "订阅优先，全部不可用时使用 API",
    mode_api_only: "仅使用 API",
    model_label: "默认模型",
    models_refresh: "更新可选模型",
    activate_desc: "联动模式由 CC Switch 写入并恢复连接配置；独立模式由插件备份后写入。已有官方会话会备份后并入 custom 分组；活动会话等关闭后自动补迁。首次启用后重启 Codex。",
    activate_btn: "启用路由并统一历史",
    s3_title: "3　恢复与停用",
    restore_desc: "恢复接管前的连接配置和原官方会话分组。对话正文和启用后新增的消息保留；本路由期间新建的会话仍留在 custom 分组。",
    restore_btn: "恢复原配置",
    restore_caveat: "跨账号或跨 API 的加密推理上下文可能不兼容，统一历史不代表所有旧任务都能无损切换。已输出内容后，本路由不会从另一账号重放同一请求。",
    footer: "0.3.0-beta.7 · RouteFuse · 凭据和历史留在本机，模型请求发往你授权的服务。",
    status_active: "已启用自动路由",
    status_ready: "服务已就绪，等待启用",
    current_model: (m) => "当前模型：" + (m || "未设置"),
    cc_connected: "已连接 CC Switch 联动版",
    cc_stale: "CC Switch 连接已断开，已撤下过期的凭据缓存",
    cc_waiting: "等待 CC Switch 联动版启动",
    acc_reauth: "请在 CC Switch 重新认证",
    acc_unavailable: "暂不可用，请在 CC Switch 检查账号",
    acc_waiting: "等待凭据",
    acc_cooling: "额度冷却中，等待恢复",
    acc_linked: "已联动",
    acc_login: "需要重新登录",
    acc_disabled: "已停用",
    acc_available: "可用",
    acc_added: "已添加",
    key_cc: "CC Switch API 备用",
    key_saved: "已保存",
    remove: "移除",
    confirm_remove_key: "从本机路由移除此 Key？",
    model_keep: (m) => "沿用当前模型（" + m + "）",
    model_choose: "请选择默认模型",
    model_note_missing: "当前模型暂不在可用目录中，请更新模型列表或检查账号。用户可选择列表中的模型，账号切换时保持所选模型。",
    model_note_ok: "这里设置默认模型，之后可在 Codex 中自行选择。自动切换账号或 Plan/API 时保持请求中的模型。",
    history_default: "首次启用后自动备份并统一历史。",
    history_summary: (m, p) => "历史已备份。最近处理 " + m + " 条，等待活动会话关闭后补迁 " + p + " 条。",
    notice_models_updated: "模型目录已更新。已启用的 Codex 客户端重启后读取新列表。",
    notice_key_saved: "Key 已保存到本机。",
    notice_login_open: "请打开登录页面完成授权；完成后将自动显示账号。",
    notice_login_ok: "登录成功。",
    notice_login_err: "登录未完成，请重试。",
    notice_activated: "已配置。请重启 Codex，之后使用同一组 custom 历史。后台会在活动会话关闭后自动补迁。",
    confirm_restore: "恢复接管前配置，并按备份账本还原原官方会话分组？新消息保留。",
    notice_restore_pending: "配置已恢复；仍有活动会话，关闭后请再运行插件的恢复操作。",
    notice_restore_done: "已恢复原配置。请重启 Codex。",
    err_failed: "操作失败",
  },
};

function detectLang() {
  const saved = localStorage.getItem("routefuse-lang");
  if (saved === "en" || saved === "zh") return saved;
  return (navigator.language || "").toLowerCase().startsWith("zh") ? "zh" : "en";
}
let lang = detectLang();
function t(key) { return I18N[lang][key]; }
function applyStaticLang() {
  document.documentElement.lang = lang === "zh" ? "zh-CN" : "en";
  $("lang-toggle").textContent = t("toggle");
  for (const el of document.querySelectorAll("[data-i18n]")) {
    const key = el.getAttribute("data-i18n");
    if (typeof I18N[lang][key] === "string") el.textContent = I18N[lang][key];
  }
  $("key-label").placeholder = t("key_label_placeholder");
  if (currentNoticeKey) $("notice").textContent = t(currentNoticeKey);
  if (lastStatus && lastOptions) render(lastStatus, lastOptions);
}
function notice(message, key = null) { currentNoticeKey = key; $("notice").textContent = key ? t(key) : (message || ""); }
async function api(path, body) {
  const response = await fetch("/api/" + path, {method: body ? "POST" : "GET",
    headers: {"Authorization": "Bearer " + token, "Content-Type": "application/json"},
    ...(body ? {body: JSON.stringify(body)} : {})});
  const result = await response.json();
  if (!response.ok) throw new Error(result.error || t("err_failed"));
  return result;
}
function row(label, state, remove) {
  const item = document.createElement("div"), title = document.createElement("span");
  title.textContent = label; item.append(title);
  const right = document.createElement("span"); right.className = "state"; right.textContent = state || "";
  item.append(right);
  if (remove) { const button = document.createElement("button"); button.type = "button"; button.textContent = t("remove"); button.onclick = remove; item.append(button); }
  return item;
}
function render(status, options) {
  $("connection").textContent = status.active ? t("status_active") : t("status_ready");
  $("current").textContent = t("current_model")(status.model);
  $("mode").value = status.mode;
  const linked = status.credential_source === "cc-switch", cc = status.cc_switch || {};
  $("cc-source").hidden = !linked; $("local-source").hidden = linked;
  $("cc-connection").textContent = cc.connected ? t("cc_connected") : cc.stale ? t("cc_stale") : t("cc_waiting");
  $("accounts").replaceChildren(...(linked ? (cc.accounts || []).map((a) => {
    const engine = status.accounts.find((x) => x.email === a.label);
    const state = a.reauth_required ? t("acc_reauth") : a.error ? t("acc_unavailable") :
      !a.leased ? t("acc_waiting") : engine && engine.recovery_stage === "quota_blocked" ? t("acc_cooling") : t("acc_linked");
    return row(a.label, state);
  }) : status.accounts.map((a) => row(a.email || a.name,
    a.requires_sign_in ? t("acc_login") : a.disabled ? t("acc_disabled") :
      a.recovery_stage === "quota_blocked" ? t("acc_cooling") : a.status === "active" ? t("acc_available") : (a.status || t("acc_added"))))));
  $("keys").replaceChildren(...status.api_keys.map((k) => row(k.label, linked ? t("key_cc") : t("key_saved"), linked ? null : async () => {
    if (!confirm(t("confirm_remove_key"))) return;
    try { await api("key-remove", {id:k.id}); await refresh(); } catch(e) { notice(e.message); }
  })));
  const select = $("model"), prior = select.value;
  select.replaceChildren(new Option(status.model ? t("model_keep")(status.model) : t("model_choose"), ""),
    ...options.models.map((m) => new Option(m, m)));
  if (options.models.includes(prior)) select.value = prior;
  $("model-note").textContent = status.model && !options.models.includes(status.model) ?
    t("model_note_missing") : t("model_note_ok");
  const h = status.history || {};
  $("history").textContent = h.error || (h.backup ? t("history_summary")(h.migrated || 0, h.pending || 0) : t("history_default"));
}
async function refresh() {
  const status = await api("status");
  const options = await api("models");
  lastStatus = status; lastOptions = options;
  render(status, options);
}
async function action(button, task) {
  button.disabled = true; notice("");
  try { await task(); } catch(e) { notice(e.message); }
  finally { button.disabled = false; }
}
$("lang-toggle").onclick = () => {
  lang = lang === "en" ? "zh" : "en";
  localStorage.setItem("routefuse-lang", lang);
  applyStaticLang();
};
$("refresh").onclick = () => action($("refresh"), refresh);
$("models-refresh").onclick = () => action($("models-refresh"), async () => {
  const result = await api("models-refresh", {});
  if (!result.ok) throw new Error(result.error);
  notice("", "notice_models_updated");
  await refresh();
});
$("key-form").onsubmit = (event) => {
  event.preventDefault(); const button = event.submitter || $("key-form").querySelector("button");
  action(button, async () => {
    await api("key-add", {label:$("key-label").value, key:$("key-value").value});
    $("key-value").value = ""; $("key-label").value = ""; notice("", "notice_key_saved"); await refresh();
  });
};
$("login").onclick = () => action($("login"), async () => {
  const result = await api("login", {}); loginState = result.state;
  const link = $("login-link"); link.href = result.url; link.hidden = false;
  $("login-state").textContent = t("notice_login_open");
  window.open(result.url, "_blank", "noopener,noreferrer");
  if (loginTimer) clearInterval(loginTimer);
  let attempts = 0;
  loginTimer = setInterval(async () => {
    try {
      const state = await api("login-status", {state:loginState});
      if (state.status === "ok" || state.status === "error" || ++attempts > 150) {
        clearInterval(loginTimer); loginTimer = null;
        $("login-state").textContent = state.status === "ok" ? t("notice_login_ok") : t("notice_login_err");
        await refresh();
      }
    } catch(e) { clearInterval(loginTimer); loginTimer = null; notice(e.message); }
  }, 2000);
});
$("mode").onchange = () => action($("mode"), async () => { await api("mode", {mode:$("mode").value}); await refresh(); });
$("activate").onclick = () => action($("activate"), async () => {
  await api("activate", {model:$("model").value});
  notice("", "notice_activated");
  await refresh();
});
$("restore").onclick = () => action($("restore"), async () => {
  if (!confirm(t("confirm_restore"))) return;
  const result = await api("restore", {restore_history:true});
  notice("", result.history && result.history.pending ? "notice_restore_pending" : "notice_restore_done");
  await refresh();
});
applyStaticLang();
refresh().catch((e) => notice(e.message));
setInterval(() => refresh().catch(() => {}), 10000);
