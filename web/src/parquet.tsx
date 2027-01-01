import { useState, type ChangeEvent, type FormEvent, type ReactElement } from "react";
import { Columns3, Search, X } from "lucide-react";
import { Modal } from "./modal";
import type { live_preview, parquet_details, parquet_selection, selection } from "./preview";
import "./parquet.css";

type picker_props = {
  data: live_preview;
  info: parquet_details;
  choose: (input: selection) => void;
};

export function ParquetSample({ data, info, choose }: picker_props): ReactElement {
  const [editing, set_editing] = useState<boolean>(false);
  const { start_row, row_count, columns }: parquet_selection = info.selection;
  return <>
    <span>Rows {start_row.toLocaleString()}–{(start_row + row_count - 1).toLocaleString()} of {data.publisher_total!.toLocaleString()}</span>
    <button className="secondary edit_sample" onClick={(): void => set_editing(true)}>
      <Columns3 aria-hidden="true" />Edit sample ({columns.length} of {Object.keys(info.fields).length} columns)
    </button>
    {editing && <Modal title="Edit Parquet sample" close={(): void => set_editing(false)} wide>
      <Picker data={data} info={info} choose={choose} />
    </Modal>}
  </>;
}

function Picker({ data, info, choose }: picker_props): ReactElement {
  const total: number = data.publisher_total!;
  const [columns, set_columns] = useState<string[]>(info.selection.columns);
  const [start, set_start] = useState<string>(String(info.selection.start_row));
  const [count, set_count] = useState<string>(String(info.selection.row_count));
  const [search, set_search] = useState<string>("");
  const names: string[] = Object.keys(info.fields);
  const found: string[] = names.filter((name: string): boolean => name.toLowerCase().includes(search.trim().toLowerCase()));
  const first: number = Number(start);
  const amount: number = Number(count);
  const last: number = first + amount - 1;
  const row_problem: string = !Number.isSafeInteger(first) || first < 1 || first > total ?
    `Enter a start row from 1 to ${total.toLocaleString()}.` :
    !Number.isSafeInteger(amount) || amount < 1 || amount > 100 ? "Choose 1 to 100 rows." :
    last > total ? `Only ${(total - first + 1).toLocaleString()} rows remain from this starting point.` : "";
  const valid: boolean = !row_problem && columns.length >= 1 && columns.length <= 4;

  function toggle(name: string): void {
    if (columns.includes(name)) set_columns(columns.filter((key: string): boolean => key !== name));
    else if (columns.length < 4) set_columns([...columns, name]);
  }
  function submit(event: FormEvent<HTMLFormElement>): void {
    event.preventDefault();
    if (valid) choose({ source_url: data.edition_url, part: data.part!, split: null,
      parquet: { start_row: first, row_count: amount, columns } });
  }

  return <form className="parquet_picker" onSubmit={submit} noValidate>
    <div className="row_inputs">
      <label>Start row<input type="number" inputMode="numeric" min={1} max={total} value={start}
        onChange={(event: ChangeEvent<HTMLInputElement>): void => set_start(event.target.value)} /></label>
      <label>Row count<input type="number" inputMode="numeric" min={1} max={100} value={count}
        onChange={(event: ChangeEvent<HTMLInputElement>): void => set_count(event.target.value)} /></label>
      <span role="status" className={row_problem ? "row_problem" : ""}>
        {row_problem || `Rows ${first.toLocaleString()}–${last.toLocaleString()} of ${total.toLocaleString()}`}
      </span>
    </div>
    <div className="column_controls">
      <strong aria-live="polite">{columns.length} of 4 columns selected</strong>
      <button type="button" onClick={(): void => set_columns([])} disabled={!columns.length}>Clear columns</button>
    </div>
    <div className="chosen_columns">
      {columns.map((name: string): ReactElement => <button type="button" key={name}
        aria-label={`Remove ${name}`} onClick={(): void => toggle(name)}>{name}<X aria-hidden="true" /></button>)}
      {!columns.length && <span>Choose at least one column to preview.</span>}
    </div>
    <label className="column_search"><Search aria-hidden="true" />
      <input type="search" placeholder={`Search ${names.length} columns`} aria-label="Search columns"
        value={search} autoComplete="off" onChange={(event: ChangeEvent<HTMLInputElement>): void => set_search(event.target.value)} />
    </label>
    <div role="group" aria-label="Available columns" className="column_options">
      {found.map((name: string): ReactElement => {
        const checked: boolean = columns.includes(name);
        return <label key={name}>
          <input type="checkbox" aria-label={name} checked={checked} disabled={!checked && columns.length === 4}
            onChange={(): void => toggle(name)} />
          <span>{name}</span><span>{info.fields[name]}</span>
        </label>;
      })}
      {!found.length && <p role="status">No columns match. Try a shorter name.</p>}
    </div>
    <div className="apply_sample">
      <span>{columns.length === 4 ? "Remove a column to choose another." : "Only checked columns will be read."}
        {" "}Applying resets the filters.</span>
      <button className="primary" type="submit" disabled={!valid}>Apply sample</button>
    </div>
  </form>;
}

export function ParquetTerms({ info, reviewed }: { info: parquet_details; reviewed: boolean }): ReactElement {
  return <>
    <p>The selected columns came from {info.groups_read.length === 1 ? "row group" : "row groups"}{" "}
      {info.groups_read.join(" and ")} of {info.group_count}.
      Their expanded size in the file index is {info.expanded_bytes.toLocaleString()} bytes.
      A single row may require reading an entire group for each column.</p>
    {reviewed && <p>US Flights Joined to Observed Airport Weather by Arimancy LLC, licensed under{" "}
      <a href="https://creativecommons.org/licenses/by/4.0/" target="_blank" rel="noreferrer">CC BY 4.0</a>.
      MOSAIC selects rows and columns and calculates sample charts. Sources include US DOT BTS, NOAA NCEI and OurAirports.</p>}
  </>;
}
