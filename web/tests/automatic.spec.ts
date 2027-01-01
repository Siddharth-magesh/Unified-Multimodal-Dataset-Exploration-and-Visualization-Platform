import { expect, test, type Locator, type Route } from "@playwright/test";

test("switching verified files updates charts, preserves the edition and withholds unsafe rows", async ({ page }) => {
  const url: string = "https://www.kaggle.com/datasets/demo/long-dataset-name-for-a-public-weather-and-airport-collection";
  const edition: string = url + "/versions/4";
  const files: { name: string; size: number; format: string }[] = [
    { name: "weather.csv", size: 200000, format: "csv" }, { name: "notes.jsonl", size: 400000, format: "jsonl" },
  ];
  const values: [string, string, string][] = [
    ["001", "Rain", "0.04"], ["002", "Rain", "0.01"], ["003", "Clear", "0.09"],
  ];
  const calls: string[] = [];
  await page.route("**/api/preview", async (route: Route): Promise<void> => {
    const input: { part?: string; source_url: string } = route.request().postDataJSON();
    calls.push(input.source_url);
    const ready: boolean = input.part === "weather.csv";
    const refused: boolean = input.part === "notes.jsonl";
    await route.fulfill({ json: {
      example: false, source_url: url, provider: "Kaggle", title: "Weather", kind: ready ? "table" : "listing",
      license: "CC0: Public Domain", revision: "4", part: ready ? input.part : null,
      parts: ready ? files.map((file: { name: string }): string => file.name) : [], text_field: null, publisher_total: null,
      dataset_bytes: 600000, file_bytes: ready ? 200000 : null, archive_bytes: ready ? 110000 : null,
      compression: ready ? { method: "zip", member: "weather.csv", format: "csv", index_bytes: 160, expanded_bytes: 65536 } : null,
      read_bytes: ready ? 36160 : 6000, sample_bytes: ready ? 32000 : 0, elapsed_ms: 90,
      listing: { partial: false, files, terms: "cc0-1.0", attempted_part: refused ? input.part : null,
        attempted_bytes: refused ? 3200 : 0 },
      detected_fields: ready ? { code: "text", sky: "text", change: "number" } : null,
      rows: ready ? values.map(([code, sky, change], index: number) => ({
        index, cells: { code, sky, change }, shortened: [], image_note: null, thumbnail: null,
      })) : [],
      notice: refused ? "Record display needs review." : ready ? "CSV sample." : "Choose a file.",
    } });
  });
  await page.setViewportSize({ width: 320, height: 740 });
  await page.goto("/" + url.slice(8));
  await page.getByRole("button", { name: "Preview weather.csv" }).press("Enter");
  const table: Locator = page.getByRole("table", { name: "Live preview" });
  await expect(table.locator("tbody tr")).toHaveCount(3);
  expect(await page.evaluate((): boolean => document.body.scrollWidth <= innerWidth)).toBeTruthy();
  await page.getByRole("button", { name: "Transfer details" }).click();
  const details: Locator = page.getByRole("dialog");
  await expect(details).toContainText("4,000 bytes");
  await expect(details).toContainText("ZIP headers and directory");
  await expect(details).toContainText("65,536 bytes");
  await expect(details).toContainText("36,160 bytes");
  await expect(details).not.toContainText("Bytes 0");
  await page.keyboard.press("Escape");
  await expect(page.getByLabel("Category field")).toHaveValue("sky");
  await page.getByRole("button", { name: /^Rain 2/ }).click();
  await expect(table.locator("tbody tr")).toHaveCount(2);
  await page.getByRole("button", { name: "Inspect row 1" }).click();
  await expect(page.getByRole("dialog")).toContainText("001");
  await page.keyboard.press("Escape");
  await page.getByText(/Browse files/).click();
  await page.getByRole("button", { name: "Preview notes.jsonl" }).click();
  await expect(page.getByText(/Record display needs review/)).toBeVisible();
  await expect(table).toHaveCount(0);
  await expect(page.locator(".chart_card")).toHaveCount(0);
  await page.getByRole("button", { name: "Transfer details" }).click();
  await expect(page.getByRole("dialog")).toContainText("3,200 bytes");
  await expect(page.getByRole("dialog")).toContainText("2,800 bytes");
  expect(calls).toEqual([url, edition, edition]);
});


