const skillsList = document.getElementById("skills-list");
const skillDetail = document.getElementById("skill-detail");
const chatLog = document.getElementById("chat-log");
const thoughtLog = document.getElementById("thought-log");
const toolLog = document.getElementById("tool-log");
const skillHitLog = document.getElementById("skill-hit-log");
const automationResult = document.getElementById("automation-result");
const skillForm = document.getElementById("skill-form");
const remoteSkillForm = document.getElementById("remote-skill-form");
const chatForm = document.getElementById("chat-form");
const newChatButton = document.getElementById("new-chat");
const refreshSkillsButton = document.getElementById("refresh-skills");
let socket;
let currentSessionId = null;
let socketReadyResolve;
let socketReady = new Promise((resolve) => {
  socketReadyResolve = resolve;
});
let currentAssistantMessage = null;
let lastSkillHitKey = null;
let reconnectTimer = null;
let lastEventId = 0;

function setSocketReadyPromise() {
  socketReady = new Promise((resolve) => {
    socketReadyResolve = resolve;
  });
}

function appendChatMessage(role, text = "") {
  const wrapper = document.createElement("div");
  wrapper.className = `message message-${role}`;
  const label = document.createElement("span");
  label.className = "message-label";
  label.textContent = role === "assistant" ? "Assistant" : role === "user" ? "User" : "System";
  const body = document.createElement("div");
  body.textContent = text;
  wrapper.append(label, body);
  chatLog.appendChild(wrapper);
  chatLog.scrollTop = chatLog.scrollHeight;
  return body;
}

function appendTimelineEntry(target, text) {
  const entry = document.createElement("div");
  entry.className = "log-entry";
  entry.textContent = text;
  target.appendChild(entry);
  target.scrollTop = target.scrollHeight;
}

function appendSystemMessage(text) {
  appendChatMessage("system", text);
}

function resetSkillHitState() {
  lastSkillHitKey = null;
  skillHitLog.textContent = "当前未命中 Skill";
}

function resetAutomationResult() {
  automationResult.innerHTML = "";
  const empty = document.createElement("div");
  empty.className = "result-empty";
  empty.textContent = "命中自动化 skill 后，会在这里显示结构化执行结果，例如闲鱼样本或 Jenkins 构建队列信息。";
  automationResult.appendChild(empty);
}

function applyStreamEvent(payload) {
  if (payload.event_id && payload.event_id > lastEventId) {
    lastEventId = payload.event_id;
  }
  if (payload.type === "assistant_chunk") {
    if (!currentAssistantMessage) {
      currentAssistantMessage = appendChatMessage("assistant", "");
    }
    currentAssistantMessage.textContent += payload.payload;
  }
  if (payload.type === "message_completed") {
    currentAssistantMessage = null;
  }
  if (payload.type === "thought_step") {
    appendTimelineEntry(thoughtLog, payload.payload);
  }
  if (payload.type === "tool_status") {
    appendTimelineEntry(toolLog, payload.payload);
  }
  if (payload.type === "skill_hit") {
    showSkillHit(payload.payload);
  }
  if (payload.type === "xianyu_result") {
    renderXianyuResult(payload.payload);
  }
  if (payload.type === "jenkins_result") {
    renderJenkinsResult(payload.payload);
  }
  if (payload.type === "error") {
    appendSystemMessage(`请求失败: ${payload.payload}`);
  }
}

async function recoverSessionEvents() {
  if (!currentSessionId) {
    return;
  }
  const response = await fetch(`/api/chats/${currentSessionId}/events?after_event_id=${lastEventId}`);
  if (!response.ok) {
    appendSystemMessage("恢复聊天事件失败");
    return;
  }
  const events = await response.json();
  events.forEach((event) => applyStreamEvent(event));
}

function createStat(label, value) {
  const wrapper = document.createElement("div");
  wrapper.className = "result-stat";
  const labelNode = document.createElement("span");
  labelNode.className = "result-stat-label";
  labelNode.textContent = label;
  const valueNode = document.createElement("span");
  valueNode.className = "result-stat-value";
  valueNode.textContent = value;
  wrapper.append(labelNode, valueNode);
  return wrapper;
}

