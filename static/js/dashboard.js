import { ApiError } from "./api/client.js";
import { createList, deleteList, renameList } from "./api/lists.js";
import { createTodo, deleteTodo, editTodo, toggleTodo } from "./api/todos.js";
import { keepListsScroll, renderPage, setUpListsDrawer, showError } from "./view.js";

keepListsScroll();
setUpListsDrawer();

// Swapping regions drops keyboard focus, so each action picks where it lands next
const actions = {
  "create-list": {
    send: ({ title }) => createList(title),
    focus: () => "#new-list-title",
  },
  "rename-list": {
    send: ({ id, title }) => renameList(id, title),
    focus: () => '[popovertarget="rename-list"]',
  },
  "delete-list": {
    send: ({ id }) => deleteList(id),
    focus: () => "h1",
  },
  "create-todo": {
    send: ({ list_id, title }) => createTodo(list_id, title),
    focus: () => "#new-item-title",
  },
  "toggle-todo": {
    send: ({ id }) => toggleTodo(id),
    focus: ({ id }) => `#toggle-todo-${id}`,
  },
  "edit-todo": {
    send: ({ id, title }) => editTodo(id, title),
    focus: ({ id }) => `[popovertarget="edit-todo-${id}"]`,
  },
  "delete-todo": {
    send: ({ id }) => deleteTodo(id),
    focus: () => "h1",
  },
};

// Fast responses would otherwise replace the button before its spinner can be seen
const MIN_SPINNER_MS = 300;
const wait = (ms) => new Promise((resolve) => setTimeout(resolve, ms));

// Every response is a whole page, so one arriving late would undo newer changes on screen
let queue = Promise.resolve();

// Each response also replaces the forms still waiting in the queue, so their busy state is kept here
const pending = new Set();
const keyOf = (form) => `${form.dataset.action}:${form.dataset.id ?? ""}`;

function showPending() {
  for (const form of document.querySelectorAll("form[data-action]")) {
    form.ariaBusy = pending.has(keyOf(form)) ? "true" : null;
  }
}

document.addEventListener("submit", (event) => {
  const form = event.target;
  const action = actions[form.dataset.action];
  if (!action) return;

  event.preventDefault();
  if (pending.has(keyOf(form))) return;
  pending.add(keyOf(form));
  showPending();

  const fields = { id: form.dataset.id, ...Object.fromEntries(new FormData(form)) };
  queue = queue.then(() => submit(form, action, fields));
});

async function submit(form, action, fields) {
  try {
    const [page] = await Promise.all([action.send(fields), wait(MIN_SPINNER_MS)]);
    renderPage(page, {
      action: form.dataset.action,
      title: fields.title,
      focus: action.focus(fields),
    });
  } catch (error) {
    if (!(error instanceof ApiError)) console.error(error);
    form.closest("[popover]")?.hidePopover();
    showError(error instanceof ApiError ? error.message : "Something went wrong. Please try again.");
  } finally {
    pending.delete(keyOf(form));
    showPending();
  }
}

// After pushState, Back only changes the URL; the old list stays on screen without a reload
window.addEventListener("popstate", () => window.location.reload());
