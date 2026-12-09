export const contacts = [
  { name: "Ada Lovelace", email: "ada@example.com", phone: "555-0101" },
  { name: "Alan Turing", email: "alan@example.com", phone: "555-0102" },
  { name: "Grace Hopper", email: "grace@example.com", phone: "555-0103" },
  { name: "Katherine Johnson", email: "katherine@example.com", phone: "555-0104" },
  { name: "Linus Torvalds", email: "linus@example.com", phone: "555-0105" },
  { name: "Margaret Hamilton", email: "margaret@example.com", phone: "555-0106" },
];

export function move(index, delta, length) {
  if (length === 0) return -1;
  return Math.min(length - 1, Math.max(0, index + delta));
}
