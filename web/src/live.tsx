import { useEffect, useMemo, useState, type ChangeEvent, type ReactElement } from "react";
import {
  ArrowDown, ArrowRight, ArrowUp, ArrowUpDown, BookOpen, Check, ChevronRight, Copy, Database, ExternalLink,
  ImageOff, Images, Info, Search, Table2, X,
} from "lucide-react";
import { JsonlFields, JsonlTerms } from "./jsonl";
import { Modal } from "./modal";
import { ParquetSample, ParquetTerms } from "./parquet";
import { bundle_part, type live_preview, type live_record, type selection, type zip_selection } from "./preview";
import { ArchiveFiles } from "./archive";
import { Breakdown, Histogram } from "./charts";
import { availability, characters, coverage, display, field_value, group_rows, length_of, measure_rows, profile, text_metric,
  type distribution, type grouped_rows, type profile_fields } from "./profile";
import { FileList } from "./file_list";
import { LineReader, LineDetail, TextCredit } from "./plain_text";
import "./live.css";
import "./text_views.css";

type choose = (input: selection | null) => void;

function bytes(value: number | null): string {
  if (value === null) return "Unknown";
  if (value < 1000) return `${value} B`;
  const power: number = Math.min(4, Math.floor(Math.log10(value) / 3));
  return `${(value / 1000 ** power).toFixed(2)} ${["B", "KB", "MB", "GB", "TB"][power]}`;
}

function SampleCredit({ data }: { data: live_preview }): ReactElement {
  const cc0: boolean = data.listing?.terms === "cc0-1.0";
  return <>Sample from <a href={data.source_url} target="_blank" rel="noreferrer">
    {data.source_url.split("/datasets/")[1]}</a> · <a href={cc0 ?
      "https://creativecommons.org/publicdomain/zero/1.0/" : "https://creativecommons.org/licenses/by/4.0/"}
      target="_blank" rel="noreferrer">{cc0 ? "CC0" : "CC BY 4.0"}</a></>;
}

