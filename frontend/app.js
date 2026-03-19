const base = window.APP_CONFIG?.API_URL || "https://fb-content-studio-backend.onrender.com";

function handleFetchError(err) {
  console.error('Fetch error:', err);
  if (err.message.includes('Failed to fetch')) {
    return 'Không thể kết nối đến backend. Vui lòng kiểm tra: \n' +
           '1. Backend đã được deploy thành công\n' +
           '2. URL đúng: ' + base + '\n' +
           '3. CORS đã được cấu hình trên backend';
  }
  return err.message;
}

function $(id) {
  return document.getElementById(id);
}

function setStatus(message, tone = "success") {
  const el = $("status");
  el.textContent = message;
  el.classList.remove("loading", "success", "error");
  el.classList.add(tone);
}

function isoLocalNowPlusMinutes(minutes) {
  const d = new Date(Date.now() + minutes * 60 * 1000);
  const pad = (n) => String(n).padStart(2, "0");
  return `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())}T${pad(
    d.getHours()
  )}:${pad(d.getMinutes())}`;
}

function safeText(v) {
  if (v === null || v === undefined) return "";
  if (typeof v === "string") return v;
  if (typeof v === "number" || typeof v === "boolean") return String(v);
  if (typeof v === "object") {
    // Common AI response shapes
    if (typeof v.content === "string") return v.content;
    if (typeof v.text === "string") return v.text;
    try {
      return JSON.stringify(v);
    } catch {
      return String(v);
    }
  }
  return String(v);
}

function parseImageResults(results) {
  if (!Array.isArray(results)) return [];
  return results
    .map((r) => ({
      id: r.id,
      image: r.image,
      url: r.url,
      author: r.author,
    }))
    .filter((r) => r.image);
}

function hostFromUrl(url) {
  try {
    return new URL(url).host;
  } catch {
    return "";
  }
}

async function apiFetch(path, { method = "GET", body } = {}) {
  // const base = safeText($("api-base")?.value || "").trim() || "https://fb-content-studio-backend.onrender.com";
  const base = "https://fb-content-studio-backend.onrender.com";
  
  console.log('Calling API to:', base + path); // Thêm log để debug
  
  const url = `${base}${path}`;

  const headers = {};
  let payload = undefined;
  if (body !== undefined) {
    headers["Content-Type"] = "application/json";
    payload = JSON.stringify(body);
  }

  const res = await fetch(url, { method, headers, body: payload });
  const text = await res.text();
  let json = null;
  try {
    json = text ? JSON.parse(text) : null;
  } catch {
    // ignore
  }
  if (!res.ok) {
    const msg = json?.message || json?.detail || text || `HTTP ${res.status}`;
    throw new Error(msg);
  }
  return json;
}

function clearNode(node) {
  while (node.firstChild) node.removeChild(node.firstChild);
}

function renderEmpty(node, message) {
  node.classList.add("empty-state");
  node.textContent = message;
}

function renderImages(images) {
  const grid = $("image-grid");
  const note = $("selected-image-note");
  clearNode(grid);
  grid.classList.remove("empty-state");

  if (!images.length) {
    renderEmpty(grid, "Không tìm thấy ảnh. Thử từ khoá khác hoặc đổi provider.");
    note.textContent = "Chưa chọn ảnh.";
    note.classList.remove("has-selection");
    return;
  }

  let selected = null;

  images.forEach((img) => {
    const tpl = $("image-card-template");
    const node = tpl.content.firstElementChild.cloneNode(true);

    const imageEl = node.querySelector("img");
    const titleEl = node.querySelector("h4");
    const authorEl = node.querySelector("p");
    const linkEl = node.querySelector("a");

    imageEl.src = img.image;
    imageEl.alt = img.author ? `Photo by ${img.author}` : "Photo";
    // "Tên ảnh" thực tế không có trong API hiện tại; Unsplash thường trả "id".
    // Hiển thị thân thiện hơn: tác giả + nguồn + id nhỏ ở dòng phụ.
    titleEl.textContent = img.author ? img.author : "Ảnh gợi ý";
    const src = hostFromUrl(img.url || img.image);
    const parts = [];
    if (src) parts.push(`Nguồn: ${src}`);
    if (img.id) parts.push(`ID: ${img.id}`);
    authorEl.textContent = parts.join(" · ") || "—";
    linkEl.href = img.url || img.image;

    node.addEventListener("click", () => {
      // de-select old
      grid.querySelectorAll(".image-card.selected").forEach((c) => c.classList.remove("selected"));
      node.classList.add("selected");
      selected = img;
      note.textContent = `Đã chọn ảnh (${img.author || "unknown"}). Ảnh này sẽ dùng để xem trước.`;
      note.classList.add("has-selection");
      grid.dataset.selectedImage = img.image;
    });

    grid.appendChild(node);
  });

  // auto-select first image for better UX
  if (!selected && images.length) {
    grid.firstElementChild?.click();
  }
}

