import { ApiError } from "./api/client.js";
import { createList, deleteList, renameList } from "./api/lists.js";
import { createTodo, deleteTodo, editTodo, toggleTodo } from "./api/todos.js";
import { renderPage, showError } from "./view.js";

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

// Every response is a whole page, so one arriving late would undo newer changes on screen
let queue = Promise.resolve();

document.addEventListener("submit", (event) => {
  const form = event.target;
  const action = actions[form.dataset.action];
  if (!action) return;

  event.preventDefault();
  if (form.ariaBusy === "true") return;
  form.ariaBusy = "true";

  const fields = { id: form.dataset.id, ...Object.fromEntries(new FormData(form)) };
  queue = queue.then(() => submit(form, action, fields));
});

async function submit(form, action, fields) {
  try {
    const page = await action.send(fields);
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
    form.ariaBusy = null;
  }
}

// After pushState, Back only changes the URL; the old list stays on screen without a reload
window.addEventListener("popstate", () => window.location.reload());