function TransferInfo({ data, close }: { data: live_preview; close: () => void }): ReactElement {
  const archive: live_preview["compression"] = data.compression;
  const index_bytes: number = data.parquet?.index_bytes ?? archive?.index_bytes ?? data.archive?.index_bytes ?? 0;
  const checked: number = data.archive?.attempted_bytes ?? data.listing?.attempted_bytes ?? 0;
  const metadata_bytes: number = data.read_bytes - data.sample_bytes - index_bytes - (data.images?.read_bytes ?? 0) - checked;
  return (
    <Modal title="How much did MOSAIC read?" close={close}>
      <p>Counts include the response bodies MOSAIC read for this request. Network headers and earlier requests are excluded.</p>
      <dl>
        <dt>{data.parquet ? "Provider metadata" : "Metadata"}</dt>
        <dd>{metadata_bytes.toLocaleString()} bytes</dd>
        {!!checked && <><dt>File check</dt><dd>{checked.toLocaleString()} bytes</dd></>}
        {data.parquet && <><dt>Parquet index</dt><dd>{data.parquet.index_bytes.toLocaleString()} bytes</dd></>}
        {(archive?.index_bytes || data.archive) ? <><dt>ZIP headers and directory</dt><dd>{index_bytes.toLocaleString()} bytes</dd></> : null}
        <dt>{data.parquet ? "Selected columns" : archive ? "Archive sample" : "Sample"}</dt><dd>{data.sample_bytes.toLocaleString()} bytes</dd>
        {data.images && <><dt>Image files</dt><dd>{data.images.read_bytes.toLocaleString()} bytes</dd>
          {data.images.mode === "linked" && <><dt>Image field</dt><dd><bdi>{data.images.field}</bdi></dd></>}</>}
        <dt>Total read</dt><dd>{data.read_bytes.toLocaleString()} bytes</dd>
        {archive && <>
          <dt>Expanded in memory</dt><dd>{archive.expanded_bytes.toLocaleString()} bytes</dd>
          <dt>Data file</dt><dd><bdi>{archive.member}</bdi> · {archive.format.toUpperCase()}</dd>
          <dt>{archive.method.toUpperCase()} size</dt><dd>{data.archive_bytes!.toLocaleString()} bytes</dd>
          {archive.member === data.part && <><dt>Original file size</dt><dd>{data.file_bytes!.toLocaleString()} bytes</dd></>}
        </>}
        {data.archive && !archive && <><dt>ZIP size</dt><dd>{data.archive_bytes!.toLocaleString()} bytes</dd></>}
        {!data.archive && !archive && data.file_bytes !== null && <><dt>{data.kind === "plain_text" ? "Selected text file" : data.kind === "jsonl" ? "Selected JSONL file" : data.parquet ? "Selected Parquet file" : data.part?.toLowerCase().endsWith(".tsv") ? "Selected TSV" : "Selected CSV"}</dt><dd>{data.file_bytes.toLocaleString()} bytes</dd></>}
        {!data.archive && !archive && data.archive_bytes !== null && <><dt>File ZIP</dt><dd>{data.archive_bytes.toLocaleString()} bytes</dd></>}
        <dt>Version</dt><dd>{data.revision}</dd>
        <dt>Publisher</dt><dd>{data.source_url.split("/datasets/")[1]?.split("/")[0]}</dd>
        <dt>License</dt><dd>{data.license}</dd>
      </dl>
      {archive && <p>Only a portion of the archive was read. Expanded bytes are excluded from the transfer total.
        The preview keeps complete records and cannot verify the whole file’s checksum.</p>}
      {data.kind === "fashion" && <p>Fashion-MNIST by Zalando Research. Thumbnails show the original 28 × 28 layout.
        {" "}<a href="https://github.com/zalandoresearch/fashion-mnist/blob/master/LICENSE" target="_blank" rel="noreferrer">MIT license</a></p>}
      {data.kind === "paired" && data.provider === "Kaggle" &&
        <p>Prompt2Image by Yaroslav Isaienkov · CC0. The sample size includes the first 512 bytes of the index and the matching PNG files. Dimensions refer to the source picture.</p>}
      {data.kind === "paired" && data.provider === "Hugging Face" && <p>Synthetic Shapes by amirali1985 · MIT. The viewer provides a description and raster image in the same record. Dimensions refer to the preview.</p>}
      {!data.listing && data.provider === "Hugging Face" && data.kind === "table" &&
        <p>Palmer Penguins by Allison Horst, Alison Hill and Kristen Gorman · CC0. A JSON preview can exceed the size of a small CSV.</p>}
      {data.listing ? <>
        {data.kind === "archive" ? <p>Opening the directory reads ZIP information. A file check can also read
          part of a selected file. File sizes describe the full entries.</p> :
          data.part ? <p><SampleCredit data={data} />. Charts describe {data.images?.mode === "files" ? "the listed image sample" : <>the sample from <bdi>{data.archive ? archive?.member : data.part}</bdi></>}.</p> :
          <p>{data.listing.attempted_part ? data.notice : "Only listing information was requested."}</p>}
        {data.images && <p>For the first 12 rows, MOSAIC can read whole image files up to 600 KiB and 1,048,576 pixels each.
          The count includes failed reads. Thumbnails are resized to fit 320 × 320 pixels and stripped of metadata.
          Dimensions describe the original after rotation.</p>}
        {data.parquet && <ParquetTerms info={data.parquet} reviewed={false} />}
        {!!data.sample_bytes && !data.parquet && !archive && <p>Bytes 0–{(data.sample_bytes - 1).toLocaleString()}. A partial final record is left out.</p>}
      </> : data.kind === "plain_text" ? <p>Bytes 0–{(data.sample_bytes - 1).toLocaleString()} of the file.
        Only the first 100 complete lines can appear. A fragment at the byte limit is left out.</p> :
        data.parquet ? <ParquetTerms info={data.parquet} reviewed /> :
        data.kind === "jsonl" ? <JsonlTerms data={data} /> : <p>{data.kind === "metadata" ? "Only listing information was requested." :
        data.kind === "paired" && data.provider === "Kaggle" ? "Only files with a unique image ID are eligible." :
        data.provider === "Kaggle" ? "MOSAIC checks the ZIP directory and reads a partial CSV sample." :
          "MOSAIC requests a limited sample from the Hugging Face viewer. It does not fetch the source files."}</p>}
    </Modal>
  );
}