function renderContents(contents, { topic, description, model }) {
  const list = $("content-list");
  clearNode(list);
  list.classList.remove("empty-state");

  if (!Array.isArray(contents) || contents.length === 0) {
    renderEmpty(list, "Chưa có caption. Hãy tạo nội dung trước.");
    return;
  }

  contents.forEach((c, idx) => {
    const tpl = $("content-card-template");
    const node = tpl.content.firstElementChild.cloneNode(true);
    node.dataset.index = String(idx);

    const head = node.querySelector("h4");
    const btnCopy = node.querySelector("button");
    const textarea = node.querySelector("textarea");

    head.textContent = `Caption #${idx + 1}`;
    textarea.value = safeText(c);

    btnCopy.addEventListener("click", async () => {
      await navigator.clipboard.writeText(textarea.value);
      setStatus(`Đã copy caption #${idx + 1}.`, "success");
    });

    // schedule controls per caption
    const actions = document.createElement("div");
    actions.className = "content-actions";

    const scheduleWrap = document.createElement("div");
    scheduleWrap.className = "schedule-controls";

    const scheduleInput = document.createElement("input");
    scheduleInput.type = "datetime-local";
    scheduleInput.className = "schedule-input";
    scheduleInput.value = isoLocalNowPlusMinutes(10);

    const scheduleBtn = document.createElement("button");
    scheduleBtn.type = "button";
    scheduleBtn.className = "secondary-btn";
    scheduleBtn.textContent = "Hẹn giờ (FB)";

    scheduleBtn.addEventListener("click", async () => {
      const scheduledTime = scheduleInput.value;
      if (!scheduledTime) {
        setStatus("Vui lòng chọn thời gian.", "error");
        return;
      }

      // basic future validation (client-side)
      const dt = new Date(scheduledTime);
      if (Number.isNaN(dt.getTime())) {
        setStatus("Thời gian không hợp lệ.", "error");
        return;
      }
      if (dt.getTime() <= Date.now()) {
        setStatus("Scheduled time must be in the future.", "error");
        return;
      }

      scheduleBtn.disabled = true;
      scheduleBtn.textContent = "Đang hẹn…";
      try {
        const selectedImage = $("image-grid")?.dataset?.selectedImage || null;
        const res = await apiFetch("/schedule/fb-post", {
          method: "POST",
          body: {
            message: textarea.value,
            image_url: selectedImage,
            scheduled_time: scheduledTime,
          },
        });

        addScheduleItem({
          ok: res?.status === "ok",
          title: `Hẹn đăng Facebook: ${topic}`,
          time: scheduledTime,
          meta: selectedImage ? "Kèm ảnh" : "Text-only",
          raw: res,
          id: res?.id,
        });

        setStatus(`Đã hẹn giờ đăng Facebook thành công (${scheduledTime}).`, "success");
      } catch (err) {
        addScheduleItem({
          ok: false,
          title: `Hẹn đăng Facebook thất bại: ${topic}`,
          time: scheduledTime,
          meta: safeText(err?.message || err),
          raw: null,
        });
        setStatus(safeText(err?.message || err), "error");
      } finally {
        scheduleBtn.disabled = false;
        scheduleBtn.textContent = "Hẹn giờ (FB)";
      }
    });

    const postNowBtn = document.createElement("button");
    postNowBtn.type = "button";
    postNowBtn.className = "secondary-btn";
    postNowBtn.textContent = "Đăng ngay (FB)";

    postNowBtn.addEventListener("click", async () => {
      const selectedImage = $("image-grid")?.dataset?.selectedImage || null;
      postNowBtn.disabled = true;
      postNowBtn.textContent = "Đang đăng…";
      try {
        const res = await postToFacebookNow({ message: textarea.value, image_url: selectedImage });
        const postId = res?.data?.id || res?.id || "";
        setStatus(`Đã đăng Facebook thành công${postId ? ` (Post ID: ${postId})` : ""}.`, "success");
        addScheduleItem({
          ok: true,
          title: `Đã đăng Facebook: ${topic}`,
          time: new Date().toISOString(),
          meta: selectedImage ? "Kèm ảnh" : "Text-only",
          raw: res,
          id: postId || "",
        });
      } catch (err) {
        setStatus(safeText(err?.message || err), "error");
        addScheduleItem({
          ok: false,
          title: `Đăng Facebook thất bại: ${topic}`,
          time: new Date().toISOString(),
          meta: safeText(err?.message || err),
          raw: null,
        });
      } finally {
        postNowBtn.disabled = false;
        postNowBtn.textContent = "Đăng ngay (FB)";
      }
    });

    const previewBtn = document.createElement("button");
    previewBtn.type = "button";
    previewBtn.className = "secondary-btn";
    previewBtn.textContent = "Xem trước";

    previewBtn.addEventListener("click", () => {
      openPreview({
        caption: textarea.value,
      });
    });

    scheduleWrap.appendChild(scheduleInput);
    scheduleWrap.appendChild(scheduleBtn);
    actions.appendChild(previewBtn);
    actions.appendChild(postNowBtn);
    actions.appendChild(scheduleWrap);
    node.appendChild(actions);

    list.appendChild(node);
  });
}

