import { post } from "./client.js";

export const createList = (title) => post("/lists", { title });

// Both return 404 until app.py gets rename and delete routes for lists
export const renameList = (id, title) => post(`/lists/${id}/rename`, { title });
export const deleteList = (id) => post(`/lists/${id}/delete`);