function image_label(row: live_record, data: live_preview): string {
  if (data.images) {
    const field: string | null | undefined = data.images.caption_field;
    return (field && row.cells[field]?.trim()) || row.image_path || `Row ${row.index + 1}`;
  }
  return row.cells["class"] || row.cells.text || row.cells.prompt || "No description";
}

function CaptionImage({ row, data }: { row: live_record; data: live_preview }): ReactElement {
  const [failed, set_failed] = useState<boolean>(false);
  const label: string = image_label(row, data);
  if (!row.thumbnail || failed) {
    return <span className="unavailable"><ImageOff />{row.image_note ?? "Picture unavailable"}</span>;
  }
  return <img alt={label} className={data.kind === "fashion" ? "pixels" : ""} onError={(): void => set_failed(true)}
    src={`data:image/png;base64,${row.thumbnail}`} />;
}

function dimensions(row: live_record, fashion: boolean): string {
  if (row.width && row.height) return `${row.width} × ${row.height} px`;
  return fashion ? "28 × 28 px" : "Dimensions unknown";
}

function RowDetail({ row, data, close }: {
  row: live_record; data: live_preview; close: () => void;
}): ReactElement {
  const fashion: boolean = data.kind === "fashion";
  const kinds: Record<string, string> | undefined = data.detected_fields ?? data.parquet?.fields;
  return (
    <Modal title={`${data.kind === "plain_text" ? "Line" : "Row"} ${row.index + 1}`} close={close} wide>
      {(fashion || data.kind === "paired" || data.images) && <figure>
        <CaptionImage row={row} data={data} />
        <figcaption>{dimensions(row, fashion)} · {data.images ? <bdi>{row.image_path ?? "No verified file"}</bdi> :
          fashion ? "Class derived from label" : data.provider === "Kaggle" ? "Generated image" : "Viewer image"}</figcaption>
      </figure>}
      {data.kind === "plain_text" ? <LineDetail row={row} /> : data.kind === "jsonl" ? <JsonlFields row={row} data={data} /> : <dl className="row_detail">
        {Object.entries(row.cells).map(([key, value]: [string, string | null]): ReactElement => (
          <div key={key}><dt>{key || "Unnamed column"}{kinds &&
              <small className="field_kind">{kinds[key]}</small>}</dt>
            <dd>{kinds ? field_value(row, key) : value?.trim() ? value : "Missing"}{row.shortened.includes(key) && <strong> · Shortened by source</strong>}</dd>
          </div>
        ))}
      </dl>}
    </Modal>
  );
}

type inspect = (row: live_record) => void;
function Gallery({ rows, data, count, show }: {
  rows: live_record[]; data: live_preview; count: number; show: inspect;
}): ReactElement {
  const available: number = rows.filter((row: live_record): boolean => !!row.thumbnail).length;
  const fashion: boolean = data.kind === "fashion";
  return <>
    <p className="gallery_note">{data.images ?
      <>{available} of {count} matching rows have pictures · First 12 rows only</> :
      <>{available} of {count} matching pictures loaded · First 12 references only</>}
      {fashion && " · Class names derived from labels"}</p>
    <div className="gallery">
      {rows.map((row: live_record): ReactElement =>
        <button key={row.index} onClick={(): void => show(row)}>
          <CaptionImage row={row} data={data} />
          <strong>{image_label(row, data)}
            {(row.shortened.includes("text") || row.shortened.includes("prompt")) && " · Shortened"}</strong>
          <span>Row {row.index + 1} · {dimensions(row, fashion)}{fashion && ` · Label ${row.cells.label}`}</span>
        </button>)}
      {!rows.length && <p>These rows are outside the thumbnail limit. Open Records to see their fields.</p>}
    </div>
  </>;
}

