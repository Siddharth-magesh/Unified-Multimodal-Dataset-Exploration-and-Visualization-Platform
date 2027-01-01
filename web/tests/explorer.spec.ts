import { expect, test, type APIResponse, type Locator, type Request, type Route } from "@playwright/test";

test("both entry methods preserve the provider and ask for a split", async ({ page, baseURL }) => {
  const external: string[] = [];
  await page.route("**/*", async (route: Route): Promise<void> => {
    const url: URL = new URL(route.request().url());
    if (url.origin === baseURL || url.protocol === "data:") await route.continue();
    else {
      external.push(url.origin);
      await route.abort();
    }
  });
  const cases: Record<string, string> = {
    "Hugging Face": "huggingface.co",
    Kaggle: "www.kaggle.com",
  };
  for (const [provider, host] of Object.entries(cases)) {
    const path: string = host + "/datasets/mosaic-demo/support-topics";
    for (const method of ["paste", "prefix"]) {
      if (method === "paste") {
        await page.goto("/open");
        await page.getByLabel("Dataset URL").fill("https://" + path);
        await page.getByRole("button", { name: "Open", exact: true }).click();
      } else await page.goto("/" + path);
      await expect(page.getByText("Choose a split")).toBeVisible();
      await expect(page.locator("main .source")).toContainText(provider);
      await expect(page.getByRole("table")).toHaveCount(0);
      await page.getByRole("button", { name: "Training" }).click();
      await expect(page.getByRole("status")).toHaveText("100 of 100 records");
      await expect(page.getByLabel("Dataset URL")).toHaveValue("https://" + path);
    }
  }
  await page.goto("/huggingface.co/datasets/unknown/example/tree/main");
  await expect(page.getByRole("alert")).toContainText("reviewed public dataset");
  await expect(page.getByRole("table")).toHaveCount(0);
  expect(external).toEqual([]);
});

test("filter and sort without changing any image, caption or request", async ({ page }) => {
  let reads: number = 0;
  page.on("request", (request: Request): void => {
    if (request.url().endsWith("/api/preview")) reads += 1;
  });
  await page.goto("/");
  const chart: Locator = page.locator(".plot svg");
  await expect(chart).toBeVisible();
  const width: number = await chart.evaluate((element: SVGElement): number => element.getBoundingClientRect().width);
  expect(width).toBeGreaterThan(100);
  await chart.locator("rect").first().click();
  await expect(page.getByRole("status")).toHaveText("51 of 100 records");
  const missing: Locator = page.getByRole("button", { name: /^Missing 7/ });
  await missing.focus();
  await page.keyboard.press("Enter");
  await expect(page.locator("tbody tr")).toHaveCount(7);
  await page.getByRole("columnheader", { name: "Message" }).getByRole("button").click();
  const request_a: Locator = page.getByRole("button", { name: /^Request A\./ });
  await request_a.press("Enter");
  const dialog: Locator = page.getByRole("dialog");
  await expect(dialog.getByRole("img")).toHaveCount(2);
  await expect(dialog.locator("figcaption")).toHaveText([
    "Order summary before checkout", "Confirmation after payment",
  ]);
  await page.keyboard.press("Escape");
  await expect(request_a).toBeFocused();
  await page.getByRole("button", { name: /^Images 4/ }).click();
  await expect(page.locator(".gallery img")).toHaveCount(3);
  await page.getByRole("button", { name: /Request B.*Account error/ }).click();
  await expect(dialog.getByText("Unavailable")).toBeVisible();
  await expect(dialog.getByText("Account error on the sign-in screen")).toBeVisible();
  await page.keyboard.press("Escape");
  await page.getByRole("button", { name: "Clear filters" }).click();
  await expect(page.getByRole("status")).toHaveText("100 of 100 records");
  expect(reads).toBe(1);
});

