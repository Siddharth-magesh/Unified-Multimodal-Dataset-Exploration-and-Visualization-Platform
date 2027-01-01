import { useCallback, useMemo, useState, type ChangeEvent, type MouseEvent, type ReactElement } from "react";
import {
  getCoreRowModel, getSortedRowModel, useReactTable,
  type ColumnDef, type Header, type Row, type SortingState, type Table, type Updater,
} from "@tanstack/react-table";
import {
  ArrowDown, ArrowUp, ArrowUpDown, ChevronLeft, ChevronRight, ImageOff,
  Images, Search, Table2, X,
} from "lucide-react";
import { bin_width, length_label, LengthChart, TopicChart } from "./charts";
import { Modal } from "./modal";
import type { preview, attachment, sample_row, message, topic_name } from "./preview";
import receipt from "./receipt.svg";
import payment from "./payment.svg";
import parcel from "./parcel.svg";

const assets: Record<NonNullable<attachment["image"]>, string> = { receipt, payment, parcel };
const page_size: number = 10;
const date_format: Intl.DateTimeFormat = new Intl.DateTimeFormat("en-US", {
  month: "short", day: "numeric", year: "numeric", timeZone: "UTC",
});
const columns: ColumnDef<sample_row>[] = [
  { accessorKey: "row_number", header: "Row" },
  { accessorKey: "text", header: "Message" },
  { id: "topic", header: "Topic", accessorFn: (row: sample_row): string => row.topic ?? "Missing" },
  { id: "images", header: "Images", accessorFn: (row: sample_row): number => row.attachments.length },
  { accessorKey: "submitted_on", header: "Date" },
];

function Picture({ item }: { item: attachment }): ReactElement {
  const [failed, set_failed] = useState<boolean>(false);
  if (!item.image || failed) {
    return <span className="unavailable"><ImageOff aria-hidden="true" />Unavailable</span>;
  }
  return <img src={assets[item.image]} alt={item.caption} onError={(): void => set_failed(true)} />;
}

function Topic({ row, withheld }: { row: sample_row; withheld: boolean }): ReactElement {
  const label: string = withheld ? "Withheld" : row.topic ?? "Missing";
  return <span className={`badge ${label.toLowerCase()}`}>{label}</span>;
}

type gallery_item = { row: sample_row; item: attachment };
type inspect = (row: sample_row) => void;

function Gallery({ pictures, show }: { pictures: gallery_item[]; show: inspect }): ReactElement {
  return (
    <div className="gallery">
      {pictures.map(({ row, item }: gallery_item): ReactElement => (
        <button key={row.request_id + item.caption} onClick={(): void => show(row)}>
          <Picture item={item} />
          <strong>Request {row.request_id}</strong>
          <span>{item.caption}</span>
        </button>
      ))}
      {!pictures.length && <p>No images for these records.</p>}
    </div>
  );
}

function Detail({ row, close, withheld }: {
  row: sample_row; close: () => void; withheld: boolean;
}): ReactElement {
  return (
    <Modal title={`Request ${row.request_id}`} close={close} wide>
      <div className="detail_meta">
        <Topic row={row} withheld={withheld} />
        <span>Row {row.row_number}</span>
        <span>{date_format.format(new Date(row.submitted_on))}</span>
        <span>{row.length} characters</span>
      </div>
      <p className="full_message">{row.text}</p>
      <h3>Linked images ({row.attachments.length})</h3>
      {!row.attachments.length && <p>No images attached to this request.</p>}
      <div className="figures">
        {row.attachments.map((item: attachment): ReactElement => (
          <figure key={item.caption}>
            <Picture item={item} />
            <figcaption>{item.caption}{item.image === "parcel" && " · Original dimensions unknown"}</figcaption>
          </figure>
        ))}
      </div>
    </Modal>
  );
}

function MessageTable({ table, withheld, show, page }: {
  table: Table<sample_row>; withheld: boolean; show: inspect; page: number;
}): ReactElement {
  return (
    <div className="table_wrap">
      <table aria-label="Previewed messages">
        <thead><tr>
          {table.getFlatHeaders().map((field: Header<sample_row, unknown>): ReactElement => {
            const sort: false | "asc" | "desc" = field.column.getIsSorted();
            const SortIcon: typeof ArrowDown = sort === "asc" ? ArrowUp : sort === "desc" ? ArrowDown : ArrowUpDown;
            return (
              <th key={field.id} className={field.id} scope="col"
                aria-sort={sort === "asc" ? "ascending" : sort === "desc" ? "descending" : "none"}>
                <button onClick={field.column.getToggleSortingHandler()}>
                  {String(field.column.columnDef.header)} <SortIcon aria-hidden="true" />
                </button>
              </th>
            );
          })}
          <th aria-label="Details" />
        </tr></thead>
        <tbody>
          {table.getRowModel().rows.slice(page * page_size, (page + 1) * page_size)
            .map(({ original: row }: Row<sample_row>): ReactElement => (
              <tr key={row.request_id} onClick={(): void => show(row)}>
                <td className="row_number">{row.row_number}</td>
                <td className="text">
                  <button onClick={(event: MouseEvent<HTMLButtonElement>): void => { event.stopPropagation(); show(row); }}>
                    <span className="sr_only">Request {row.request_id}. </span>{row.text}
                  </button>
                </td>
                <td className="topic"><Topic row={row} withheld={withheld} /></td>
                <td className="images">
                  <div className="thumbnails">
                    {row.attachments.map((item: attachment): ReactElement =>
                      <Picture key={item.caption} item={item} />)}
                    {!row.attachments.length && "—"}
                  </div>
                </td>
                <td className="submitted_on">{date_format.format(new Date(row.submitted_on))}</td>
                <td><ChevronRight aria-hidden="true" /></td>
              </tr>
            ))}
        </tbody>
      </table>
    </div>
  );
}