function Field({ label, options, field, change, original }: {
  label: string; original?: boolean; options: string[]; field: string; change: (value: string) => void;
}): ReactElement {
  if (options.length < 2) return <span className="unit">{original ? field : display(field)}</span>;
  return <select aria-label={label} value={field}
    onChange={(event: ChangeEvent<HTMLSelectElement>): void => change(event.target.value)}>
    {options.map((key: string) => <option value={key} key={key}>{original ? key : display(key)}</option>)}
  </select>;
}

function RecordTable({ rows, fields, text, show, kinds, plain }: {
  plain: boolean;
  rows: live_record[]; fields: string[]; text: string | null; show: inspect; kinds: Record<string, string> | undefined;
}): ReactElement {
  const [sort, set_sort] = useState<{ key: string; ascending: boolean }>({ key: "Row", ascending: true });
  const value: (row: live_record, field: string) => string = (row: live_record, field: string): string => {
    if (field === "Row") return String(row.index + 1);
    if (field === characters && text) {
      return row.shortened.includes(text) ? "Shortened" : String(length_of(row, text, plain) ?? "—");
    }
    if (plain && !row.cells[field]?.trim()) return "Blank line";
    return row.value_types || kinds ? field_value(row, field) : row.cells[field] || "—";
  };
  const sorted: live_record[] = [...rows].sort((a: live_record, b: live_record): number => {
    const left: string = value(a, sort.key);
    const right: string = value(b, sort.key);
    const order: number = Number.isFinite(Number(left)) && Number.isFinite(Number(right))
      ? Number(left) - Number(right) : left.localeCompare(right);
    return sort.ascending ? order : -order;
  });
  return <div className="table_wrap">
    <table className={text ? "documents" : kinds ? "values parquet_table" : "values"} aria-label="Live preview">
      <thead><tr>{["Row", ...fields].map((field: string): ReactElement => {
        const active: boolean = sort.key === field;
        const Icon: typeof ArrowDown = active ? sort.ascending ? ArrowUp : ArrowDown : ArrowUpDown;
        return <th scope="col" key={field} aria-sort={!active ? "none" : sort.ascending ? "ascending" : "descending"}>
          <button onClick={(): void => set_sort({ key: field, ascending: !active || !sort.ascending })}>
            {plain && field === "Row" ? "Line" : kinds && field !== "Row" ? <span>{field}<small>{kinds[field]}</small></span> :
              rows[0]?.value_types ? field : display(field)}<Icon aria-hidden="true" />
          </button>
        </th>;
      })}<th aria-label="Details" /></tr></thead>
      <tbody>{sorted.map((row: live_record): ReactElement => (
        <tr key={row.index} onClick={(): void => show(row)}>
          <td>{row.index + 1}</td>
          {fields.map((field: string, i: number): ReactElement => (
            <td key={field}>{i === 0 ?
              <button aria-label={`Inspect ${plain ? "line" : "row"} ${row.index + 1}`}>{value(row, field)}</button> : value(row, field)}</td>
          ))}
          <td><ChevronRight /></td>
        </tr>
      ))}</tbody>
    </table>
  </div>;
}

