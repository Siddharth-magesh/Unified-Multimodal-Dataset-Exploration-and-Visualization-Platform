import { useState, type ChangeEvent, type ReactElement } from "react";
import { ArrowRight, ChevronLeft, ChevronRight, FileArchive, Search } from "lucide-react";
import type { zip_listing, zip_member, zip_selection } from "./preview";
import "./archive.css";

const page_size: number = 12;

type archive_props = {
  archive: zip_listing;
  current: string | undefined;
  open: (member: zip_selection) => void;
};

export function ArchiveFiles({ archive, current, open }: archive_props): ReactElement {
  const [query, set_query] = useState<string>("");
  const [filter, set_filter] = useState<string>("");
  const [page, set_page] = useState<number>(0);
  const formats: Set<string> = new Set(archive.members.flatMap((item: zip_member): string[] =>
    item.format ? [item.format] : []));
  const term: string = query.trim().toLowerCase();
  const matches: zip_member[] = archive.members.filter((item: zip_member): boolean =>
    (!filter || (filter === "eligible" ? !!item.format : item.format === filter)) &&
    item.name.toLowerCase().includes(term));
  const start: number = page * page_size;
  const end: number = Math.min(start + page_size, matches.length);
  const directory: ReactElement = <section className="panel file_list archive_list" aria-label="ZIP directory">
    <div className="file_controls">
      <h2><FileArchive aria-hidden="true" />Inside the ZIP</h2>
      <span>{archive.members.length.toLocaleString()} files</span>
      <label className="search"><Search aria-hidden="true" />
        <input type="search" placeholder="Find a file in this ZIP" aria-label="Find a file in this ZIP"
          autoComplete="off" value={query} onChange={(event: ChangeEvent<HTMLInputElement>): void => {
            set_query(event.target.value);
            set_page(0);
          }} />
      </label>
      <select aria-label="ZIP file type" value={filter}
        onChange={(event: ChangeEvent<HTMLSelectElement>): void => {
          set_filter(event.target.value);
          set_page(0);
        }}>
        <option value="">All files</option>
        <option value="eligible">Previewable only</option>
        {[...formats].map((format: string): ReactElement =>
          <option key={format} value={format}>{format === "dat" ? "DAT · pipe separated" : format.toUpperCase()}</option>)}
      </select>
    </div>
    <div className="archive_pages">
      <span role="status">{matches.length ? `${start + 1}–${end} of ${matches.length.toLocaleString()}` : "No matches"}</span>
      {matches.length > page_size && <>
        <button aria-label="Previous ZIP page" disabled={page === 0} onClick={(): void => set_page(page - 1)}>
          <ChevronLeft aria-hidden="true" /></button>
        <button aria-label="Next ZIP page" disabled={end === matches.length} onClick={(): void => set_page(page + 1)}>
          <ChevronRight aria-hidden="true" /></button>
      </>}
    </div>
    {matches.length ? <table aria-label="Files inside ZIP">
      <thead><tr><th scope="col">File path</th><th scope="col">Size in bytes</th><th scope="col">Preview</th></tr></thead>
      <tbody>{matches.slice(start, end).map((item: zip_member): ReactElement =>
        <tr key={item.name}>
          <td><bdi>{item.name}</bdi></td>
          <td>{item.size.toLocaleString()}<span>{item.packed_bytes.toLocaleString()} in ZIP</span></td>
          <td>{item.name === current ? <strong>Open</strong> :
            !item.format || item.reason ? <span>{item.reason ?? "Unavailable"}</span> :
            <button className="preview_file" aria-label={`Preview ${item.name}`}
              onClick={(): void => open({ name: item.name, directory_id: archive.directory_id })}>
              {archive.attempted_member === item.name ? "Retry" : "Preview"} <ArrowRight aria-hidden="true" />
            </button>}</td>
        </tr>)}</tbody>
    </table> : <p className="no_rows">Try a different name or file type.</p>}
  </section>;
  return current ? <details className="file_overview">
    <summary>Browse ZIP contents ({archive.members.length.toLocaleString()})</summary>{directory}
  </details> : directory;
}
