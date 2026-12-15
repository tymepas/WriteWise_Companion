// Generation flows with mocked API responses (intercepted in the browser).
const { test, expect, respond } = require("./fixtures");
const mocks = require("./mocks");

test("Conversation Studio: loading, first draft, refinement and undo", async ({ page }) => {
  const requests = [];
  await page.route("**/api/conversation/turn", (route) => {
    const body = route.request().postDataJSON();
    requests.push(body);
    return respond(route, { json: body.instruction ? mocks.conversationRefined : mocks.conversationInitial, delay: 600 });
  });
  await page.goto("/");
  await page.getByTestId("studio-conversation").click();
  await page.getByTestId("cs-example-btn").click();
  await page.getByTestId("cs-generate-btn").click();
  await expect(page.getByTestId("cs-loading")).toBeVisible();
  await expect(page.getByTestId("cs-reply-text")).toHaveText(mocks.INITIAL_REPLY);
  await expect(page.getByTestId("cs-understanding")).toContainText("Confirm completion by Friday");
  await expect(page.getByTestId("cs-ledger")).toContainText("We completed 70 interviews today");
  await expect(page.getByTestId("cs-ai-notes")).toContainText("firm Monday commitment");

  // A suggestion only fills the instruction box; nothing is sent until the user applies it.
  await page.getByRole("button", { name: "Make it shorter" }).first().click();
  await expect(page.getByTestId("cs-instruction-input")).toHaveValue("Make it shorter");
  expect(requests).toHaveLength(1);

  await page.getByTestId("cs-refine-btn").click();
  await expect(page.getByTestId("cs-refining")).toBeVisible();
  await expect(page.getByTestId("cs-reply-text")).toHaveText(mocks.SHORT_REPLY);
  await expect(page.getByTestId("cs-ledger-changes")).toContainText("Keep the reply short");
  expect(requests[1]).toMatchObject({ instruction: "Make it shorter", current_draft: mocks.INITIAL_REPLY });
  expect(requests[1].facts).toEqual(mocks.conversationInitial.facts);

  await page.getByTestId("cs-undo-btn").click();
  await expect(page.getByTestId("cs-reply-text")).toHaveText(mocks.INITIAL_REPLY);
});

test("Conversation Studio: copy, then reset and undo the reset", async ({ page, context }) => {
  await context.grantPermissions(["clipboard-read", "clipboard-write"]);
  await page.route("**/api/conversation/turn", (route) => respond(route, { json: mocks.conversationInitial }));
  await page.goto("/");
  await page.getByTestId("studio-conversation").click();
  await page.getByTestId("cs-example-btn").click();
  await page.getByTestId("cs-generate-btn").click();
  await expect(page.getByTestId("cs-reply-text")).toHaveText(mocks.INITIAL_REPLY);

  await page.getByTestId("cs-copy-btn").click();
  await expect(page.getByTestId("cs-copy-btn")).toHaveText("Copied");
  // The Windows clipboard stores line breaks as CRLF.
  const copied = await page.evaluate(() => navigator.clipboard.readText());
  expect(copied.replace(/\r\n/g, "\n")).toBe(mocks.INITIAL_REPLY);

  await page.getByTestId("cs-reset-btn").click();
  await expect(page.getByTestId("cs-compose")).toBeVisible();
  await expect(page.getByTestId("cs-intent-input")).toHaveValue("");
  await page.getByRole("button", { name: "Undo" }).click();
  await expect(page.getByTestId("cs-reply-text")).toHaveText(mocks.INITIAL_REPLY);
});

test("Conversation Studio: an API error is shown and the inputs are kept", async ({ page }) => {
  await page.route("**/api/conversation/turn", (route) =>
    respond(route, { status: 503, json: { detail: "The AI service is temporarily unavailable. Please try again." } }));
  await page.goto("/");
  await page.getByTestId("studio-conversation").click();
  await page.getByTestId("cs-example-btn").click();
  const intent = await page.getByTestId("cs-intent-input").inputValue();
  await page.getByTestId("cs-generate-btn").click();
  await expect(page.getByTestId("cs-error")).toContainText("temporarily unavailable");
  await expect(page.getByTestId("cs-intent-input")).toHaveValue(intent);
  await expect(page.getByTestId("ai-status")).toHaveText("Ready to reply");
});

test("Writing Studio: loading card, then result with self-check scores", async ({ page }) => {
  let payload;
  await page.route("**/api/generate", (route) => {
    payload = route.request().postDataJSON();
    return respond(route, { json: mocks.generateResult, delay: 600 });
  });
  await page.goto("/");
  await page.getByTestId("studio-writing").click();
  await page.getByRole("tab", { name: /Grammar/ }).click();
  await page.getByTestId("main-input").fill("Their going to the office tomorow.");
  await page.getByTestId("generate-btn").click();
  await expect(page.getByTestId("loading-card")).toBeVisible();
  await expect(page.getByTestId("ai-status")).toHaveText("WriteWise is working...");
  await expect(page.getByTestId("output-card")).toContainText("corrected the grammar");
  await expect(page.getByTestId("score-clarity")).toContainText("9");
  await expect(page.getByTestId("ai-status")).toHaveText("Ready to write");
  expect(payload).toMatchObject({ mode: "grammar", input: "Their going to the office tomorow." });
});

test("Writing Studio: a missing OpenAI key is reported without breaking the app", async ({ page }) => {
  await page.route("**/api/generate", (route) =>
    respond(route, { status: 500, json: { detail: "LLM API key not configured." } }));
  await page.goto("/");
  await page.getByTestId("studio-writing").click();
  await page.getByTestId("main-input").fill("Some text.");
  await page.getByTestId("generate-btn").click();
  await expect(page.getByText("Writing Studio is not available on this server yet.")).toBeVisible();
  await expect(page.getByTestId("context-panel")).toHaveAttribute("aria-label", "Quick start");
  await expect(page.getByTestId("main-input")).toHaveValue("Some text.");
});
