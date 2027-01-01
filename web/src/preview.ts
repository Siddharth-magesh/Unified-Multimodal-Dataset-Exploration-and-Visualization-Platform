import { z } from "zod";
import { useEffect, useRef, useState, type RefObject } from "react";

// Validate responses without runtime code generation under the local content policy.
z.config({ jitless: true });

export const examples: Record<"Hugging Face" | "Kaggle", string> = {
  "Hugging Face": "https://huggingface.co/datasets/mosaic-demo/support-topics",
  Kaggle: "https://www.kaggle.com/datasets/mosaic-demo/support-topics",
};

const attachment_schema = z.object({
  image: z.enum(["receipt", "payment", "parcel"]).nullable(),
  caption: z.string(),
});
const row_schema = z.object({
  request_id: z.string(),
  submitted_on: z.iso.date(),
  text: z.string(),
  topic: z.enum(["Billing", "Delivery"]).nullable(),
  attachments: z.array(attachment_schema),
});
const preview_schema = z.object({
  example: z.literal(true),
  provider: z.enum(["Hugging Face", "Kaggle"]),
  source_url: z.string(),
  revision: z.int().positive(),
  split: z.enum(["training", "test"]).nullable(),
  publisher_total: z.int().nonnegative().nullable(),
  rows: z.array(row_schema).max(100),
});
const failure_schema = z.object({ detail: z.string(), retryable: z.boolean() });

export const source_schema = z.object({
  source_url: z.url({ protocol: /^https$/, hostname: /^(huggingface\.co|www\.kaggle\.com)$/ }),
  provider: z.enum(["Hugging Face", "Kaggle"]),
  title: z.string(),
  kind: z.enum(["table", "text", "fashion", "paired", "metadata", "jsonl", "parquet", "plain_text", "listing"]),
});
const json_kind = z.enum(["string", "number", "boolean", "array", "object", "null"]);
const live_row_schema = z.object({
  index: z.int().nonnegative(),
  cells: z.record(z.string(), z.string().nullable()),
  value_types: z.record(z.string(), json_kind).nullish(),
  shortened: z.array(z.string()),
  image_path: z.string().min(1).max(160).nullish(),
  thumbnail: z.string().regex(/^[A-Za-z0-9+/]+=*$/).nullable(),
  image_note: z.string().nullable(),
  width: z.int().positive().nullish(),
  height: z.int().positive().nullish(),
});
const parquet_selection_schema = z.object({
  columns: z.array(z.string().min(1).max(160)).min(1).max(4),
  start_row: z.int().positive(),
  row_count: z.int().min(1).max(100),
});
const parquet_schema = z.object({
  fields: z.record(z.string(), z.enum(["text", "integer", "number", "boolean", "date", "timestamp"])),
  selection: parquet_selection_schema,
  group_count: z.int().positive(),
  groups_read: z.array(z.int().positive()).min(1).max(2),
  index_bytes: z.int().positive(),
  expanded_bytes: z.int().positive().max(32 * 1024 * 1024),
});
export type parquet_details = z.infer<typeof parquet_schema>;
export type parquet_selection = z.infer<typeof parquet_selection_schema>;
export const gallery_part: string = "@images";
export const bundle_part: string = "@bundle";
const member_format = z.enum(["txt", "csv", "tsv", "jsonl", "dat"]);
const archive_schema = z.object({
  directory_id: z.string().regex(/^[a-f0-9]{64}$/),
  members: z.array(z.object({
    name: z.string().min(1).max(160), size: z.int().nonnegative(), packed_bytes: z.int().nonnegative(),
    format: member_format.nullish(), reason: z.string().nullish(),
  })).min(1).max(2048),
  index_bytes: z.int().positive().max(262144 + 52),
  attempted_member: z.string().nullish(),
  attempted_bytes: z.int().nonnegative().default(0),
});
export type zip_listing = z.infer<typeof archive_schema>;
export type zip_member = zip_listing["members"][number];
export type zip_selection = { name: string; directory_id: string };

