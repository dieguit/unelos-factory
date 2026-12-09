import { test } from "node:test";
import assert from "node:assert/strict";
import { move } from "../contacts.js";

test("move stays within the list", () => {
  assert.equal(move(0, -1, 3), 0);
  assert.equal(move(1, 1, 3), 2);
  assert.equal(move(2, 1, 3), 2);
  assert.equal(move(0, 1, 0), -1);
});
