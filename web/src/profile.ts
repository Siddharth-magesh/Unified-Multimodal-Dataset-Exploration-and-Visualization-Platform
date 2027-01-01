import { amber, colors, type bin, type group } from "./charts";
import type { live_preview, live_record } from "./preview";

// The reviewed schemas distinguish measurements from numeric identifiers.
const categories: string[] = [
  "island", "species", "sex", "AIRLINE", "ORIGIN_AIRPORT", "DESTINATION_AIRPORT",
  "class", "Rating", "Department Name", "format", "audience",
];
const measures: string[] = [
  "body_mass_g", "bill_length_mm", "bill_depth_mm", "flipper_length_mm",
  "DEPARTURE_DELAY", "ARRIVAL_DELAY", "DISTANCE", "AIR_TIME",
];
export const coverage: string = "Text coverage";
export const availability: string = "Image availability";
export const characters: string = "Characters";

export type profile_fields = { categories: string[]; measures: string[]; columns: string[] };
function automatic_profile(data: live_preview, fields: Record<string, string>, columns: string[]): profile_fields {
  const numbers: string[] = [];
  const lengths: string[] = [];
  const rank: Map<string, number> = new Map();
  for (const name of columns) {
    const kind: string = fields[name]!;
    const values: string[] = data.rows.flatMap((row: live_record): string[] => {
      const value: string | null | undefined = Object.hasOwn(row.cells, name) ? row.cells[name] : null;
      return value == null || value === "" ? [] : [value];
    });
    const distinct: number = new Set(values).size;
    const numeric: boolean = kind === "number" || kind === "integer";
    if (numeric && values.length && values.every((v: string): boolean => Math.abs(Number(v)) <= Number.MAX_SAFE_INTEGER)) {
      numbers.push(name);
    }
    if (name !== data.images?.field && kind === "text" && values.some((v: string): boolean => v.length > 30)) lengths.push(name);
    // Repeated labels make more useful categories than IDs or long passages.
    const score: number = !distinct ? 1000 : distinct === 1 ? 300 : distinct === values.length ? 200 : distinct;
    rank.set(name, score + (numeric ? 120 : 0) + (["object", "array"].includes(kind) ? 350 : 0));
  }
  const groups: string[] = [...columns].sort((a: string, b: string): number => rank.get(a)! - rank.get(b)!);
  if (data.images) {
    const caption: string | null | undefined = data.images.caption_field;
    const preferred: string = data.images.mode === "files" ? "Format" :
      caption && (rank.get(caption) ?? 200) < 200 ? caption : availability;
    groups.push(availability);
    groups.unshift(...groups.splice(groups.indexOf(preferred), 1));
  }
  return { categories: groups, measures: [...numbers, ...lengths], columns };
}

export function text_metric(data: live_preview, key: string): boolean {
  if (data.listing && data.kind !== "plain_text") {
    return (data.detected_fields ?? data.parquet?.fields)?.[key] === "text";
  }
  return key === characters || data.kind === "jsonl";
}

export function profile(data: live_preview): profile_fields {
  if (data.detected_fields) return automatic_profile(data, data.detected_fields, Object.keys(data.detected_fields));
  if (data.kind === "plain_text") {
    return { categories: ["Line content"], measures: [characters], columns: ["text", characters] };
  }
  if (data.parquet) {
    const { fields, selection }: NonNullable<live_preview["parquet"]> = data.parquet;
    const columns: string[] = selection.columns;
    if (data.listing) return automatic_profile(data, fields, columns);
    const numbers: string[] = columns.filter((key: string): boolean =>
      fields[key] === "integer" || fields[key] === "number");
    const labels: string[] = columns.filter((key: string): boolean => !numbers.includes(key));
    return { categories: labels.length ? labels : columns, measures: numbers, columns };
  }
  if (data.kind === "jsonl") {
    const fields: string[] = [...new Set(data.rows.flatMap((row: live_record): string[] => Object.keys(row.cells)))];
    const text_fields: string[] = fields.filter((key: string): boolean =>
      data.rows.some((row: live_record): boolean => row.value_types?.[key] === "string"));
    // Start with a field that has more than one observed type when possible.
    const varied: string | undefined = fields.find((key: string): boolean =>
      new Set(data.rows.map((row: live_record): string => field_type(row, key))).size > 1);
    const first: string = varied ?? fields.find((key: string): boolean => key !== data.text_field) ?? fields[0]!;
    return {
      categories: [first, ...fields.filter((key: string): boolean => key !== first)],
      measures: [data.text_field!, ...text_fields.filter((key: string): boolean => key !== data.text_field)],
      columns: [data.text_field!, characters],
    };
  }
  const present: (key: string) => boolean = (key: string): boolean => Object.hasOwn(data.rows[0]!.cells, key);
  const groups: string[] = categories.filter(present);
  const numbers: string[] = measures.filter(present);
  if (data.text_field) groups.push(coverage);
  if (data.kind === "paired") groups.push(availability);
  const columns: string[] = data.text_field ? [data.text_field, characters] :
    data.kind === "fashion" ? ["class", "label"] :
    ["species", "island", "sex", "body_mass_g", "AIRLINE", "FLIGHT_NUMBER",
      "ORIGIN_AIRPORT", "DESTINATION_AIRPORT", "DEPARTURE_DELAY"].filter(present);
  return { categories: groups, measures: data.text_field ? [characters] : numbers, columns };
}