test("an old training response cannot replace the test split", async ({ page }) => {
  await page.goto("/");
  const split: Locator = page.getByRole("combobox", { name: "Split" });
  await split.selectOption("test");
  await expect(page.getByText("Topic labels withheld")).toBeVisible();
  let release: () => void;
  const blocked: Promise<void> = new Promise<void>((resolve) => { release = resolve; });
  let received: () => void;
  const pending: Promise<void> = new Promise<void>((resolve) => { received = resolve; });
  let delivered: () => void;
  const finished: Promise<void> = new Promise<void>((resolve) => { delivered = resolve; });
  await page.route("**/api/preview", async (route: Route): Promise<void> => {
    if (route.request().postDataJSON().split !== "training") return route.continue();
    const response: APIResponse = await route.fetch();
    received();
    await blocked;
    await route.fulfill({ response });
    delivered();
  });
  await split.selectOption("training");
  await pending;
  await split.selectOption("test");
  await expect(page.getByText("Topic labels withheld")).toBeVisible();
  release!();
  await finished;
  await expect(split).toHaveValue("test");
  await expect(page.locator("tbody tr")).toHaveCount(6);
  await expect(page.getByText("Missing", { exact: true })).toHaveCount(0);
});

test("phone users can combine filters and leave without a saved preview", async ({ page }) => {
  await page.setViewportSize({ width: 390, height: 844 });
  await page.goto("/");
  await page.getByRole("button", { name: /^Missing 7/ }).click();
  await page.getByLabel("Search messages").fill("checkout");
  await expect(page.locator("tbody tr")).toHaveCount(1);
  await page.getByRole("button", { name: /^Request A\./ }).click();
  await expect(page.getByRole("dialog").getByRole("img")).toHaveCount(2);
  await page.keyboard.press("Escape");
  await page.getByRole("button", { name: "Clear filters" }).click();
  await page.getByRole("button", { name: /^20–39 characters/ }).click();
  await expect(page.getByRole("status")).not.toHaveText("100 of 100 records");
  expect(await page.evaluate(() => document.body.scrollWidth <= innerWidth)).toBe(true);
  await page.getByLabel("Close dataset").click();
  await page.reload();
  await expect(page.getByLabel("Dataset URL")).toHaveValue("");
  await expect(page.getByRole("table")).toHaveCount(0);
  expect(await page.evaluate(() => localStorage.length + sessionStorage.length)).toBe(0);
});

test("failed reads reveal no old rows and a retry can recover", async ({ page }) => {
  await page.goto("/");
  await expect(page.locator("tbody tr")).toHaveCount(10);
  await page.route("**/api/preview", (route: Route): Promise<void> =>
    route.fulfill({ json: { rows: [] } }), { times: 1 });
  await page.getByLabel("Split", { exact: true }).selectOption("test");
  await expect(page.getByRole("alert")).toContainText("incomplete");
  await expect(page.getByRole("table")).toHaveCount(0);
  await page.getByRole("button", { name: "Try again" }).click();
  await expect(page.getByText("Topic labels withheld")).toBeVisible();
});

test("a shortened live field stays readable but does not distort text lengths", async ({ page }) => {
  const source_url: string = "https://huggingface.co/datasets/HuggingFaceTB/cosmopedia";
  await page.route("**/api/preview", (route: Route): Promise<void> => route.fulfill({ json: {
    example: false, source_url, provider: "Hugging Face", title: "Cosmopedia", kind: "text",
    license: "apache-2.0", revision: "a".repeat(40), part: "demo/train", parts: ["demo/train"],
    text_field: "text", publisher_total: 2000, dataset_bytes: 10000000, file_bytes: null,
    archive_bytes: null, read_bytes: 2100, sample_bytes: 1850, elapsed_ms: 123,
    notice: "Limited preview", rows: [
      { index: 0, cells: { text: "Complete" }, shortened: [], image_note: null, thumbnail: null },
      { index: 1, cells: { text: "Fragment" }, shortened: ["text"], image_note: null, thumbnail: null },
    ],
  } }));
  await page.goto("/huggingface.co/datasets/HuggingFaceTB/cosmopedia");
  await expect(page.locator("tbody tr")).toHaveCount(2);
  await expect(page.getByRole("cell", { name: "Shortened", exact: true })).toBeVisible();
  await page.locator(".text_ranges button:enabled").click();
  await expect(page.locator("tbody tr")).toHaveCount(1);
  await expect(page.locator("tbody")).toContainText("Complete");
  await page.getByRole("button", { name: "Clear filters" }).click();
  await page.getByRole("button", { name: "Inspect row 2" }).click();
  await expect(page.getByRole("dialog")).toContainText("Fragment");
  await expect(page.getByRole("dialog")).toContainText("Shortened by source");
});


