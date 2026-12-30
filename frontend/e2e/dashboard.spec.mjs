import { expect, test } from "@playwright/test";
import { readFile } from "node:fs/promises";

// Synthetic software fixtures only. No pilot records or provider requests.
const boundary = {
  type: "Polygon",
  coordinates: [[[0, 0], [1, 0], [1, 1], [0, 0]]],
};

const product = {
  interval: { start: "2000-01-01", end: "2000-01-05" },
  series: [{
    id: "synthetic-index",
    label: "Synthetic NDVI",
    unit: "unitless",
    timeSupport: "Synthetic daily dates",
    sourceReference: "Synthetic fixture",
    status: "observation",
    qualityState: "test only",
    samples: [
      { timestamp: "2000-01-01T00:00:00Z", value: 0 },
      { timestamp: "2000-01-02T00:00:00Z", value: null, missingReason: "Synthetic gap" },
      { timestamp: "2000-01-03T00:00:00Z", value: 0.5 },
    ],
    limitations: ["Synthetic observations"],
  }],
  stageTransitions: [],
  limitations: ["Software checks only"],
};

function jsonFile(name, value) {
  return { name, mimeType: "application/json", buffer: Buffer.from(JSON.stringify(value)) };
}

async function expectPageFits(page) {
  const dimensions = await page.evaluate(() => ({
    content: document.documentElement.scrollWidth,
    viewport: document.documentElement.clientWidth,
  }));
  expect(dimensions.content).toBeLessThanOrEqual(dimensions.viewport);
}

test.beforeEach(async ({ page }) => {
  await page.goto("/");
  await expect(page.getByRole("navigation", { name: "Main navigation" })).toBeVisible();
  await expectPageFits(page);
});

test("preview a boundary, zoom and validate through the local API", async ({ page }) => {
  await page.getByRole("button", { name: "Field setup" }).click();
  const submit = page.getByRole("button", { name: /Validate study request/ });
  await submit.click();
  await expect(page.getByRole("alert")).toContainText("complete date interval");
  await page.locator('input[type="file"]').setInputFiles(jsonFile("synthetic.geojson", boundary));
  const preview = page.getByRole("img", { name: /Uploaded AOI geometry preview/ });
  await expect(preview).toBeVisible();
  await page.getByRole("button", { name: "Zoom in" }).click();
  await expect(preview).toHaveAccessibleName(/zoom 1\.5 times/);
  await page.getByRole("button", { name: "Reset view" }).click();
  await expect(preview).toHaveAccessibleName(/zoom 1\.0 times/);

  await page.getByLabel("Start date").fill("2000-01-01");
  await page.getByLabel(/End date/).fill("2000-01-01");
  await submit.click();
  await expect(page.getByRole("alert")).toContainText("later than the start date");
  await page.getByLabel(/End date/).fill("2000-01-05");
  const response = page.waitForResponse("**/api/study-area/validate");
  await submit.click();
  const validation = await response;
  expect(validation.request().postDataJSON()).toEqual({
    aoi_geometry: boundary, start_date: "2000-01-01", end_date: "2000-01-05",
  });
  expect(await validation.json()).toMatchObject({ valid: true, accepted_for_acquisition: false });
  await expect(page.getByText(/AOI request structure is valid/)).toBeVisible();
  await expectPageFits(page);
});

test("import, filter and download the displayed dates including missing values", async ({ page }) => {
  await page.getByRole("button", { name: "Temporal analytics" }).click();
  await expect(page.getByText("No temporal product loaded")).toBeVisible();
  await page.getByLabel("Choose JSON").setInputFiles(jsonFile("synthetic.json", product));
  await expect(page.getByRole("img", { name: /Synthetic NDVI over time/ })).toBeVisible();
  await expect(page.getByText(/1 missing sample/)).toBeVisible();
  await expectPageFits(page);

  await page.getByLabel(/End date, exclusive/).fill("2000-01-03");
  const pending = page.waitForEvent("download");
  await page.getByRole("button", { name: /Download CSV/ }).click();
  const file = await pending;
  expect(file.suggestedFilename()).toBe("agrisense-temporal-2000-01-01-2000-01-03.csv");
  const csv = await readFile(await file.path(), "utf8");
  const rows = csv.trimEnd().split(/\r?\n/);
  expect(rows).toHaveLength(3);
  expect(rows[1]).toContain('"Synthetic NDVI","0","unitless"');
  expect(rows[2]).toContain('"Synthetic gap"');
  expect(rows[2]).toContain('"Synthetic fixture"');
  expect(csv).not.toContain("2000-01-03T");

  await page.getByRole("button", { name: "Clear synthetic.json" }).click();
  await expect(page.getByText("No temporal product loaded")).toBeVisible();
  await expect(page.getByRole("button", { name: /Download CSV/ })).toHaveCount(0);
});

test("recover from an invalid import and an empty filter without stale records", async ({ page }) => {
  await page.getByRole("button", { name: "Temporal analytics" }).click();
  const input = page.getByLabel("Choose JSON");
  await input.setInputFiles(jsonFile("invalid.json", {}));
  await expect(page.getByRole("alert")).toContainText("interval.start");
  await input.setInputFiles(jsonFile("synthetic.json", product));
  await expect(page.getByRole("alert")).toHaveCount(0);
  const start = page.getByLabel("Start date");
  await start.fill("2000-01-04");
  await expect(page.getByText("No temporal records in this date range")).toBeVisible();
  await expect(page.getByRole("button", { name: /Download CSV/ })).toHaveCount(0);
  await start.fill("2000-01-01");
  await expect(page.getByRole("button", { name: /Download CSV/ })).toBeEnabled();
  await page.getByLabel("Replace product").setInputFiles(jsonFile("invalid.json", {}));
  await expect(page.getByRole("alert")).toBeVisible();
  await expect(page.getByRole("button", { name: /Download CSV/ })).toHaveCount(0);
});

test("long filenames and source identifiers fit without horizontal page scrolling", async ({ page, isMobile }) => {
  if (isMobile) await page.setViewportSize({ width: 320, height: 720 });
  await page.getByRole("button", { name: "Temporal analytics" }).click();
  const identifier = "synthetic_".repeat(10);
  const name = `${identifier}product.json`;
  const longProduct = {
    ...product,
    series: [{
      ...product.series[0],
      label: identifier,
      sourceReference: identifier,
    }],
    limitations: [`Synthetic reference ${identifier}`],
  };
  await page.getByLabel("Choose JSON").setInputFiles(jsonFile(name, longProduct));
  const clear = page.getByRole("button", { name: `Clear ${name}` });
  await expect(clear).toBeVisible();
  await expect(page.getByRole("heading", { name: identifier })).toBeVisible();
  await expectPageFits(page);
  await clear.click();
  await expect(page.getByText("No temporal product loaded")).toBeVisible();
});

test("reports malformed readiness and recovers on refresh", async ({ page }) => {
  await page.route("**/api/readiness", (route) => route.fulfill({
    status: 200,
    contentType: "application/json",
    body: JSON.stringify({ status: "foundation", capabilities: { invalid: "yes" }, limitations: [] }),
  }));
  await page.reload();
  await expect(page.locator(".data-status small")).toContainText("readiness unavailable");
  await expect(page.locator(".source-pill").first()).toHaveText("Readiness unavailable");
  await page.unroute("**/api/readiness");
  await page.getByRole("button", { name: "Check API status" }).click();
  await expect(page.locator(".data-status small")).toContainText("sources not connected");
  await expect(page.locator(".source-pill").first()).toHaveText("Software only");
});