export function display(field: string): string {
  if (field === "imgId") return "Image ID";
  return field.replaceAll("_", " ").toLowerCase().replace(/^./, (c: string): string => c.toUpperCase());
}

export function field_type(row: live_record, key: string): string {
  if (!row.value_types || !Object.hasOwn(row.value_types, key)) return "Missing field";
  const kind: string = row.value_types[key]!;
  if (kind === "string") return row.cells[key] === "" ? "Empty text" : "Text";
  return display(kind);
}

export function field_value(row: live_record, key: string): string {
  if (!Object.hasOwn(row.cells, key)) return "Missing field";
  const value: string | null = row.cells[key]!;
  if (value === null) return "null";
  if (value === "") return "Empty text";
  return value.trim() ? value : JSON.stringify(value);
}

export function text_state(row: live_record, field: string): string {
  if (row.shortened.includes(field)) return "Shortened";
  if (row.value_types) return row.value_types[field] === "string" ? "Complete" : "Missing";
  return row.cells[field]?.trim() ? "Complete" : "Missing";
}

export function length_of(row: live_record, field: string, plain: boolean = false): number | null {
  if (plain) return [...row.cells[field]!].length;
  return text_state(row, field) === "Complete" ? [...row.cells[field]!].length : null;
}

export function image_state(row: live_record): string {
  if (row.thumbnail) return "Available";
  if (row.image_note === "No image reference") return "No reference";
  return row.image_note?.startsWith("Not loaded") ? "Not loaded" : "Unavailable";
}

export type grouped_rows = { groups: group[]; membership: Map<number, number>; heading?: string };

export function group_rows(data: live_preview, field: string): grouped_rows {
  const kind: string | undefined = (data.detected_fields ?? data.parquet?.fields)?.[field];
  const long_text: boolean = !!data.listing && !!kind && data.rows.some((row: live_record): boolean =>
    (row.cells[field]?.length ?? 0) > 96);
  if ((data.kind === "jsonl" && (!data.detected_fields || ["array", "mixed", "object"].includes(kind ?? ""))) ||
      long_text) {
    const groups: group[] = [];
    const membership: Map<number, number> = new Map();
    for (const row of data.rows) {
      const label: string = row.value_types ? field_type(row, field) :
        row.cells[field] === null ? "Null" : row.cells[field] === "" ? "Empty text" : display(kind!);
      let index: number = groups.findIndex((item: group): boolean => item.label === label);
      if (index === -1) {
        index = groups.length;
        const color: string = label === "Missing field" ? amber : colors[index] ?? "#516376";
        groups.push({ label, count: 0, color });
      }
      groups[index]!.count++;
      membership.set(row.index, index);
    }
    return { groups, membership, heading: "Field types" };
  }
  if (data.kind === "plain_text") {
    const membership: Map<number, number> = new Map();
    const groups: group[] = [
      { label: "Text", count: 0, color: colors[0]! },
      { label: "Blank", count: 0, color: amber },
    ];
    for (const row of data.rows) {
      const index: number = row.cells.text!.trim() ? 0 : 1;
      groups[index]!.count++;
      membership.set(row.index, index);
    }
    return { groups, membership };
  }
  const buckets: Map<string, number[]> = new Map();
  const missing: number[] = [];
  const shortened: number[] = [];
  for (const row of data.rows) {
    const key: string = field === coverage ? data.text_field ?? "" : field;
    const status: string = field === availability ? "Complete" :
      data.detected_fields ? !Object.hasOwn(row.cells, key) || row.cells[key] == null ? "Missing" : "Complete" :
      data.parquet && row.cells[key] !== null ? "Complete" : text_state(row, key);
    if (status === "Missing") missing.push(row.index);
    else if (status === "Shortened") shortened.push(row.index);
    else {
      const value: string = field === coverage ? status : field === availability ? image_state(row) :
        data.parquet || data.detected_fields ? field_value(row, key) : row.cells[key]!;
      const members: number[] = buckets.get(value) ?? [];
      members.push(row.index);
      buckets.set(value, members);
    }
  }
  const membership: Map<number, number> = new Map();
  const groups: group[] = [];
  const add: (label: string, ids: number[], color: string) => void = (label: string, ids: number[], color: string): void => {
    for (const id of ids) membership.set(id, groups.length);
    groups.push({ label, count: ids.length, color });
  };
  const entries: [string, number[]][] = [...buckets].sort((a, b): number => b[1].length - a[1].length);
  const limit: number = entries.length > 6 ? 5 : 6;
  for (const [label, ids] of entries.slice(0, limit)) add(label, ids, colors[groups.length]!);
  if (entries.length > limit) add("Other values", entries.slice(limit).flatMap(([, ids]) => ids), "#687991");
  if (shortened.length) add("Shortened", shortened, "#8862a9");
  if (field !== availability) add("Missing", missing, amber);
  return { groups, membership };
}