test("a numeric range keeps negative values, zero and missing cells distinct", async ({ page }) => {
  const source_url: string = "https://www.kaggle.com/datasets/usdot/flight-delays";
  let reads: number = 0;
  await page.route("**/api/preview", (route: Route): Promise<void> => {
    reads++;
    return route.fulfill({ json: {
      example: false, source_url, provider: "Kaggle", title: "Flights", kind: "table",
      license: "CC0", revision: "1", part: "flights.csv", parts: ["flights.csv"],
      text_field: null, publisher_total: null, dataset_bytes: 5000000, file_bytes: 3000000,
      archive_bytes: 1000000, read_bytes: 67000, sample_bytes: 65536, elapsed_ms: 352, notice: null,
      rows: ["-1", "0", "", "1", "0"].map((value: string, index: number) => ({
        index, cells: { AIRLINE: index < 3 ? "Abc" : "Def", DEPARTURE_DELAY: value },
        shortened: [], image_note: null, thumbnail: null,
      })),
    } });
  });
  await page.goto("/open");
  await page.getByLabel("Find a dataset").fill("Flight");
  await page.locator("aside").getByRole("button", { name: /Flight Delays/ }).click();
  await page.getByRole("button", { name: "1 missing", exact: true }).click();
  await expect(page.getByRole("button", { name: "Inspect row 3" })).toBeVisible();
  await page.getByRole("button", { name: "-1, 1 row", exact: true }).click();
  await expect(page.getByRole("button", { name: "Inspect row 1" })).toBeVisible();
  await page.getByRole("button", { name: "0, 2 rows", exact: true }).press("Enter");
  await expect(page.locator("tbody tr")).toHaveCount(2);
  await page.getByRole("button", { name: /^Def 2/ }).click();
  await expect(page.getByRole("status")).toHaveText("1 of 5 records");
  await page.getByRole("button", { name: "Inspect row 5" }).click();
  await expect(page.getByRole("dialog").getByText("0", { exact: true })).toBeVisible();
  await page.keyboard.press("Escape");
  await page.getByRole("button", { name: "Clear filters" }).click();
  await expect(page.locator("tbody tr")).toHaveCount(5);
  expect(reads).toBe(1);
});

test("a file selection keeps its edition and rejects another version in the response", async ({ page }) => {
  const source_url: string = "https://www.kaggle.com/datasets/zalando-research/fashionmnist";
  const pinned: string = source_url + "/versions/4";
  const requested: string[] = [];
  await page.route("**/api/preview", (route: Route): Promise<void> => {
    const input: { source_url: string; part?: string } = route.request().postDataJSON();
    requested.push(input.source_url);
    return route.fulfill({ json: {
      example: false, source_url, provider: "Kaggle", title: "Fashion-MNIST", kind: "fashion",
      license: "MIT", revision: input.part ? "5" : "4", part: input.part ?? null,
      parts: ["train.csv", "test.csv"], text_field: null, publisher_total: null,
      dataset_bytes: 2000000, file_bytes: null, archive_bytes: null, read_bytes: 321,
      sample_bytes: 0, elapsed_ms: 42, notice: null, rows: [],
    } });
  });
  await page.goto("/" + pinned.slice("https://".length));
  await expect(page.getByRole("link", { name: "Version 4" })).toHaveAttribute("href", pinned);
  // Draft edits must not change the dataset behind the current file picker.
  await page.getByLabel("Dataset URL").fill(source_url + "/versions/5");
  await page.getByRole("button", { name: "train.csv" }).click();
  await expect(page.getByRole("alert")).toContainText("did not match");
  await expect(page.getByLabel("Dataset URL")).toHaveValue(pinned);
  await expect(page.locator(".transfer")).toHaveCount(0);
  expect(requested).toEqual([pinned, pinned]);
});

