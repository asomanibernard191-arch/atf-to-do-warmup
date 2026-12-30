// dashboard.js clears the busy state on its own forms; these never need it, as a new page replaces them
const PAGE_FORMS = "form:not([data-action])";

document.addEventListener("submit", (event) => {
  const form = event.target;
  if (!form.matches(PAGE_FORMS)) return;

  if (form.ariaBusy === "true") {
    event.preventDefault();
    return;
  }
  form.ariaBusy = "true";
});

// Back can restore the page exactly as it was left, spinner included
window.addEventListener("pageshow", (event) => {
  if (!event.persisted) return;
  document.querySelectorAll(PAGE_FORMS).forEach((form) => {
    form.ariaBusy = null;
  });
});
