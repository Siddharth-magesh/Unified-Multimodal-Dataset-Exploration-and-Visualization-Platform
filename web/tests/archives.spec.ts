import { expect, test, type Locator, type Route } from "@playwright/test";

test("browse a ZIP locally, keep the directory after refusal and reject a substituted member", async ({ page }) => {
  const url: string = "https://huggingface.co/datasets/demo/climate";
  const revision: string = "a".repeat(40);
  const directory_id: string = "b".repeat(64);
  const archive_name: string = "measurements.zip";
  const members: { name: string; format: string; size: number; packed_bytes: number }[] =
    Array.from({ length: 14 }, (_, i: number) => ({
      name: `years/${2000 + i}/rain.csv`, format: "csv", size: 12000, packed_bytes: 5000,
    }));
  const calls: string[] = [];
  await page.route("**/api/preview", async (route: Route): Promise<void> => {
    const input: { source_url: string; part?: string; member?: { name: string; directory_id: string } } =
      route.request().postDataJSON();
    const name: string | undefined = input.member?.name;
    calls.push(name ?? "directory");
    if (name) {
      expect(input.source_url).toBe(url + "/tree/" + revision);
      expect(input.part).toBe(archive_name);
      expect(input.member?.directory_id).toBe(directory_id);
    }
    const refused: boolean = name === members[13]!.name;
    const sample: boolean = !!name && !refused;
    await route.fulfill({ json: {
      example: false, source_url: url, provider: "Hugging Face", title: "Climate", revision, license: "cc0-1.0",
      kind: sample ? "table" : "archive", part: archive_name, parts: [archive_name], text_field: null,
      publisher_total: null, dataset_bytes: 74000, file_bytes: 74000, archive_bytes: 74000, elapsed_ms: 300,
      listing: { partial: false, terms: "cc0-1.0", files: [{ name: archive_name, size: 74000, format: "zip" }] },
      read_bytes: name ? 4300 : 3000, sample_bytes: sample ? 1200 : 0,
      archive: { directory_id, members, index_bytes: 1000, attempted_bytes: refused ? 1300 : 0,
        attempted_member: refused ? name : null },
      compression: sample ? { method: "zip", member: members[0]!.name, format: "csv",
        index_bytes: 1100, expanded_bytes: 2400 } : null,
      detected_fields: sample ? { season: "text", rain: "integer" } : null,
      rows: sample ? [{ index: 0, cells: { season: "Winter", rain: "45" }, shortened: [], image_note: null, thumbnail: null }] : [],
      notice: refused ? "The sample requires review." : "Choose a file inside the ZIP.",
    } });
  });
  await page.setViewportSize({ width: 320, height: 780 });
  await page.goto("/" + url.slice(8));
  const table: Locator = page.getByRole("table", { name: "Files inside ZIP" });
  await expect(table.locator("tbody tr")).toHaveCount(12);
  await page.getByRole("button", { name: "Next ZIP page" }).click();
  await expect(table.locator("tbody tr")).toHaveCount(2);
  await page.getByLabel("Find a file in this ZIP").fill("2013/");
  await expect(table.locator("tbody tr")).toHaveCount(1);
  expect(calls).toEqual(["directory"]);
  await table.getByRole("button", { name: "Preview years/2013/rain.csv" }).press("Enter");
  await expect(page.getByText(/sample requires review/)).toBeVisible();
  await expect(table).toBeVisible();
  await page.getByRole("button", { name: "Transfer details" }).click();
  const dialog: Locator = page.getByRole("dialog");
  for (const n of ["2,000", "1,000", "1,300", "4,300"]) await expect(dialog).toContainText(n + " bytes");
  await page.keyboard.press("Escape");
  await page.getByLabel("Find a file in this ZIP").fill("2001/");
  await table.getByRole("button", { name: "Preview years/2001/rain.csv" }).click();
  await expect(page.getByText(/did not match the requested dataset/)).toBeVisible();
  await expect(page.getByText("Winter")).toHaveCount(0);
  expect(calls).toEqual(["directory", "years/2013/rain.csv", "years/2001/rain.csv"]);
});