function addScheduleItem({ ok, title, time, meta, raw, id }) {
  const list = $("schedule-list");
  if (list.classList.contains("empty-state")) {
    clearNode(list);
    list.classList.remove("empty-state");
  }

  const item = document.createElement("div");
  item.className = `schedule-item ${ok ? "" : "failed"}`.trim();
  if (id) {
    item.dataset.jobId = id;
  }

  const left = document.createElement("div");
  const t = document.createElement("div");
  t.className = "schedule-item-title";
  t.textContent = title;

  const m = document.createElement("div");
  m.className = "schedule-item-meta";
  m.textContent = `${time} · ${meta}`;

  left.appendChild(t);
  left.appendChild(m);

  const actions = document.createElement("div");
  actions.className = "schedule-item-actions";

  const btnView = document.createElement("button");
  btnView.type = "button";
  btnView.className = "secondary-btn small-btn";
  btnView.textContent = "Chi tiết";
  btnView.addEventListener("click", () => {
    alert(JSON.stringify(raw ?? { error: meta }, null, 2));
  });

  actions.appendChild(btnView);
  if (id) {
    const btnCancel = document.createElement("button");
    btnCancel.type = "button";
    btnCancel.className = "secondary-btn small-btn";
    btnCancel.textContent = "Hủy";

    btnCancel.addEventListener("click", async () => {
      btnCancel.disabled = true;
      try {
        const res = await apiFetch(`/schedule/cancel/${encodeURIComponent(id)}`, {
          method: "POST",
        });
        if (res?.status === "ok") {
          item.classList.add("failed");
          m.textContent = `${m.textContent} · ĐÃ HỦY`;
          setStatus("Đã hủy lịch hẹn.", "success");
        } else {
          setStatus("Không tìm thấy lịch hẹn để hủy.", "error");
        }
      } catch (err) {
        setStatus(safeText(err?.message || err), "error");
      } finally {
        btnCancel.disabled = false;
      }
    });

    actions.appendChild(btnCancel);
  }
  item.appendChild(left);
  item.appendChild(actions);

  list.prepend(item);
}

