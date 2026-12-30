const DRAFT_INPUTS = "#new-list-title, #new-item-title";
const LISTS_SCROLL_KEY = "lists-scroll";

const getSidebar = () => document.querySelector(".sidebar");
const getScroller = () => document.querySelector(".list-scroller");
const getActiveLink = () => document.querySelector(".list-link[aria-current]");

// Opening a list loads a new page, which would otherwise jump the sidebar back to the top
export function keepListsScroll() {
  const scroller = getScroller();
  if (scroller) scroller.scrollTop = Number(sessionStorage.getItem(LISTS_SCROLL_KEY));
  showActiveList();

  window.addEventListener("pagehide", () => {
    sessionStorage.setItem(LISTS_SCROLL_KEY, getScroller()?.scrollTop ?? 0);
    // Browsers can restore this page as it was on Back, which would show the drawer still open
    getSidebar().hidePopover();
  });
}

// On small screens the sidebar is a drawer, and a closed drawer cannot be scrolled in advance
export function setUpListsDrawer() {
  // toggle events do not bubble, so this listens while the event travels down
  document.addEventListener("toggle", (event) => {
    if (event.target === getSidebar() && event.newState === "open") showActiveList();
  }, true);

  window.matchMedia("(width >= 56rem)").addEventListener("change", () => getSidebar().hidePopover());
}

// scrollIntoView would also move the page itself on small screens
function showActiveList() {
  const scroller = getScroller();
  const link = getActiveLink();
  if (!scroller || !link) return;

  const top = link.offsetTop;
  const bottom = top + link.offsetHeight;
  if (top < scroller.scrollTop) {
    scroller.scrollTop = top;
  } else if (bottom > scroller.scrollTop + scroller.clientHeight) {
    scroller.scrollTop = bottom - scroller.clientHeight;
  }
}

export function renderPage({ url, html }, submitted) {
  const next = new DOMParser().parseFromString(html, "text/html");

  // An expired session redirects to the login page, which has no regions to swap in
  if (!next.querySelector("[data-region]")) {
    window.location.assign(url);
    return;
  }

  const focusSelector = getFocusSelector(submitted);
  const drafts = getDrafts(submitted);
  const listsScroll = getScroller()?.scrollTop ?? 0;
  const previousList = getActiveLink()?.href;
  // Creating a list closes the drawer to show it; other updates leave an open drawer alone
  const keepDrawerOpen = getSidebar().matches(":popover-open") && submitted.action !== "create-list";

  for (const region of document.querySelectorAll("[data-region]")) {
    region.replaceWith(next.querySelector(`[data-region="${region.dataset.region}"]`));
  }

  if (keepDrawerOpen) getSidebar().showPopover();
  const scroller = getScroller();
  if (scroller) scroller.scrollTop = listsScroll;
  if (getActiveLink()?.href !== previousList) showActiveList();

  document.title = next.title;
  if (url !== window.location.href) {
    window.history.pushState(null, "", url);
  }

  for (const { id, value } of drafts) {
    const input = document.getElementById(id);
    if (input) input.value = value;
  }

  const target = document.querySelector(focusSelector);
  // Fields inside a closed drawer cannot take focus
  (target?.checkVisibility() ? target : document.querySelector("h1")).focus({ preventScroll: true });

  // New items go to the top of the list, which may be out of view when the add box is pinned
  if (submitted.action === "create-todo") {
    document.querySelector(".todo")?.scrollIntoView({ block: "nearest" });
  }
  // Success messages do not scroll, so editing an item far down the list keeps your place
  document.querySelector(".alert-error")?.scrollIntoView({ block: "nearest" });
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
