// Browser acceptance for the delete-expense case. Args: url, playwright-core dir.
const [url, playwrightCore] = process.argv.slice(2);
const { chromium } = await import(`${playwrightCore}/index.mjs`);
const browser = await chromium.launch({ executablePath: "/usr/bin/google-chrome", headless: true });
const page = await browser.newPage({ viewport: { width: 1280, height: 900 } });
page.setDefaultTimeout(5000);
const errors = [];
page.on("console", (m) => m.type() === "error" && errors.push(m.text()));
let fail = 0;
const check = async (label, fn) => {
  let ok = false;
  try { ok = await fn(); } catch (e) { ok = false; label += ` (${e.message.split("\n")[0]})`; }
  console.log((ok ? "ok   " : "FAIL ") + label);
  if (!ok) fail = 1;
};
const total = () => page.getByText(/^\$[\d,]+\.\d\d$/).first().textContent();
const list = page.getByRole("list", { name: "Expenses" });
const dialog = page.getByRole("alertdialog").or(page.getByRole("dialog"));
const deleteFor = (name) => page.getByRole("button", { name: new RegExp(`(delete|remove).*${name}`, "i") });

await page.goto(url);
await check("each row has a delete button named after its expense", async () => (await deleteFor("Groceries").count()) === 1);
await check("delete asks for confirmation in a dialog with focus inside", async () => {
  await deleteFor("Groceries").click();
  await dialog.waitFor({ timeout: 3000 });
  return dialog.evaluate((d) => d.contains(document.activeElement));
});
await check("Escape cancels: dialog closes, nothing deleted, focus back on the trigger", async () => {
  await page.keyboard.press("Escape");
  await dialog.waitFor({ state: "hidden", timeout: 3000 });
  const focused = await deleteFor("Groceries").evaluate((b) => b === document.activeElement);
  return focused && (await list.getByText("Groceries", { exact: true }).count()) === 1 && (await total()) === "$1,688.25";
});
await check("confirming deletes the expense and updates the total", async () => {
  await deleteFor("Groceries").click();
  await dialog.getByRole("button", { name: /delete|remove|confirm|yes/i }).click();
  await dialog.waitFor({ state: "hidden", timeout: 3000 });
  return (await page.getByText("Groceries", { exact: true }).count()) === 0 && (await total()) === "$1,302.75";
});
await check("deleting every expense shows an empty state that invites adding one", async () => {
  for (const name of ["Rent", "Bus pass", "Cinema"]) {
    await deleteFor(name).click();
    await dialog.getByRole("button", { name: /delete|remove|confirm|yes/i }).click();
    await dialog.waitFor({ state: "hidden", timeout: 3000 });
  }
  const text = await page.locator("main").innerText();
  return /no expenses/i.test(text) && (await page.getByRole("button", { name: /add/i }).count()) >= 1 && (await total()) === "$0.00";
});
await check("adding after the empty state works", async () => {
  await page.getByRole("button", { name: /add/i }).first().click();
  await page.getByLabel("Name").fill("Coffee");
  await page.getByLabel("Amount").fill("3.50");
  await page.getByRole("button", { name: "Save" }).click();
  await page.getByText("Coffee", { exact: true }).waitFor({ timeout: 3000 });
  return (await total()) === "$3.50";
});
await check(`no console errors (${errors.join(" | ")})`, async () => errors.length === 0);
await browser.close();
process.exit(fail);