function Samples({ data }: { data: live_preview }): ReactElement {
  const jsonl: boolean = data.kind === "jsonl" && !data.listing;
  const kinds: Record<string, string> | undefined = data.detected_fields ?? data.parquet?.fields;
  const plain: boolean = data.kind === "plain_text";
  const [reading, set_reading] = useState<boolean>(plain);
  const fields: profile_fields = useMemo((): profile_fields => profile(data), [data]);
  const fashion: boolean = data.kind === "fashion";
  const images: boolean = fashion || data.kind === "paired" || !!data.images;
  const [gallery, set_gallery] = useState<boolean>(images && (!data.images ||
    data.rows.some((row: live_record): boolean => !!row.thumbnail)));
  const [category, set_category] = useState<string>(fields.categories[0] ?? coverage);
  const [metric, set_metric] = useState<string>(fields.measures[0] ?? availability);
  const [group, set_group] = useState<number | null>(null);
  const [range, set_range] = useState<number | null>(null);
  const [query, set_query] = useState<string>("");
  const [selected, inspect] = useState<live_record | null>(null);
  const grouped: grouped_rows = useMemo((): grouped_rows => group_rows(data, category), [data, category]);
  const measured: distribution = useMemo((): distribution => measure_rows(data, metric), [data, metric]);
  const pictures: grouped_rows = useMemo((): grouped_rows => group_rows(data, availability), [data]);
  const search: string = query.trim().toLowerCase();
  const rows: live_record[] = data.rows.filter((row: live_record): boolean =>
    (group === null || grouped.membership.get(row.index) === group) &&
    (range === null || (fashion ? pictures : measured).membership.get(row.index) === range) &&
    (!search || Object.values(row.cells).some((cell: string | null): boolean => !!cell?.toLowerCase().includes(search))));
  const first_rows: Set<live_record> = new Set(data.rows.slice(0, 12));
  const cards: live_record[] = images ? rows.filter((row: live_record): boolean => first_rows.has(row)) : [];
  const length: boolean = text_metric(data, metric);
  const automatic_columns: string[] = [category, ...fields.columns.filter((key: string): boolean =>
    key !== category && key !== metric).slice(0, metric === category || !fields.measures.length ? 3 : 2)];
  if (fields.measures.length && metric !== category) automatic_columns.push(metric);
  const columns: string[] = data.detected_fields ? automatic_columns.filter((key: string): boolean =>
    key !== availability) : jsonl ? [metric, characters] : data.kind === "table" ? [category,
    ...fields.columns.filter((key: string): boolean => key !== category && !fields.measures.includes(key)), metric,
  ] : fields.columns;
  const range_label: string = range === null ? "" : fashion ? pictures.groups[range]!.label :
    range === -1 ? `${jsonl ? "Without text in" : "Missing"} ${display(metric)}` : measured.bins[range]!.label;
  return <>
    <div className={`charts live_charts${kinds ? " parquet_charts" : ""}${fields.measures.length || fashion ? "" : " single_chart"}`}>
      <section className="panel chart_card">
        <div className="chart_heading"><h2>{plain ? "Lines" : grouped.heading ?? "Categories"}</h2>
          <Field field={category} options={fields.categories} original={jsonl || !!kinds} label={jsonl ? "Inspect field types" : "Category field"}
            change={(value: string): void => { set_category(value); set_group(null); }} />
        </div>
        <Breakdown groups={grouped.groups} field={category} selected={group} select={set_group} />
        <p>1 tile = 1 {plain ? "line" : "row"} · All {data.rows.length} {plain ? "lines" : "rows"} in the preview</p>
      </section>
      {fashion ? <section className="panel chart_card">
        <div className="chart_heading"><h2>Image availability</h2><span className="unit">28 × 28 px</span></div>
        <Breakdown groups={pictures.groups} field={availability} selected={range} select={set_range} />
        <p>Up to 12 thumbnails · Other labels stay available</p>
      </section> : fields.measures.length > 0 &&
      <section className="panel chart_card">
        <div className="chart_heading"><h2>{plain ? "Line length" : length ? "Text length" : "Distribution"}</h2>
          <Field field={metric} options={fields.measures} original={jsonl || !!kinds} label={jsonl ? "Measure text field" : data.listing ? "Distribution field" : "Numeric field"}
            change={(value: string): void => { set_metric(value); set_range(null); }} />
        </div>
        <div className={length ? "text_ranges" : "numeric_ranges"}>
          {measured.bins.length ? <Histogram bins={measured.bins} selected={range} select={set_range} field={metric} /> :
            <div className="withheld">No complete values to measure.</div>}
        </div>
        {plain ? <p>Characters per line, including spaces and tabs</p> :
        <p>{data.rows.length - measured.missing - measured.excluded} {length ? "measured in characters" : "measured"} · {" "}
          <button className="missing_filter" disabled={!measured.missing} aria-pressed={range === -1}
            onClick={(): void => set_range(range === -1 ? null : -1)}>{measured.missing} {jsonl ? "without text" : "missing"}</button>
          {!!measured.excluded && ` · ${measured.excluded} ${data.text_field ? "shortened" : "unusable"} excluded`}
        </p>}
      </section>}
    </div>
    <section className="panel records live_records" aria-label="Public sample">
      <div className="records_header">
        <div className="tabs">
          {plain && <button aria-pressed={reading} onClick={(): void => set_reading(true)}>
            <BookOpen />Read <span>{rows.length}</span>
          </button>}
          <button aria-pressed={!gallery && !reading} onClick={(): void => { set_gallery(false); set_reading(false); }}>
            <Table2 />{plain ? "Table" : "Records"} <span>{rows.length}</span>
          </button>
          {images && <button aria-pressed={gallery} onClick={(): void => set_gallery(true)}>
            <Images />Images <span>{cards.length}</span></button>}
        </div>
        <label className="search"><Search />
          <input type="search" placeholder="Filter records" aria-label="Filter records" value={query} autoComplete="off"
            onChange={(event: ChangeEvent<HTMLInputElement>): void => set_query(event.target.value)} />
        </label>
      </div>
      <span role="status" className="sr_only">{rows.length} of {data.rows.length} records</span>
      {(query || group !== null || range !== null) && <div className="filters">
        {group !== null && <button onClick={(): void => set_group(null)}>{grouped.groups[group]!.label}<X /></button>}
        {range !== null && <button onClick={(): void => set_range(null)}>{range_label}<X /></button>}
        <span>{rows.length} of {data.rows.length} rows</span>
        <button className="clear" onClick={(): void => { set_query(""); set_range(null); set_group(null); }}>Clear filters</button>
      </div>}
      {!rows.length ? <p className="no_rows">No matching records. Try clearing your filters.</p> :
        reading ? <LineReader rows={rows} show={inspect} /> :
        gallery ? <Gallery rows={cards} count={rows.length} data={data} show={inspect} /> :
        <RecordTable key={columns.join("|")} rows={rows} fields={columns} kinds={kinds} plain={plain} text={jsonl ? metric : data.text_field} show={inspect} />}
    </section>
    {selected && <RowDetail row={selected} data={data} close={(): void => inspect(null)} />}
  </>;
}

