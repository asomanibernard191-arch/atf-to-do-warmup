import { post } from "./client.js";

export const createList = (title) => post("/lists", { title });
export const renameList = (id, title) => post(`/lists/${id}/rename`, { title });
export const deleteList = (id) => post(`/lists/${id}/delete`);