function renderXianyuResult(payload) {
  const snapshot = payload.snapshot || {};
  const listings = snapshot.listings || [];
  const compare = payload.compare || null;
  automationResult.innerHTML = "";

  const meta = document.createElement("div");
  meta.className = "result-meta";
  meta.append(
    createStat("查询词", payload.query || "-"),
    createStat("样本数", String(snapshot.sample_count ?? 0)),
    createStat("抓取来源", snapshot.source || "unknown"),
    createStat(
      "价格区间",
      snapshot.range ? `${snapshot.range.min} - ${snapshot.range.max}` : "-",
    ),
    createStat("中位数", snapshot.median != null ? String(snapshot.median) : "-"),
    createStat("快照路径", payload.snapshot_path || "-"),
  );
  automationResult.appendChild(meta);

  if (compare) {
    const compareSection = document.createElement("section");
    compareSection.className = "result-compare";
    const title = document.createElement("h3");
    title.className = "result-section-title";
    title.textContent = "快照对比";
    const list = document.createElement("ul");
    list.className = "result-compare-list";
    const sampleCount = compare.sample_count || {};
    const median = compare.median || {};
    const items = [
      `样本变化: ${sampleCount.previous ?? "-"} -> ${sampleCount.current ?? "-"} (delta=${sampleCount.delta ?? "-"})`,
      `中位数变化: ${median.previous ?? "-"} -> ${median.current ?? "-"} (delta=${median.delta ?? "-"})`,
      `对比文件: ${payload.compare_path || "-"}`,
    ];
    items.forEach((text) => {
      const item = document.createElement("li");
      item.textContent = text;
      list.appendChild(item);
    });
    compareSection.append(title, list);
    automationResult.appendChild(compareSection);
  }

  const notes = snapshot.notes || [];
  if (notes.length) {
    const notesSection = document.createElement("section");
    notesSection.className = "result-notes";
    const title = document.createElement("h3");
    title.className = "result-section-title";
    title.textContent = "补充说明";
    const list = document.createElement("ul");
    list.className = "result-note-list";
    notes.forEach((note) => {
      const item = document.createElement("li");
      item.textContent = note;
      list.appendChild(item);
    });
    notesSection.append(title, list);
    automationResult.appendChild(notesSection);
  }

  const listingSection = document.createElement("section");
  listingSection.className = "result-listings";
  const listingTitle = document.createElement("h3");
  listingTitle.className = "result-section-title";
  listingTitle.textContent = "真实样本";
  listingSection.appendChild(listingTitle);
  if (!listings.length) {
    const empty = document.createElement("div");
    empty.className = "result-empty";
    empty.textContent = "这次没有抓到可归一化的商品样本。若页面弹出登录，请扫码后重试。";
    listingSection.appendChild(empty);
  } else {
    const grid = document.createElement("div");
    grid.className = "listing-grid";
    listings.forEach((item) => {
      const card = document.createElement("article");
      card.className = "listing-card";
      const price = document.createElement("div");
      price.className = "listing-price";
      price.textContent = item.price_text || String(item.price || "-");
      const title = document.createElement("div");
      title.className = "listing-title";
      title.textContent = item.title || "未命名商品";
      const metaNode = document.createElement("div");
      metaNode.className = "listing-meta";
      metaNode.textContent = [item.location, item.shipping_text, item.seller].filter(Boolean).join(" | ") || "无补充字段";
      const link = document.createElement("a");
      link.className = "listing-link";
      link.href = item.url;
      link.target = "_blank";
      link.rel = "noreferrer noopener";
      link.textContent = "打开原始商品页";
      card.append(price, title, metaNode, link);
      grid.appendChild(card);
    });
    listingSection.appendChild(grid);
  }
  automationResult.appendChild(listingSection);
}

function renderJenkinsResult(payload) {
  automationResult.innerHTML = "";

  const meta = document.createElement("div");
  meta.className = "result-meta";
  meta.append(
    createStat("任务", payload.job_url || "-"),
    createStat("模式", payload.mode || "build"),
    createStat("触发", payload.triggered ? "成功" : "未触发"),
    createStat("HTTP", payload.status_code != null ? String(payload.status_code) : "-"),
    createStat("队列", payload.queue_location || "-"),
  );
  automationResult.appendChild(meta);

  const notesSection = document.createElement("section");
  notesSection.className = "result-notes";
  const title = document.createElement("h3");
  title.className = "result-section-title";
  title.textContent = "Jenkins 结果";
  const list = document.createElement("ul");
  list.className = "result-note-list";
  [
    `目标任务: ${payload.job_url || "-"}`,
    `构建端点: ${payload.build_url || "-"}`,
    `队列地址: ${payload.queue_location || "-"}`,
    payload.error ? `错误: ${payload.error}` : null,
  ]
    .filter(Boolean)
    .forEach((text) => {
      const item = document.createElement("li");
      item.textContent = text;
      list.appendChild(item);
    });
  notesSection.append(title, list);
  automationResult.appendChild(notesSection);
}

