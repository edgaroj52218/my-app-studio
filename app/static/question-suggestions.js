const suggestions = document.querySelector(".ask-form .suggestions");
const question = document.getElementById("question");

for (const button of suggestions.querySelectorAll("button")) {
  button.addEventListener("click", () => {
    question.value = button.textContent.trim();
    question.focus();
  });
}
suggestions.hidden = false;