export type distribution = {
  bins: bin[];
  membership: Map<number, number>;
  missing: number;
  excluded: number;
};

export function measure_rows(data: live_preview, field: string): distribution {
  const values: Map<number, number> = new Map();
  const membership: Map<number, number> = new Map();
  let missing: number = 0;
  let excluded: number = 0;
  const text: boolean = text_metric(data, field);
  const key: string = field === characters && data.kind !== "jsonl" ? data.text_field! : field;
  for (const row of data.rows) {
    const plain: boolean = data.kind === "plain_text";
    const absent: boolean = !Object.hasOwn(row.cells, key) || row.cells[key] == null || row.cells[key] === "";
    const state: string = plain ? "Complete" : data.detected_fields && !text ?
      (absent ? "Missing" : "Complete") : text_state(row, key);
    const value: number = text ? length_of(row, key, plain) ?? NaN : Number(row.cells[key]);
    if (state === "Missing") {
      missing++;
      membership.set(row.index, -1);
    } else if (state !== "Complete" || !Number.isFinite(value)) excluded++;
    else values.set(row.index, value);
  }
  const bins: bin[] = [];
  if (values.size) {
    const smallest: number = Math.min(...values.values());
    const largest: number = Math.max(...values.values());
    // Measurements can have more than one decimal place. Compare the
    // original values against shared edges so the label and filter always agree.
    if ((data.parquet || data.detected_fields) && smallest !== largest && ![...values.values()].every(Number.isInteger)) {
      const edges: number[] = [smallest];
      for (let i: number = 1; i < 8; i++) {
        const edge: number = Number((smallest + (largest - smallest) * i / 8).toPrecision(5));
        if (edge > edges.at(-1)! && edge < largest) edges.push(edge);
      }
      edges.push(largest);
      for (let i: number = 1; i < edges.length; i++) {
        const low: number = edges[i - 1]!;
        const high: number = edges[i]!;
        const label: string = i === edges.length - 1 ? `${low} to ${high}` : `${low} to <${high}`;
        bins.push({ low, high, label, count: 0 });
      }
      for (const [id, value] of values) {
        const i: number = bins.findIndex((bucket: bin, index: number): boolean =>
          value < bucket.high || index === bins.length - 1);
        membership.set(id, i);
        bins[i]!.count++;
      }
      return { bins, membership, missing, excluded };
    }
    if ((data.parquet || data.detected_fields) && smallest === largest) {
      bins.push({ low: smallest, high: largest, label: String(smallest), count: values.size });
      for (const id of values.keys()) membership.set(id, 0);
      return { bins, membership, missing, excluded };
    }
    const precision: number = [...values.values()].every(Number.isInteger) ? 1 : 10;
    const step: number = Math.max(1, Math.ceil(((largest - smallest) * precision + 1) / 8));
    const start: number = Math.round(smallest * precision);
    const size: number = Math.floor((Math.round(largest * precision) - start) / step) + 1;
    for (let i: number = 0; i < size; i++) {
      const low: number = (start + i * step) / precision;
      const high: number = (start + (i + 1) * step) / precision;
      const last: number = (start + (i + 1) * step - 1) / precision;
      const label: string = (low === last ? String(low) : `${low}–${last}`) + (text ? " characters" : "");
      bins.push({ low, high, label, count: 0 });
    }
    for (const [id, value] of values) {
      const i: number = Math.floor((Math.round(value * precision) - start) / step);
      membership.set(id, i);
      bins[i]!.count++;
    }
  }
  return { bins, membership, missing, excluded };
}