test("JSONL keeps false, zero, null, empty text and absent fields distinct after filtering", async ({ page }) => {
  const source_url: string = "https://www.kaggle.com/datasets/archlegend/udm-l3-mss";
  const values: [string, string | null][] = [
    ["boolean", "false"], ["number", "0"], ["null", null], ["string", ""], ["missing", null],
  ];
  await page.route("**/api/preview", (route: Route): Promise<void> => route.fulfill({ json: {
    example: false, source_url, provider: "Kaggle", title: "Example lines", kind: "jsonl",
    license: "Apache 2.0", revision: "1", part: "example.jsonl", parts: ["example.jsonl"],
    text_field: "text", publisher_total: null, dataset_bytes: 5000000, file_bytes: 5000000,
    archive_bytes: null, read_bytes: 264144, sample_bytes: 262144, elapsed_ms: 300, notice: null,
    rows: values.map(([type, value]: [string, string | null], index: number) => ({
      index, shortened: [], image_note: null, thumbnail: null,
      cells: { text: `Line ${index + 1}`, ...(type === "missing" ? {} : { flag: value }) },
      value_types: { text: "string", ...(type === "missing" ? {} : { flag: type }) },
    })),
  } }));
  await page.goto("/www.kaggle.com/datasets/archlegend/udm-l3-mss/versions/1");
  const chart: Locator = page.getByRole("group", { name: "Filter by flag" });
  for (const [label, number, value] of [
    ["Boolean", 1, "false"], ["Number", 2, "0"], ["Null", 3, "null"],
    ["Empty text", 4, "Empty text"], ["Missing field", 5, "Missing field"],
  ] as const) {
    await chart.getByRole("button", { name: new RegExp(`^${label} 1`) }).press("Enter");
    await expect(page.locator("tbody tr")).toHaveCount(1);
    await page.getByRole("button", { name: `Inspect row ${number}` }).click();
    await expect(page.locator("dialog .json_fields dd").last()).toHaveText(value);
    await page.keyboard.press("Escape");
  }
  await page.getByRole("button", { name: "Clear filters" }).click();
  await page.getByLabel("Measure text field").selectOption("flag");
  await expect(page.locator(".text_ranges button:enabled")).toHaveAccessibleName("0 characters, 1 row");
  await page.locator(".text_ranges button:enabled").click();
  await expect(page.getByRole("button", { name: "Inspect row 4" })).toBeVisible();
});

test("Parquet applies just the requested columns and rows and rejects mismatched results", async ({ page }) => {
  const source_url: string = "https://www.kaggle.com/datasets/arimancy/observed-weather-us-flights";
  const part: string = "flights_weather_recent_24mo.parquet";
  type projection = { columns: string[]; start_row: number; row_count: number };
  const custom: projection = { columns: ["cancelled", "delay"], start_row: 998, row_count: 3 };
  const requests: (projection | undefined)[] = [];
  await page.route("**/api/preview", async (route: Route): Promise<void> => {
    const body: { parquet?: projection } = route.request().postDataJSON();
    requests.push(body.parquet);
    const selection: projection = requests.length === 2 ? custom :
      { columns: ["carrier", "delay"], start_row: 1, row_count: 3 };
    await route.fulfill({ json: {
      example: false, source_url, provider: "Kaggle", title: "Flight sample", kind: "parquet",
      part, parts: [part], revision: "2", license: "CC BY 4.0", text_field: null, publisher_total: 1000,
      dataset_bytes: 500000, file_bytes: 300000, archive_bytes: null, read_bytes: 2200,
      sample_bytes: 1300, elapsed_ms: 100, notice: null,
      parquet: { selection, group_count: 2, groups_read: [requests.length === 2 ? 2 : 1],
        index_bytes: 700, expanded_bytes: 4000, fields: { carrier: "text", delay: "number", cancelled: "boolean" } },
      rows: ["0.012", "0.014", null].map((delay: string | null, i: number) => ({
        index: selection.start_row - 1 + i, shortened: [], thumbnail: null, image_note: null,
        cells: requests.length === 2 ? { cancelled: "false", delay } : { carrier: "Air", delay },
      })),
    } });
  });
  await page.goto("/www.kaggle.com/datasets/arimancy/observed-weather-us-flights/versions/2");
  const edit: Locator = page.getByRole("button", { name: /Edit sample/ });
  const apply: Locator = page.getByRole("button", { name: "Apply sample" });
  await edit.press("Enter");
  await page.getByRole("button", { name: "Clear columns" }).click();
  await expect(apply).toBeDisabled();
  for (const name of custom.columns) {
    await page.getByLabel("Search columns").fill(name);
    await page.getByRole("checkbox", { name, exact: true }).press("Space");
  }
  await page.getByLabel("Start row").fill("999");
  await expect(apply).toBeDisabled();
  await page.getByLabel("Start row").fill("998");
  await apply.click();
  await expect(page.getByRole("button", { name: "Inspect row 998" })).toBeVisible();
  expect(requests).toEqual([undefined, custom]);
  await expect(page.locator(".histogram button:enabled")).toHaveCount(2);
  await page.locator(".histogram button:enabled").first().click();
  await expect(page.locator("tbody tr")).toHaveCount(1);
  await expect(page.locator("tbody")).toContainText("0.012");
  await edit.click();
  await page.getByLabel("Start row").fill("901");
  await apply.click();
  await expect(page.getByText(/did not match the requested dataset/)).toBeVisible();
  await expect(page.locator("tbody tr")).toHaveCount(0);
});