export function Records({ data }: { data: preview }): ReactElement {
  const [topic, set_topic] = useState<topic_name | null>(null);
  const [start, set_start] = useState<number | null>(null);
  const [query, set_query] = useState<string>("");
  const [sorting, set_sorting] = useState<SortingState>([]);
  const [gallery, set_gallery] = useState<boolean>(false);
  const [selected, set_selected] = useState<sample_row | null>(null);
  const [page, set_page] = useState<number>(0);
  const withheld: boolean = data.split === "test";
  const rows: sample_row[] = useMemo((): sample_row[] =>
    data.rows.map((row: message, index: number): sample_row =>
      ({ ...row, row_number: index + 1, length: [...row.text].length })), [data]);
  const filtered: sample_row[] = useMemo((): sample_row[] => rows.filter((row: sample_row): boolean =>
    (!topic || (row.topic ?? "Missing") === topic) &&
    (start === null || (row.length >= start && row.length < start + bin_width)) &&
    row.text.toLowerCase().includes(query.trim().toLowerCase())), [rows, topic, start, query]);

  const table: Table<sample_row> = useReactTable({
    columns, data: filtered, state: { sorting },
    getCoreRowModel: getCoreRowModel(), getSortedRowModel: getSortedRowModel(),
    getRowId: (row: sample_row): string => row.request_id,
    onSortingChange: (change: Updater<SortingState>): void => { set_sorting(change); set_page(0); },
    enableMultiSort: false, sortDescFirst: false,
  });
  const pictures: gallery_item[] = table.getRowModel().rows.flatMap(({ original: row }: Row<sample_row>) =>
    row.attachments.map((item: attachment): gallery_item => ({ row, item })));
  const active: boolean = !!topic || start !== null || !!query;
  const pages: number = Math.ceil(filtered.length / page_size);
  const choose_topic: (value: topic_name | null) => void = useCallback(
    (value: topic_name | null): void => { set_topic(value); set_page(0); }, []);
  function clear(): void {
    set_topic(null); set_start(null); set_query(""); set_page(0);
  }
  return (
    <>
      <div className="charts">
        <TopicChart rows={rows} withheld={withheld} selected={topic}
          select={choose_topic} />
        <LengthChart rows={rows} selected={start}
          select={(value: number | null): void => { set_start(value); set_page(0); }} />
      </div>
      <section className="panel records" aria-label="Explore records">
        <div className="records_header">
          <div className="tabs">
            <button aria-pressed={!gallery} onClick={(): void => set_gallery(false)}>
              <Table2 />Records <span>{filtered.length}</span>
            </button>
            <button aria-pressed={gallery} onClick={(): void => set_gallery(true)}>
              <Images />Images <span>{pictures.length}</span>
            </button>
          </div>
          <label className="search">
            <Search />
            <input type="search" aria-label="Search messages" value={query} placeholder="Search messages"
              autoComplete="off" onChange={(event: ChangeEvent<HTMLInputElement>): void => { set_query(event.target.value); set_page(0); }} />
          </label>
        </div>
        <span className="sr_only" role="status">{filtered.length} of {rows.length} records</span>
        {active && <div className="filters">
          {topic && <button onClick={(): void => { set_topic(null); set_page(0); }}>{topic} <X /></button>}
          {start !== null && <button onClick={(): void => { set_start(null); set_page(0); }}>{length_label(start)} <X /></button>}
          <span>{filtered.length} of {rows.length} rows</span>
          <button className="clear" onClick={clear}>Clear filters</button>
        </div>}
        {!filtered.length ? <div className="no_rows">No matching records. Try clearing your filters.</div>
          : gallery ? <Gallery pictures={pictures} show={set_selected} />
          : <MessageTable table={table} page={page} withheld={withheld} show={set_selected} />}
        {!gallery && pages > 0 && <div className="pager">
          <span>Showing {page * page_size + 1}–{Math.min((page + 1) * page_size, filtered.length)} of {filtered.length} rows</span>
          <button aria-label="Previous page" disabled={page === 0} onClick={(): void => set_page(page - 1)}><ChevronLeft /></button>
          <span>Page {page + 1} of {pages}</span>
          <button aria-label="Next page" disabled={page + 1 >= pages} onClick={(): void => set_page(page + 1)}><ChevronRight /></button>
        </div>}
      </section>
      {selected && <Detail row={selected} withheld={withheld} close={(): void => set_selected(null)} />}
    </>
  );
}