test("a missing image keeps its own caption and file choices stay on the same edition", async ({ page }) => {
  const url: string = "https://www.kaggle.com/datasets/demo/stamps";
  const calls: string[] = [];
  const path: string = "art/leaf.png";
  const pixel: string = "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mNk+A8AAQUBAScY42YAAAAASUVORK5CYII=";
  await page.route("**/api/preview", async (route: Route): Promise<void> => {
    const input: { part?: string; source_url: string } = route.request().postDataJSON();
    calls.push(input.source_url);
    const gallery: boolean = input.part === "@images";
    const part: string = gallery ? "@images" : "labels.csv";
    const ready: {
      image_path: string; thumbnail: string; width: number; height: number; shortened: string[]; image_note: null;
    } = { image_path: path, thumbnail: pixel, width: 1, height: 1, shortened: [], image_note: null };
    await route.fulfill({ json: {
      example: false, source_url: url, provider: "Kaggle", title: "Stamps", kind: "table",
      license: "CC0: Public Domain", revision: "3", part, parts: [part], text_field: null, publisher_total: null,
      dataset_bytes: 9068, file_bytes: gallery ? null : 9000, archive_bytes: null,
      read_bytes: gallery ? 1568 : 1868, sample_bytes: gallery ? 0 : 300, elapsed_ms: 210,
      listing: { gallery: true, partial: false, terms: "cc0-1.0", files: [
        { name: path, size: 68, format: "image" }, { name: "labels.csv", size: 9000, format: "csv" },
      ] },
      images: { mode: gallery ? "files" : "linked", field: gallery ? "File" : "image",
        caption_field: gallery ? "File" : "caption", read_bytes: 68 },
      detected_fields: gallery ? { File: "text", Format: "text", Bytes: "integer" } : { image: "text", caption: "text" },
      rows: gallery ? [{ ...ready, index: 0, cells: { File: path, Format: "PNG", Bytes: "68" } }] : [
        { index: 0, cells: { image: null, caption: "Branch" }, shortened: [], image_note: "No image reference", thumbnail: null },
        { ...ready, index: 1, cells: { image: path, caption: "Leaf" } },
      ],
      notice: "Image sample.",
    } });
  });
  await page.setViewportSize({ width: 320, height: 720 });
  await page.goto("/" + url.slice(8));
  const cards: Locator = page.locator(".gallery button");
  await expect(cards.first()).toContainText("No image reference");
  await expect(cards.first()).toContainText("Branch");
  await expect(cards.last().getByRole("img", { name: "Leaf" })).toBeVisible();
  await cards.last().press("Enter");
  const dialog: Locator = page.getByRole("dialog");
  await expect(dialog).toContainText("Row 2");
  await expect(dialog).toContainText(path);
  await page.keyboard.press("Escape");
  await page.getByLabel("Category field").selectOption("Image availability");
  await page.getByRole("button", { name: /^No reference 1/ }).click();
  await expect(cards).toHaveCount(1);
  await page.getByRole("button", { name: /^Records/ }).click();
  await expect(page.getByRole("table", { name: "Live preview" })).toContainText("Branch");
  await page.getByRole("button", { name: "Transfer details" }).click();
  for (const size of ["1,500", "300", "68", "1,868"]) await expect(dialog).toContainText(size + " bytes");
  await page.keyboard.press("Escape");
  await page.getByText(/Browse files/).click();
  await page.getByRole("button", { name: "Preview images" }).click();
  await expect(page.getByText("Image files", { exact: true })).toBeVisible();
  await expect(cards).toHaveCount(1);
  await expect(cards.first()).toContainText(path);
  expect(await page.evaluate((): boolean => document.body.scrollWidth <= innerWidth)).toBeTruthy();
  expect(calls).toEqual([url, url + "/versions/3"]);
});
