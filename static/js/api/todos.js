import { post } from "./client.js";

export const createTodo = (listId, title) => post("/todos", { list_id: listId, title });
export const toggleTodo = (id) => post(`/todos/${id}/toggle`);
export const editTodo = (id, title) => post(`/todos/${id}/edit`, { title });
export const deleteTodo = (id) => post(`/todos/${id}/delete`);
