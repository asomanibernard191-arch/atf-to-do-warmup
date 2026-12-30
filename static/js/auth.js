for (const toggle of document.querySelectorAll(".password-toggle")) {
  const input = document.getElementById(toggle.getAttribute("aria-controls"));

  const setVisible = (visible) => {
    input.type = visible ? "text" : "password";
    toggle.ariaPressed = String(visible);
  };

  toggle.addEventListener("click", () => setVisible(input.type === "password"));

  // Browsers can save the value of a plain text field for autofill, so hide it again before sending
  input.form.addEventListener("submit", () => setVisible(false));

  // The button does nothing without JavaScript, so it starts hidden
  toggle.hidden = false;
}