const listing_schema = z.object({
  files: z.array(z.object({
    name: z.string().min(1).max(512), size: z.int().nonnegative(),
    format: z.enum(["txt", "csv", "tsv", "jsonl", "parquet", "zip", "gzip", "image"]).nullish(), reason: z.string().nullish(),
  })).max(100),
  terms: z.enum(["cc0-1.0", "cc-by-4.0"]).nullish(),
  attempted_part: z.string().nullish(),
  attempted_bytes: z.int().nonnegative().default(0),
  partial: z.boolean(),
  bundle: z.boolean().default(false),
  gallery: z.boolean().default(false),
});
export type file_listing = z.infer<typeof listing_schema>;
export type listed_file = file_listing["files"][number];
const live_base = source_schema.extend({
  kind: source_schema.shape.kind.or(z.literal("archive")),
  listing: listing_schema.nullish(),
  images: z.object({
    mode: z.enum(["files", "linked"]), field: z.string().min(1).max(160),
    caption_field: z.string().nullish(), read_bytes: z.int().nonnegative(),
  }).nullish(),
  detected_fields: z.record(z.string(), z.enum(["text", "number", "integer", "date", "timestamp",
    "boolean", "mixed", "array", "object", "empty"])).nullish(),
  parquet: parquet_schema.nullish(),
  example: z.literal(false),
  license: z.string(),
  revision: z.string(),
  part: z.string().nullable(),
  parts: z.array(z.string()),
  text_field: z.string().nullable(),
  dataset_bytes: z.int().nonnegative().nullable(),
  file_bytes: z.int().nonnegative().nullable(),
  archive_bytes: z.int().positive().nullable(),
  archive: archive_schema.nullish(),
  compression: z.object({
    method: z.enum(["zip", "gzip"]),
    member: z.string().min(1).max(160),
    format: member_format,
    index_bytes: z.int().nonnegative().max(262144 + 8192),
    expanded_bytes: z.int().positive().max(1048576),
  }).nullish(),
  publisher_total: z.int().nonnegative().nullable(),
  read_bytes: z.int().nonnegative().max(10 * 1024 * 1024),
  sample_bytes: z.int().nonnegative(),
  elapsed_ms: z.int().nonnegative(),
  rows: z.array(live_row_schema).max(100),
  notice: z.string().nullable(),
});
function valid_picture(row: live_record, field: string, part: string, files: listed_file[], partial: boolean): boolean {
  const path: string | null | undefined = row.image_path;
  if (!path) return !row.thumbnail;
  const reference: string | null | undefined = row.cells[field];
  if (!reference || !/^[a-zA-Z0-9_ ./-]+$/.test(path) || path.includes("..")) return false;
  const folder: string = part.slice(0, part.lastIndexOf("/") + 1);
  if (path !== reference && path !== folder + reference.replace(/^\.\//, "")) return false;
  return partial || files.some((file: listed_file): boolean => file.name === path);
}

function valid_archive(data: z.infer<typeof live_base>, file: listed_file): boolean {
  const { archive, compression, archive_bytes } = data;
  if (!archive || !archive_bytes || data.images || data.parquet || data.publisher_total !== null ||
      file.format !== "zip" || file.size !== archive_bytes || archive.index_bytes >= file.size ||
      new Set(archive.members.map((m: zip_member): string => m.name.toLowerCase())).size !== archive.members.length) {
    return false;
  }
  const selected: zip_member | undefined = archive.members.find((m: zip_member): boolean =>
    m.name === (compression?.member ?? archive.attempted_member) && !!m.format && !m.reason);
  if (data.kind === "archive") {
    const read: number = archive.index_bytes + archive.attempted_bytes;
    return !compression && !data.sample_bytes && !data.rows.length && !data.detected_fields && !data.text_field &&
      read <= data.read_bytes && read < archive_bytes && (archive.attempted_member ? !!selected : !archive.attempted_bytes);
  }
  return !!selected && !archive.attempted_member && !archive.attempted_bytes && compression?.method === "zip" &&
    selected.format === compression.format && compression.index_bytes > archive.index_bytes &&
    compression.expanded_bytes <= selected.size / 2 && data.sample_bytes <= selected.packed_bytes / 2;
}

const live_schema = live_base.refine((data: z.infer<typeof live_base>): boolean => {
  const pictures: listed_file[] = data.listing?.files.filter((f: listed_file): boolean =>
    f.format === "image" && !f.reason) ?? [];
  if (!!data.listing?.gallery !== !!pictures.length || (pictures.length && !data.listing?.terms)) return false;
  if (data.images) {
    const { field, read_bytes } = data.images;
    if (!data.listing?.terms || !["table", "jsonl", "parquet"].includes(data.kind) ||
        !data.rows.every((row: live_record): boolean =>
          valid_picture(row, field, data.part ?? "", pictures, !!data.listing?.partial)) ||
        !data.rows.some((row: live_record): boolean => Object.hasOwn(row.cells, field)) ||
        !data.rows.every((row: live_record, i: number): boolean => row.thumbnail ?
          i < 12 && read_bytes > 0 && !!row.cells[field] && !!row.image_path && !row.image_note &&
          !!row.width && !!row.height && row.width * row.height <= 1048576 :
          !!row.image_note && !row.width && !row.height)) return false;
  } else if (data.listing && data.rows.some((row: live_record): boolean =>
    !!(row.image_note || row.thumbnail || row.image_path || row.width || row.height))) return false;
  if ((data.listing?.bundle && (data.provider !== "Kaggle" || data.listing.partial || !data.listing.terms)) ||
      (data.archive && !data.listing) || (data.kind === "archive" && !data.archive)) return false;
  if (data.kind === "listing") {
    return !!data.listing && !data.archive && !data.compression && !data.archive_bytes && !data.parquet && !data.detected_fields && !data.rows.length && !data.parts.length &&
      data.listing.attempted_bytes <= data.read_bytes &&
      (!data.listing.attempted_part || (data.listing.bundle && data.listing.attempted_part === bundle_part) || data.listing.files.some((f: listed_file): boolean =>
        f.name === data.listing?.attempted_part)) &&
      data.part === null && data.sample_bytes === 0 && data.file_bytes === null && data.publisher_total === null;
  }
  const listing: file_listing | null | undefined = data.listing;
  const compression: typeof data.compression = data.compression;
  const index_bytes: number = data.parquet?.index_bytes ?? compression?.index_bytes ?? 0;
  if (compression) {
    if (data.parquet || !data.part || !data.file_bytes || !data.archive_bytes || data.sample_bytes <= 0 ||
        data.sample_bytes > 65536 || data.sample_bytes + index_bytes >= data.archive_bytes ||
        data.sample_bytes + index_bytes > data.read_bytes || (compression.method === "gzip") !== (index_bytes === 0) ||
        (listing && compression.expanded_bytes > (compression.format === "jsonl" ? 262144 : 65536))) return false;
    if (!listing && (data.provider !== "Kaggle" || compression.method !== "zip" ||
        compression.member !== data.part || compression.format !== "csv")) return false;
  } else if (listing && data.archive_bytes && !data.archive) return false;
  if (listing) {
    const files: listed_file[] = data.part === bundle_part && listing.bundle && data.archive ?
      [{ name: bundle_part, size: data.archive_bytes ?? 0, format: "zip" }] :
      listing.files.filter((file: listed_file): boolean => !!file.format && file.format !== "image" && !file.reason);
    if (data.sample_bytes + index_bytes + (data.images?.read_bytes ?? 0) > data.read_bytes) return false;
    if (data.images?.mode === "files" && !data.archive) {
      return data.kind === "table" && data.images.field === "File" && data.part === gallery_part &&
        data.parts.length === 1 && data.parts[0] === gallery_part && !!data.detected_fields &&
        !listing.attempted_bytes && !listing.attempted_part && !data.parquet && !compression &&
        !data.sample_bytes && !data.file_bytes && !data.publisher_total && !!pictures.length &&
        data.rows.length === pictures.length && data.rows.every((row: live_record, i: number): boolean =>
          row.index === i && row.image_path === pictures[i]?.name && row.cells.File === row.image_path &&
          row.cells.Bytes === String(pictures[i]?.size));
    }
    const file: listed_file | undefined = files.find((entry: listed_file): boolean => entry.name === data.part);
    if (!listing.terms || listing.attempted_part || listing.attempted_bytes || !file?.format ||
        file.size !== data.file_bytes ||
        files.length !== data.parts.length || files.some((entry: listed_file, i: number): boolean =>
          entry.name !== data.parts[i])) return false;
    if (data.archive && !valid_archive(data, file)) return false;
    if (data.kind === "archive") return true;
    if (!data.rows.length || data.sample_bytes <= 0 || data.sample_bytes + index_bytes >= (data.archive_bytes ?? file.size)) return false;
    if (file.format === "zip" || file.format === "gzip") {
      if (compression?.method !== file.format || file.size !== data.archive_bytes) return false;
    } else if (compression && (data.provider !== "Kaggle" || compression.member !== file.name ||
        compression.method !== "zip" || compression.format !== file.format || compression.expanded_bytes >= file.size)) {
      return false;
    }
    const format: string = compression?.format ?? file.format;
    const views: Record<string, string> = { csv: "table", tsv: "table", dat: "table", txt: "plain_text", jsonl: "jsonl", parquet: "parquet" };
    if (data.kind !== views[format]) return false;
    if (data.kind === "table" || data.kind === "jsonl") {
      const fields: string[] = Object.keys(data.detected_fields ?? {});
      if (!fields.length || fields.length > 128 || data.text_field || data.publisher_total !== null ||
          data.sample_bytes > (data.kind === "jsonl" ? 262144 : 65536) ||
          !data.rows.every((row: live_record, i: number): boolean => row.index === i &&
            Object.keys(row.cells).every((key: string): boolean => Object.hasOwn(data.detected_fields!, key)) &&
            (data.kind === "jsonl" || Object.keys(row.cells).length === fields.length))) return false;
    } else if (data.detected_fields) return false;
  } else if (data.detected_fields) return false;
  if (data.kind === "plain_text") {
    return !data.parquet && data.text_field === "text" && !!data.file_bytes && !!data.part &&
      data.parts.includes(data.part) && (!!compression ||
        data.sample_bytes === (listing ? Math.min(65536, Math.floor(data.file_bytes / 2)) : 65536)) &&
      data.sample_bytes <= data.read_bytes && (!!listing || data.read_bytes < data.file_bytes) && data.publisher_total === null && data.rows.length > 0 &&
      data.rows.every((row: live_record, i: number): boolean => row.index === i &&
        typeof row.cells.text === "string" && !/[\r\n]/.test(row.cells.text) && !row.shortened.length);
  }
  if (data.kind === "parquet") {
    const info: parquet_details | null | undefined = data.parquet;
    if (!info || !data.part || !data.parts.includes(data.part) || !data.publisher_total || !data.file_bytes) return false;
    const { columns, start_row, row_count }: parquet_selection = info.selection;
    return data.sample_bytes > 0 && data.read_bytes >= info.index_bytes + data.sample_bytes &&
      (!!listing || data.read_bytes < data.file_bytes) && row_count === data.rows.length &&
      start_row + row_count - 1 <= data.publisher_total && new Set(columns).size === columns.length &&
      columns.every((key: string): boolean => Object.hasOwn(info.fields, key)) &&
      info.groups_read.every((group: number): boolean => group <= info.group_count) &&
      data.rows.every((row: live_record, i: number): boolean => row.index === start_row - 1 + i &&
        Object.keys(row.cells).length === columns.length &&
        columns.every((key: string): boolean => Object.hasOwn(row.cells, key)));
  }
  if (data.parquet) return false;
  if (data.kind !== "jsonl") return true;
  const text: string | null = data.text_field;
  return !!data.file_bytes && data.sample_bytes > 0 && data.sample_bytes <= data.read_bytes &&
    (!!listing || (!!text && data.read_bytes < data.file_bytes &&
      data.rows.some((row: live_record): boolean => row.value_types?.[text] === "string"))) &&
    data.rows.every((row: live_record, index: number): boolean => row.index === index && !!row.value_types &&
      Object.keys(row.cells).length === Object.keys(row.value_types).length &&
      Object.keys(row.cells).every((key: string): boolean =>
        Object.hasOwn(row.value_types!, key) && (row.cells[key] === null) === (row.value_types![key] === "null")));
});
const response_schema = z.discriminatedUnion("example", [preview_schema, live_schema]);
export type live_record = z.infer<typeof live_row_schema>;
export type live_source = z.infer<typeof source_schema>;
type live_response = z.infer<typeof live_schema>;
export type live_preview = live_response & { edition_url: string };
export type attachment = z.infer<typeof attachment_schema>;
export type message = z.infer<typeof row_schema>;
export type preview = z.infer<typeof preview_schema>;
export type split_name = preview["split"];
export type topic_name = "Billing" | "Delivery" | "Missing";
export type sample_row = message & { row_number: number; length: number };
export type selection = { source_url: string; split: split_name; part?: string; parquet?: parquet_selection; member?: zip_selection };
type preview_state =
  | { kind: "empty" }
  | { kind: "loading"; selection: selection }
  | { kind: "ready"; result: preview | live_preview }
  | { kind: "error"; selection: selection; detail: string; retryable: boolean };

export function initial_selection(): selection | null {
  const location: Location = window.location;
  if (location.pathname === "/open") return null;
  if (location.pathname === "/" && !location.search && !location.hash) {
    return { source_url: examples["Hugging Face"], split: "training" };
  }
  const path: string = location.pathname.slice(1) + location.search + location.hash;
  return { source_url: original_url("https://" + path), split: null };
}

export function original_url(value: string): string {
  if (/[?#@]/.test(value)) return "";
  const local_prefix: string = window.location.origin + "/";
  return value.startsWith(local_prefix) ? "https://" + value.slice(local_prefix.length) : value;
}

// The API identifies the dataset by its canonical address. Reconstruct the exact
// edition independently so a response for a different revision cannot be shown.
function edition_for(data: live_response, requested: string): string | null {
  const base: string = data.source_url;
  const revision: string = data.revision;
  if (data.provider === "Hugging Face") {
    if (!/^https:\/\/huggingface\.co\/datasets\/[\w.-]+\/[\w.-]+$/.test(base) ||
        !/^[a-f0-9]{40}$/.test(revision)) return null;
    const tree: string = `${base}/tree/${revision}`;
    if (requested === base || requested === tree) return tree;
    return requested === `${base}/commit/${revision}` ? requested : null;
  }
  if (!/^https:\/\/www\.kaggle\.com\/datasets\/[\w.-]+\/[\w.-]+$/.test(base) ||
      !/^[1-9]\d*$/.test(revision)) return null;
  const version: string = `${base}/versions/${revision}`;
  return requested === base || requested === version ? version : null;
}

async function fetch_preview(input: selection, signal: AbortSignal): Promise<preview_state> {
  const request_id: string = crypto.randomUUID();
  signal.addEventListener("abort", (): void => {
    void fetch(`/api/preview/${request_id}/cancel`, {
      method: "POST", keepalive: true, credentials: "omit",
    }).catch((): void => { /* The worker deadline still applies if the server is offline. */ });
  }, { once: true });
  const response: Response = await fetch("/api/preview", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    cache: "no-store",
    credentials: "omit",
    body: JSON.stringify({ ...input, request_id }),
    signal,
  });
  const content: unknown = await response.json();
  if (!response.ok) {
    return { kind: "error", selection: input, ...failure_schema.parse(content) };
  }
  const result: preview | live_response = response_schema.parse(content);
  const requested: string = input.source_url.trim().replace(/\/$/, "");
  if (result.example) {
    if (!input.parquet && !input.member && result.source_url === requested && requested === examples[result.provider] && result.split === input.split) {
      return { kind: "ready", result };
    }
  } else {
    const edition_url: string | null = edition_for(result, requested);
    const expected: parquet_selection | undefined = input.parquet;
    const actual: parquet_selection | undefined = result.parquet?.selection;
    const matches: boolean = !expected || (!!actual && actual.start_row === expected.start_row &&
      actual.row_count === expected.row_count && actual.columns.length === expected.columns.length &&
      actual.columns.every((key: string, i: number): boolean => expected.columns[i] === key));
    const overview: boolean = result.kind === "listing" && result.listing?.attempted_part === input.part;
    const member_matches: boolean = input.member ?
      !!input.part && input.part === result.part && input.member.directory_id === result.archive?.directory_id &&
        input.member.name === (result.compression?.member ?? result.archive.attempted_member) :
      !result.archive || (result.kind === "archive" && !result.archive.attempted_member);
    const automatic: boolean = !!result.listing && result.kind !== "listing" && !input.part;
    const gallery_choice: boolean = result.images?.mode === "files" && !!result.listing?.files.some(
      (file: listed_file): boolean => !!file.format && file.format !== "image" && !file.reason);
    if (edition_url && member_matches && (result.part !== bundle_part || input.part === bundle_part) &&
        (!automatic || (!result.listing?.partial && result.parts.length === 1 && !gallery_choice)) &&
        (overview || (matches && (!input.part || result.part === input.part)))) {
      return { kind: "ready", result: { ...result, edition_url } };
    }
  }
  return { kind: "error", selection: input, retryable: false,
    detail: "The response did not match the requested dataset, edition or selection. Reopen it from Datasets." };
}

type preview_controls = {
  state: preview_state;
  open: (value: selection | null) => void;
};

export function use_preview(initial: selection | null): preview_controls {
  const [state, set_state] = useState<preview_state>({ kind: "empty" });
  const active: RefObject<AbortController | null> = useRef<AbortController | null>(null);

  function open(input: selection | null): void {
    active.current?.abort();
    active.current = null;
    if (!input) {
      set_state({ kind: "empty" });
      return;
    }
    if (!input.source_url) {
      set_state({ kind: "error", selection: input, retryable: false,
        detail: "Use a dataset URL without credentials, query parameters or fragments." });
      return;
    }
    const controller: AbortController = new AbortController();
    active.current = controller;
    set_state({ kind: "loading", selection: input });
    const timer: number = window.setTimeout((): void => {
      if (active.current !== controller) return;
      controller.abort();
      active.current = null;
      set_state({ kind: "error", selection: input, retryable: true,
        detail: "The preview reached its 10 second limit. Try again." });
    }, 10_000);
    const finish: (next: preview_state) => void = (next: preview_state): void => {
      if (active.current !== controller) return;
      active.current = null;
      set_state(next);
    };
    controller.signal.addEventListener("abort", (): void => clearTimeout(timer), { once: true });
    void fetch_preview(input, controller.signal)
      .then(finish)
      .catch((reason: unknown): void => {
        if (controller.signal.aborted) return;
        const invalid: boolean = reason instanceof z.ZodError || reason instanceof SyntaxError;
        finish({ kind: "error", selection: input, retryable: true,
          detail: invalid ? "The preview response was incomplete. Try again."
            : "The preview could not be loaded. Check the server and try again." });
      })
      .finally((): void => clearTimeout(timer));
  }

  useEffect((): (() => void) => {
    open(initial);
    return (): void => active.current?.abort();
  }, [initial]);
  return { state, open };
}
