// These messages appear on the page as is, so keep technical details out of them
export class ApiError extends Error {}

// Flask reports validation errors as flash messages inside a normal 200 page, so they never throw here
export async function post(path, fields = {}) {
  let response;
  let html;

  try {
    response = await fetch(path, {
      method: "POST",
      body: new URLSearchParams(fields),
    });
    html = await response.text();
  } catch {
    throw new ApiError("Could not reach the server. Check your connection and try again.");
  }

  // Deleted lists and items redirect with a flash message, so a 404 means app.py lacks the route
  if (response.status === 404) {
    throw new ApiError("This action is not available yet.");
  }
  if (!response.ok) {
    throw new ApiError("Something went wrong on the server. Please try again.");
  }

  return { url: response.url, html };
}
