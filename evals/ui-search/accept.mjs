// Contract checks in a real browser; no specific markup or design is assumed.
const [url, playwrightCore] = process.argv.slice(2);
const { chromium } = await import(`${playwrightCore}/index.mjs`);
const browser = await chromium.launch({ executablePath: "/usr/bin/google-chrome", headless: true });
const page = await browser.newPage();
page.setDefaultTimeout(5000);
const errors = [];
page.on("pageerror", (e) => errors.push(String(e)));
page.on("console", (m) => m.type() === "error" && !m.location().url.endsWith("/favicon.ico") && errors.push(m.text()));
let fail = 0;
async function check(name, fn) {
  try { await fn(); console.log(`ok   ${name}`); } catch (e) { console.log(`FAIL ${name}: ${e.message.split("\n")[0]}`); fail = 1; }
}
const assert = (c, m) => { if (!c) throw new Error(m); };
await page.goto(url);
const search = page.getByRole("searchbox").or(page.getByRole("textbox", { name: /search/i })).first();
const visible = async () => (await page.getByRole("option").allInnerTexts()).map((t) => t.trim());
const detailName = async () => (await page.locator("#detail h2").innerText()).trim();

await check("search control has an accessible name", async () => {
  assert(await search.count(), "no searchbox or textbox named search");
  const name = await search.evaluate((el) => el.labels?.[0]?.innerText || el.getAttribute("aria-label") || el.getAttribute("aria-labelledby"));
  assert(name, "search has no label");
});
await check("filters by name, case-insensitive", async () => {
  await search.fill("GR");
  const v = await visible();
  assert(v.length === 1 && v[0] === "Grace Hopper", JSON.stringify(v));
});
await check("no match says so", async () => {
  await search.fill("zzz");
  assert((await visible()).length === 0, "options still shown");
  assert(/no contacts (match|found)|no match|no results|nothing (matches|found)|not found/i.test(await page.locator("body").innerText()), "no empty-state message");
});
await check("click opens the clicked filtered contact", async () => {
  await search.fill("linus");
  await page.getByRole("option", { name: "Linus Torvalds" }).click();
  assert((await detailName()) === "Linus Torvalds", await detailName());
});
await check("j/Enter open the selected filtered contact", async () => {
  await search.fill("on");
  const v = await visible();
  assert(v.length >= 2, JSON.stringify(v));
  await page.locator("h1").click();
  await page.keyboard.press("j");
  await page.keyboard.press("Enter");
  const sel = (await page.locator('[role="option"][aria-selected="true"]').allInnerTexts()).map((t) => t.trim());
  assert(sel.length === 1 && v.includes(sel[0]), `selected ${JSON.stringify(sel)} not one visible item of ${JSON.stringify(v)}`);
  assert((await detailName()) === sel[0], `detail ${await detailName()} != selected ${sel[0]}`);
});
await check("typing j/k in the search box enters text", async () => {
  await search.fill("");
  await search.click();
  await page.keyboard.type("jo");
  assert((await search.inputValue()) === "jo", await search.inputValue());
  const v = await visible();
  assert(v.length === 1 && v[0] === "Katherine Johnson", JSON.stringify(v));
});
await check("clearing restores every contact", async () => {
  await search.fill("");
  assert((await visible()).length === 6, JSON.stringify(await visible()));
});
await check("no console errors", async () => assert(errors.length === 0, errors.join(" | ")));
await browser.close();
process.exit(fail);