function openPreview({ caption }) {
  const overlay = $("preview-overlay");
  const imgEl = $("preview-image");
  const timeEl = $("preview-time");
  const captionEl = $("preview-caption");

  const selected = $("image-grid")?.dataset?.selectedImage;
  imgEl.src = selected || "";
  imgEl.alt = selected ? "Ảnh đã chọn" : "Chưa chọn ảnh";
  timeEl.textContent = "—";
  captionEl.textContent = caption || "";

  overlay.classList.add("open");
}

function closePreview() {
  $("preview-overlay").classList.remove("open");
}

async function postToFacebookNow({ message, image_url }) {
  // Backend: main.py includes fb_router with prefix "/PostFB"
  return apiFetch("/PostFB/post-fb", {
    method: "POST",
    body: { message, image_url: image_url || null },
  });
}

async function checkServer() {
  const el = $("server-config");
  try {
    const json = await apiFetch("/", { method: "GET" });
    el.textContent = `OK: ${safeText(json?.message || "Backend đang chạy")}`;
    el.classList.add("server-config");
  } catch (e) {
    el.textContent = `Không kết nối được backend. Hãy chạy server ở ${base}`;
  }
}

document.addEventListener("DOMContentLoaded", () => {
  const form = $("generator-form");

  $("refresh-images")?.addEventListener("click", async () => {
    const topic = safeText($("topic").value).trim();
    const description = safeText($("description").value).trim();
    const provider = safeText($("provider").value).trim() || "unsplash";
    const perPage = Number($("per_page").value || 5);

    if (!topic || !description) {
      setStatus("Vui lòng nhập Topic và Mô tả trước khi tìm ảnh.", "error");
      return;
    }

    setStatus("Đang tìm ảnh lại…", "loading");
    try {
      const imageRes = await apiFetch("/images/search-images", {
        method: "POST",
        body: { topic, description, provider, per_page: perPage },
      });
      renderImages(parseImageResults(imageRes?.results));
      setStatus("Đã cập nhật ảnh gợi ý.", "success");
    } catch (err) {
      setStatus(safeText(err?.message || err), "error");
    }
  });

  $("preview-close")?.addEventListener("click", closePreview);
  $("preview-overlay")?.addEventListener("click", (e) => {
    if (e.target === $("preview-overlay")) closePreview();
  });

  $("copy-all")?.addEventListener("click", async () => {
    const texts = Array.from(document.querySelectorAll(".content-card textarea")).map((t) => t.value);
    if (!texts.length) return;
    await navigator.clipboard.writeText(texts.join("\n\n---\n\n"));
    setStatus("Đã copy tất cả captions.", "success");
  });

  form.addEventListener("submit", async (e) => {
    e.preventDefault();

    const topic = safeText($("topic").value).trim();
    const description = safeText($("description").value).trim();
    const model = safeText($("model").value).trim() || "simple";
    const count = Number($("count").value || 1);
    const provider = safeText($("provider").value).trim() || "unsplash";
    const perPage = Number($("per_page").value || 5);

    if (!topic || !description) {
      setStatus("Vui lòng nhập Topic và Mô tả.", "error");
      return;
    }

    setStatus("Đang tạo nội dung và tìm ảnh…", "loading");

    try {
      const [contentRes, imageRes] = await Promise.all([
        apiFetch("/content/", {
          method: "POST",
          body: { topic, description, model, count },
        }),
        apiFetch("/images/search-images", {
          method: "POST",
          body: { topic, description, provider, per_page: perPage },
        }),
      ]);

      renderContents(contentRes?.contents || [], { topic, description, model });
      renderImages(parseImageResults(imageRes?.results));

      setStatus("Xong. Bạn có thể chọn ảnh, chỉnh caption và hẹn giờ.", "success");
    } catch (err) {
      renderEmpty($("content-list"), "Không tạo được caption.");
      renderEmpty($("image-grid"), "Không tải được ảnh.");
      setStatus(handleFetchError(err), "error");
    }
  });

  checkServer();
});