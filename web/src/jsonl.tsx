import type { ReactElement } from "react";
import { field_type, field_value } from "./profile";
import type { live_preview, live_record } from "./preview";

export function JsonlTerms({ data }: { data: live_preview }): ReactElement {
  return <>
    {data.provider === "Hugging Face" ? <p>
      NVIDIA · Nemotron Math Proofs · <a href="https://creativecommons.org/licenses/by-sa/4.0/"
        target="_blank" rel="noreferrer">CC BY-SA 4.0</a>. Each record includes the original license and
      available author and source information.
    </p> : <p>
      LEGEND converted and filtered <a href="https://huggingface.co/datasets/openbmb/UltraData-Math"
        target="_blank" rel="noreferrer">OpenBMB’s UltraData Math</a> for Kaggle · {" "}
      <a href="https://www.apache.org/licenses/LICENSE-2.0" target="_blank" rel="noreferrer">Apache 2.0</a>.
    </p>}
    <p>The provider confirmed bytes 0–{(data.sample_bytes - 1).toLocaleString()} of the selected file.
      The preview includes up to 100 complete lines. A line cut off at the boundary is left out.
      The full record count is unknown.</p>
  </>;
}

export function JsonlFields({ row, data }: { row: live_record; data: live_preview }): ReactElement {
  const fields: Set<string> = new Set(data.rows.flatMap((item: live_record): string[] => Object.keys(item.cells)));
  const first: string = data.text_field ?? Object.keys(data.detected_fields!)[0]!;
  fields.delete(first);
  return <>
    <div className="detail_meta"><span>JSONL · Line {row.index + 1}</span>
      <span>{Object.keys(row.cells).length} fields present</span></div>
    <dl className="row_detail json_fields">
      {[first, ...fields].map((key: string): ReactElement => {
        const kind: string = field_type(row, key);
        const value: string = field_value(row, key);
        const expandable: boolean = value.length > 800 || kind === "Array" || kind === "Object";
        return <div key={key}>
          <dt>{key}<small>{kind}</small></dt>
          <dd>{expandable ? <details open={key === first}>
            <summary>View value</summary><pre>{value}</pre>
          </details> : value}</dd>
        </div>;
      })}
    </dl>
  </>;
}
