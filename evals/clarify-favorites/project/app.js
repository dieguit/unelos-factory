import { contacts, move } from "./contacts.js";

const list = document.getElementById("list");
const detail = document.getElementById("detail");
let selected = 0;

function render() {
  list.innerHTML = "";
  contacts.forEach((contact, i) => {
    const li = document.createElement("li");
    li.className = "item";
    li.id = `contact-${i}`;
    li.setAttribute("role", "option");
    li.setAttribute("aria-selected", String(i === selected));
    li.textContent = contact.name;
    li.addEventListener("click", () => { selected = i; render(); open(); });
    list.append(li);
  });
}

function open() {
  const c = contacts[selected];
  detail.innerHTML = `<h2>${c.name}</h2><p>${c.email}</p><p>${c.phone}</p>`;
}

document.addEventListener("keydown", (e) => {
  if (e.key === "j") selected = move(selected, 1, contacts.length);
  else if (e.key === "k") selected = move(selected, -1, contacts.length);
  else if (e.key === "Enter") return open();
  else return;
  render();
});

render();
