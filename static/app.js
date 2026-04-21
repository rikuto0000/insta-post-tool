// ==========================================
// Insta投稿文ジェネレーター フロント
// - コピーボタン
// - トースト通知
// - 入力自動保存 (localStorage)
// - 送信時ローディング
// ==========================================

(() => {
  const STORAGE_KEY = "insta_gen_form_v1";

  // --- コピー処理 ---
  async function copyText(text) {
    try {
      if (navigator.clipboard && window.isSecureContext) {
        await navigator.clipboard.writeText(text);
        return true;
      }
    } catch (e) {}
    // fallback
    try {
      const ta = document.createElement("textarea");
      ta.value = text;
      ta.style.position = "fixed";
      ta.style.opacity = "0";
      document.body.appendChild(ta);
      ta.select();
      const ok = document.execCommand("copy");
      document.body.removeChild(ta);
      return ok;
    } catch (e) {
      return false;
    }
  }

  function showToast(msg) {
    const toast = document.getElementById("toast");
    if (!toast) return;
    toast.textContent = msg;
    toast.classList.add("show");
    setTimeout(() => toast.classList.remove("show"), 1600);
  }

  // --- コピーボタン紐付け ---
  document.addEventListener("click", async (ev) => {
    const btn = ev.target.closest("[data-copy-target]");
    if (!btn) return;
    const sel = btn.getAttribute("data-copy-target");
    const target = document.querySelector(sel);
    if (!target) return;

    const text = (target.textContent || target.value || "").trim();
    const ok = await copyText(text);

    if (ok) {
      btn.classList.add("copied");
      const original = btn.innerHTML;
      btn.innerHTML = "✅ コピーしました";
      showToast("コピーしました");
      setTimeout(() => {
        btn.classList.remove("copied");
        btn.innerHTML = original;
      }, 1400);
    } else {
      showToast("コピーに失敗しました");
    }
  });

  // --- フォーム自動保存 ---
  const form = document.getElementById("mainForm");
  if (form) {
    // 復元
    try {
      const saved = JSON.parse(localStorage.getItem(STORAGE_KEY) || "{}");
      for (const [name, value] of Object.entries(saved)) {
        const fields = form.querySelectorAll(`[name="${name}"]`);
        fields.forEach((f) => {
          if (f.type === "radio" || f.type === "checkbox") {
            if (f.value === value) f.checked = true;
          } else if (!f.value) {
            f.value = value;
          }
        });
      }
    } catch (e) {}

    // 保存
    form.addEventListener("input", () => {
      const data = new FormData(form);
      const obj = {};
      for (const [k, v] of data.entries()) obj[k] = v;
      try {
        localStorage.setItem(STORAGE_KEY, JSON.stringify(obj));
      } catch (e) {}
    });

    // 送信時ローディング
    form.addEventListener("submit", (ev) => {
      const btn = document.getElementById("submitBtn");
      if (!btn) return;
      btn.disabled = true;
      btn.innerHTML = "⏳ 投稿文を作成中...";
    });
  }
})();