function VersionLink({ data }: { data: live_preview }): ReactElement {
  const [copied, set_copied] = useState<boolean>(false);
  const [manual, set_manual] = useState<boolean>(false);
  useEffect((): (() => void) | undefined => {
    if (!copied) return;
    const timer: number = window.setTimeout((): void => set_copied(false), 2500);
    return (): void => window.clearTimeout(timer);
  }, [copied]);

  async function copy_version(): Promise<void> {
    try {
      await navigator.clipboard.writeText(data.edition_url);
      set_copied(true);
    } catch {
      // Clipboard access may be disabled. Keep the exact link selectable.
      set_manual(true);
    }
  }
  const label: string = data.provider === "Kaggle" ? "Version" : "Revision";
  return <>
    <a href={data.edition_url} target="_blank" rel="noreferrer" title={data.revision}>
      {label} {data.revision.slice(0, 8)} <ExternalLink />
    </a>
    <button className="copy_version" onClick={copy_version} aria-live="polite">
      {copied ? <><Check />Link copied</> : <><Copy />Copy version link</>}
    </button>
    {manual && <Modal title="Copy version link" close={(): void => set_manual(false)}>
      <p>Automatic copying is unavailable. Select and copy this provider address to reopen the same edition.</p>
      <code>{data.edition_url}</code>
    </Modal>}
  </>;
}