function showSkillHit(skill) {
  const hitKey = `${skill.scope}:${skill.slug}`;
  skillHitLog.textContent = `命中 Skill: ${skill.scope}/${skill.slug}`;
  if (lastSkillHitKey === hitKey) {
    return;
  }
  lastSkillHitKey = hitKey;
  appendTimelineEntry(thoughtLog, `命中 Skill: ${skill.scope}/${skill.slug}`);
  if (skill.path) {
    appendTimelineEntry(toolLog, `read_file -> ${skill.path}`);
  }
}

async function createSession(title = "New chat") {
  const response = await fetch("/api/chats", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ title }),
  });
  const session = await response.json();
  currentSessionId = session.session_id;
  return session;
}

async function refreshSkills() {
  const response = await fetch("/api/skills");
  const skills = await response.json();
  skillsList.innerHTML = skills
    .map(
      (skill) =>
        `<li data-scope="${skill.scope}" data-slug="${skill.slug}"><strong>${skill.slug}</strong> <span>${skill.scope}</span></li>`,
    )
    .join("");
  skillsList.querySelectorAll("li").forEach((item) => {
    item.addEventListener("click", async () => {
      const response = await fetch(`/api/skills/${item.dataset.scope}/${item.dataset.slug}`);
      const detail = await response.json();
      skillDetail.textContent = detail.content;
    });
  });
}

async function syncSkills() {
  const response = await fetch("/api/skills/refresh", { method: "POST" });
  if (!response.ok) {
    const payload = await response.json().catch(() => ({ detail: "刷新失败" }));
    throw new Error(payload.detail || "刷新失败");
  }
  await refreshSkills();
  appendSystemMessage("Skills 列表已刷新");
}

function connectSocket() {
  setSocketReadyPromise();
  socket = new WebSocket(`${location.protocol === "https:" ? "wss" : "ws"}://${location.host}/ws/chat`);
  socket.addEventListener("open", async () => {
    if (reconnectTimer) {
      clearTimeout(reconnectTimer);
      reconnectTimer = null;
    }
    socketReadyResolve();
    appendSystemMessage("WebSocket 已连接");
    await recoverSessionEvents();
  });
  socket.addEventListener("message", (event) => {
    const payload = JSON.parse(event.data);
    applyStreamEvent(payload);
  });
  socket.addEventListener("error", () => {
    appendSystemMessage("WebSocket 连接异常");
  });
  socket.addEventListener("close", () => {
    appendSystemMessage("WebSocket 已断开");
    reconnectTimer = window.setTimeout(() => {
      appendSystemMessage("正在重连 WebSocket...");
      connectSocket();
    }, 1500);
  });
}

skillForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  const slug = document.getElementById("skill-slug").value.trim();
  const content = document.getElementById("skill-content").value;
  await fetch("/api/skills/local", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ slug, content, enabled: true }),
  });
  skillForm.reset();
  await refreshSkills();
});

remoteSkillForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  const slug = document.getElementById("remote-skill-slug").value.trim();
  const source_url = document.getElementById("remote-skill-url").value.trim();
  await fetch("/api/skills/remote/import", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ slug, source_url, enabled: true }),
  });
  remoteSkillForm.reset();
  await refreshSkills();
});

refreshSkillsButton.addEventListener("click", async () => {
  try {
    await syncSkills();
  } catch (error) {
    appendSystemMessage(`刷新 Skills 失败: ${error.message}`);
  }
});

chatForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  const message = document.getElementById("chat-input").value.trim();
  if (!message) {
    return;
  }
  if (!currentSessionId) {
    await createSession();
  }
  await socketReady;
  resetSkillHitState();
  resetAutomationResult();
  appendChatMessage("user", message);
  socket.send(JSON.stringify({ message, session_id: currentSessionId }));
  document.getElementById("chat-input").value = "";
});

newChatButton.addEventListener("click", async () => {
  await createSession();
  chatLog.innerHTML = "";
  thoughtLog.innerHTML = "";
  toolLog.innerHTML = "";
  currentAssistantMessage = null;
  lastEventId = 0;
  resetSkillHitState();
  resetAutomationResult();
});

connectSocket();
refreshSkills();
createSession();
resetAutomationResult();
