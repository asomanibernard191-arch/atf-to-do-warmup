const DRAFT_INPUTS = "#new-list-title, #new-item-title";

export function renderPage({ url, html }, submitted) {
  const next = new DOMParser().parseFromString(html, "text/html");

  // An expired session redirects to the login page, which has no regions to swap in
  if (!next.querySelector("[data-region]")) {
    window.location.assign(url);
    return;
  }

  const focusSelector = getFocusSelector(submitted);
  const drafts = getDrafts(submitted);

  for (const region of document.querySelectorAll("[data-region]")) {
    region.replaceWith(next.querySelector(`[data-region="${region.dataset.region}"]`));
  }
  document.title = next.title;
  if (url !== window.location.href) {
    window.history.pushState(null, "", url);
  }

  for (const { id, value } of drafts) {
    const input = document.getElementById(id);
    if (input) input.value = value;
  }

  const target = document.querySelector(focusSelector) ?? document.querySelector("h1");
  target.focus({ preventScroll: true });
  document.querySelector(".alert")?.scrollIntoView({ block: "nearest" });
}

export function showError(message) {
  const content = document.querySelector('[data-region="content"]');
  content.querySelectorAll(".alert").forEach((alert) => alert.remove());

  const alert = document.createElement("p");
  alert.className = "alert alert-error";
  alert.setAttribute("role", "alert");
  alert.textContent = message;
  content.prepend(alert);
  alert.scrollIntoView({ block: "nearest" });
}

// The user may have clicked into another field while the request was running
function getFocusSelector({ action, focus }) {
  const active = document.activeElement;
  const movedOn = active?.id && active.closest("form")?.dataset.action !== action;
  return movedOn ? `#${active.id}` : focus;
}

// The title just sent should clear, unless the user has already typed the next one over it
function getDrafts({ action, title }) {
  return [...document.querySelectorAll(DRAFT_INPUTS)]
    .filter((input) => input.form.dataset.action !== action || input.value !== title)
    .map(({ id, value }) => ({ id, value }));
}
