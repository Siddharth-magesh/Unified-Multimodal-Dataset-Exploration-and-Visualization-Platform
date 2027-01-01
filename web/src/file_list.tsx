import { useState, type ChangeEvent, type ReactElement } from "react";
import { ArrowRight, Search } from "lucide-react";
import { bundle_part, gallery_part, type file_listing, type listed_file } from "./preview";

function extension(name: string): string {
  const ending: string | undefined = /\.([a-z0-9]{1,12})$/i.exec(name)?.[1];
  return ending?.toLowerCase() ?? "Other";
}

type file_props = { listing: file_listing; current: string | null; open: (part: string) => void };

export function FileList({ listing, current, open }: file_props): ReactElement {
  const [query, set_query] = useState<string>("");
  const [format, set_format] = useState<string>("");
  const counts: Map<string, number> = new Map();
  for (const file of listing.files) {
    const key: string = extension(file.name);
    counts.set(key, (counts.get(key) ?? 0) + 1);
  }
  const files: listed_file[] = listing.files.filter((file: listed_file): boolean =>
    (!format || extension(file.name) === format) && file.name.toLowerCase().includes(query.trim().toLowerCase()));
  const eligible: boolean = listing.files.some((file: listed_file): boolean => !!listing.terms && !!file.format && !file.reason);
  const table: ReactElement = <section className="panel file_list" aria-label="Public files">
    <div className="file_controls">
      <h2>Files</h2>
      <span role="status">{files.length} of {listing.files.length} listed</span>
      {listing.bundle && current !== bundle_part &&
        <button className="preview_file" onClick={(): void => open(bundle_part)}>Browse dataset ZIP
          <ArrowRight aria-hidden="true" /></button>}
      {listing.gallery && current !== gallery_part &&
        <button className="preview_file" onClick={(): void => open(gallery_part)}>Preview images
          <ArrowRight aria-hidden="true" /></button>}
      <label className="search"><Search aria-hidden="true" />
        <input type="search" placeholder="Find a file" aria-label="Find a file" value={query} autoComplete="off"
          onChange={(event: ChangeEvent<HTMLInputElement>): void => set_query(event.target.value)} />
      </label>
      <select aria-label="File extension" value={format}
        onChange={(event: ChangeEvent<HTMLSelectElement>): void => set_format(event.target.value)}>
        <option value="">All extensions</option>
        {[...counts].map(([name, count]: [string, number]): ReactElement =>
          <option value={name} key={name}>{name} ({count})</option>)}
      </select>
    </div>
    {listing.partial && <p className="partial_list">Partial list. Filters cover only the files returned here.
      Open the provider page for the rest.</p>}
    {files.length ? <table aria-label="File sizes">
      <thead><tr><th scope="col">File name</th><th scope="col">Size in bytes</th>
        {eligible && <th scope="col">Preview</th>}</tr></thead>
      <tbody>{files.map((file: listed_file): ReactElement =>
        <tr key={file.name}><td><bdi>{file.name}</bdi></td><td>{file.size.toLocaleString()}</td>
          {eligible && <td>{file.name === current ? <strong>Open</strong> :
            file.reason || !file.format ? <span>{file.reason ?? "Unavailable"}</span> :
            file.format === "image" ? <span>Image</span> :
            <button className="preview_file" aria-label={`Preview ${file.name}`} onClick={(): void => open(file.name)}>
              {listing.attempted_part === file.name ? "Retry" : "Preview"} <ArrowRight aria-hidden="true" />
            </button>}</td>}</tr>)}</tbody>
    </table> : <p className="no_rows">{listing.files.length ? "No matching files. Try clearing the filters." :
      "The provider returned no file names."}</p>}
  </section>;
  return current ? <details className="file_overview">
    <summary>Browse files ({listing.files.length}{listing.partial ? "+" : ""})</summary>{table}
  </details> : table;
}
