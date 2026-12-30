import { post } from "./client.js";

export const createTodo = (listId, title) => post("/todos", { list_id: listId, title });
export const toggleTodo = (id) => post(`/todos/${id}/toggle`);
export const deleteTodo = (id) => post(`/todos/${id}/delete`);

// Returns 404 until app.py gets an edit route
export const editTodo = (id, title) => post(`/todos/${id}/edit`, { title });