test("plain text keeps whitespace, complete lines and source numbers across both views", async ({ page }) => {
  const source_url: string = "https://huggingface.co/datasets/roneneldan/TinyStories";
  const lines: string[] = ["Hello", "", " \t", "é", "  <b>Literal</b>"];
  let reads: number = 0;
  await page.route("**/api/preview", async (route: Route): Promise<void> => {
    reads++;
    await route.fulfill({ json: {
      example: false, source_url, provider: "Hugging Face", title: "Example", kind: "plain_text",
      license: "cdla-sharing-1.0", revision: "e".repeat(40), part: "demo.txt", parts: ["demo.txt"],
      text_field: "text", publisher_total: null, dataset_bytes: 500000, file_bytes: 400000,
      archive_bytes: null, read_bytes: 66536, sample_bytes: 65536, elapsed_ms: 125, notice: null,
      rows: lines.map((text: string, index: number) => ({
        index, cells: { text }, shortened: [], image_note: null, thumbnail: null,
      })),
    } });
  });
  await page.goto("/huggingface.co/datasets/roneneldan/TinyStories");
  await expect(page.locator(".source_line")).toHaveCount(5);
  await expect(page.locator(".source_line b")).toHaveCount(0);
  await page.getByRole("button", { name: /^Blank 2/ }).press("Enter");
  await expect(page.locator(".source_line")).toHaveCount(2);
  await page.getByRole("button", { name: "Inspect line 3" }).click();
  await expect(page.getByRole("dialog")).toContainText("2 characters");
  await page.getByText("Show spaces and tabs").click();
  await expect(page.locator("dialog details .full_line")).toHaveText("·→");
  await page.keyboard.press("Escape");
  await page.getByRole("button", { name: /^Table/ }).click();
  await expect(page.locator("tbody tr")).toHaveCount(2);
  await expect(page.locator("tbody tr").first()).toContainText("Blank line");
  await expect(page.locator("tbody tr").first().locator("td").nth(2)).toHaveText("0");
  await page.getByRole("button", { name: "Clear filters" }).click();
  await page.getByLabel("Filter records").fill("literal");
  await page.getByRole("button", { name: "Inspect line 5" }).click();
  await expect(page.locator("dialog .full_line[dir]")).toHaveJSProperty("textContent", lines[4]);
  await expect(page.locator("dialog .full_line b")).toHaveCount(0);
  expect(reads).toBe(1);
});

test("unlisted datasets show searchable file metadata with partial coverage and no record requests", async ({ page }) => {
  let reads: number = 0;
  await page.route("**/api/preview", async (route: Route): Promise<void> => {
    reads++;
    await route.fulfill({ json: {
      example: false, source_url: "https://www.kaggle.com/datasets/sample/public-data",
      provider: "Kaggle", title: "public-data", kind: "listing", license: "Unspecified", revision: "7",
      part: null, parts: [], text_field: null, publisher_total: null, dataset_bytes: 500000,
      file_bytes: null, archive_bytes: null, read_bytes: 4100, sample_bytes: 0, elapsed_ms: 50,
      listing: { partial: true, files: [{ name: "notes.txt", size: 4900 }, { name: "a.csv", size: 1200 }] },
      rows: [], notice: "Only public file metadata was read.",
    } });
  });
  await page.goto("/www.kaggle.com/datasets/sample/public-data/versions/7");
  await expect(page.getByText(/Partial list/)).toBeVisible();
  await expect(page.getByRole("table", { name: "Live preview" })).toHaveCount(0);
  await page.getByLabel("File extension").selectOption("txt");
  await expect(page.locator("tbody tr")).toHaveCount(1);
  await expect(page.locator("tbody tr")).toContainText("notes.txt");
  await page.getByLabel("Find a file").fill("absent");
  await expect(page.getByText(/No matching files/)).toBeVisible();
  expect(reads).toBe(1);
});