export function LiveDataset({ data, choose }: { data: live_preview; choose: choose }): ReactElement {
  const [details, set_details] = useState<boolean>(false);
  const file: boolean = !!data.listing || data.provider === "Kaggle" || data.kind === "jsonl" || data.kind === "plain_text" || !!data.parquet;
  const open_part: (value: string) => void = (part: string): void => choose({ source_url: data.edition_url, split: null, part });
  return <>
    <div className="dataset_heading">
      <div>
        <div className="title_line"><h1>{data.title}</h1>
          <span className="example_label public_label"><Database />{data.kind === "archive" ? "ZIP directory" : data.kind === "listing" ? "File overview" : data.listing ? "Automatic preview" : data.kind === "metadata" ? "Metadata only" : "Live data"}</span>
        </div>
        <div className="metadata">
          <a href={data.source_url} target="_blank" rel="noreferrer">{data.provider} / {data.source_url.split("/datasets/")[1]} <ExternalLink /></a>
          <i /><span>{data.license}</span>
          <i /><VersionLink key={data.edition_url} data={data} />
        </div>
      </div>
      <div className="actions"><button className="icon_button" aria-label="Close dataset" onClick={(): void => choose(null)}><X /></button></div>
    </div>
    <section className="transfer">
      <div><span>{data.kind === "metadata" ? "Repository storage" : "Dataset size"}</span><strong>{bytes(data.dataset_bytes)}</strong></div>
      <div><span>Read this request</span><strong>{bytes(data.read_bytes)}</strong></div>
      <div><span>Server time</span><strong>{(data.elapsed_ms / 1000).toFixed(2)} s</strong></div>
      <button onClick={(): void => set_details(true)}><Info />Transfer details</button>
    </section>
    {data.parts.length > 0 && !data.part && <section className="panel chooser">
      <h2>Choose a {file ? "file" : "configuration and split"}</h2>
      <p>Open up to 100 rows without downloading the dataset.</p>
      <div>{data.parts.map((part: string) => <button key={part} onClick={(): void => open_part(part)}>{part}<ArrowRight /></button>)}</div>
    </section>}
    {data.part && <div className="sample live_sample">
      {data.part === bundle_part ? <strong>Kaggle dataset ZIP</strong> :
        data.images?.mode === "files" ? <strong>Image files</strong> :
      <select aria-label={file ? "File" : "Configuration and split"} value={data.part} onChange={(e: ChangeEvent<HTMLSelectElement>): void => open_part(e.target.value)}>
        {data.parts.map((part: string) => <option key={part}>{part}</option>)}
      </select>}
      {data.kind === "archive" ? <span>{bytes(data.archive_bytes)} · {data.archive?.members.length.toLocaleString()} files</span> :
        data.images?.mode === "files" ? <span>{data.rows.length} eligible images{data.listing?.partial && " · Partial list"}</span> :
        data.parquet ? <ParquetSample data={data} info={data.parquet} choose={choose} /> :
        <span>First {data.rows.length} {data.kind === "plain_text" ? "complete lines" : "rows"}{data.publisher_total !== null && ` of ${data.publisher_total.toLocaleString()} in this split`}</span>}
    </div>}
    {data.notice && <p className="live_notice" role="status">
      {data.listing?.attempted_part && <strong className="file_failure">Couldn’t preview <bdi>{data.listing.attempted_part === bundle_part ? "Kaggle dataset ZIP" : data.listing.attempted_part}</bdi>. </strong>}
      {data.archive?.attempted_member && <strong className="file_failure">Couldn’t preview <bdi>{data.archive.attempted_member}</bdi>. </strong>}
      {data.notice} {data.listing && !!data.rows.length && <SampleCredit data={data} />}
      {!data.listing && data.kind === "plain_text" && <TextCredit data={data} />}{!data.listing && data.parquet && <> Arimancy LLC ·{" "}
      <a href="https://creativecommons.org/licenses/by/4.0/" target="_blank" rel="noreferrer">CC BY 4.0</a></>}</p>}
    {data.listing && <FileList key={data.edition_url} listing={data.listing} current={data.part} open={open_part} />}
    {data.archive && data.part && <ArchiveFiles key={data.archive.directory_id} archive={data.archive}
      current={data.compression?.member}
      open={(member: zip_selection): void => choose({ source_url: data.edition_url, split: null, part: data.part!, member })} />}
    {!!data.rows.length && <Samples key={data.source_url + data.part + data.compression?.member} data={data} />}
    {details && <TransferInfo data={data} close={(): void => set_details(false)} />}
  </>;
}
