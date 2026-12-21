const search = document.querySelector(".searchbox input");
const buttons = document.querySelectorAll(".subjects button");
const books = document.querySelectorAll(".book");
const count = document.querySelector("#count");
function filterBooks() {
  const topic = document.querySelector(".subjects [aria-pressed=true]").textContent;
  const query = search.value.trim().toLowerCase();
  let total = 0;
  for (const book of books) {
    book.hidden = (topic !== "All" && topic !== book.dataset.subject && topic !== book.dataset.also)
      || !(book.textContent + " " + book.dataset.also).toLowerCase().includes(query);
    if (!book.hidden) total++;
  }
  count.textContent = total ? total + (total === 1 ? " book" : " books") : "No matches. Try another search or subject.";
}
search.addEventListener("input", filterBooks);
buttons.forEach(button => button.addEventListener("click", () => {
  buttons.forEach(other => other.setAttribute("aria-pressed", other === button));
  filterBooks();
}));
filterBooks();
