import type { ReactElement } from "react";
import type { live_preview, live_record } from "./preview";

export function TextCredit({ data }: { data: live_preview }): ReactElement {
  return data.provider === "Hugging Face" ?
    <>TinyStories by Ronen Eldan and Yuanzhi Li ·{" "}
      <a href="https://spdx.org/licenses/CDLA-Sharing-1.0.html" target="_blank" rel="noreferrer">CDLA Sharing 1.0</a></> :
    <>Excerpt from <a href="https://simple.wikipedia.org/" target="_blank" rel="noreferrer">Simple English Wikipedia</a>{" "}
      by Wikimedia contributors, converted to plain text by Ffatty ·{" "}
      <a href="https://creativecommons.org/licenses/by-sa/4.0/" target="_blank" rel="noreferrer">CC BY-SA 4.0</a></>;
}

export function LineReader({ rows, show }: {
  rows: live_record[];
  show: (row: live_record) => void;
}): ReactElement {
  return <div className="line_reader" aria-label="Text in file order" role="region">
    {rows.map((row: live_record): ReactElement => {
      const line: string = row.cells.text!;
      return <div key={row.index} className="source_line">
        <button aria-label={`Inspect line ${row.index + 1}`} onClick={(): void => show(row)}>
          {row.index + 1}
        </button>
        <span dir="auto">{line.trim() ? line : <em>Blank line</em>}</span>
      </div>;
    })}
  </div>;
}

export function LineDetail({ row }: { row: live_record }): ReactElement {
  const line: string = row.cells.text!;
  const length: number = [...line].length;
  return <>
    <div className="detail_meta">
      <span>{length.toLocaleString()} {length === 1 ? "character" : "characters"}</span>
      <span>UTF-8</span>
    </div>
    <p className="full_line" dir="auto">{line.trim() ? line : !length ? "Empty line" : "Only spaces or tabs"}</p>
    {line !== line.trim() && <details className="whitespace">
      <summary>Show spaces and tabs</summary>
      <p>Dots mark spaces. Arrows mark tabs.</p>
      <p className="full_line">{line.replaceAll(" ", "·").replaceAll("\t", "→")}</p>
    </details>}
  </>;
}
