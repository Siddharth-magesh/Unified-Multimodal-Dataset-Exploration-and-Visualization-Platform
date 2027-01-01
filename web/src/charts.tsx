import { useState, type ReactElement } from "react";
import { Check, Info, LockKeyhole } from "lucide-react";
import { Modal } from "./modal";
import type { sample_row, topic_name } from "./preview";

export type group = { label: string; count: number; color: string };
export const colors: string[] = ["#295bd4", "#10988d", "#7858be", "#4586af", "#be6470", "#687991"];
export const amber: string = "#e99526";

type breakdown_props = {
  groups: group[];
  selected: number | null;
  select: (index: number | null) => void;
  field: string;
};

export function Breakdown({ groups, selected, select, field }: breakdown_props): ReactElement {
  const tiles: number[] = groups.flatMap(({ count }: group, index: number): number[] =>
    new Array<number>(count).fill(index));
  const total: number = tiles.length;
  const side: number = Math.max(1, Math.ceil(Math.sqrt(total)));
  const toggle: (i: number) => void = (i: number): void => select(i === selected ? null : i);
  return <div className="topic_body">
    <div className="plot" aria-hidden="true">
      <svg viewBox={`0 0 ${side * 10} ${side * 10}`}>
        {tiles.map((index: number, position: number): ReactElement => {
          const item: group = groups[index]!;
          return <rect key={position} x={position % side * 10} y={Math.floor(position / side) * 10}
            width="8.4" height="8.4" rx="1.6" fill={item.color}
            opacity={selected === null || selected === index ? 1 : 0.2}
            onClick={(): void => toggle(index)}>
            <title>{item.label} · {item.count} of {total} rows</title>
          </rect>;
        })}
      </svg>
    </div>
    <div className="topic_list" role="group" aria-label={`Filter by ${field}`}>
      {groups.map(({ label, count, color }: group, i: number): ReactElement => {
        const percent: number = count * 100 / total;
        return <button key={i} aria-pressed={selected === i} disabled={!count} title={label}
          onClick={(): void => toggle(i)}>
          <span className="swatch" style={{ background: color }} />
          <span className="group_label">{label}</span><strong>{count}</strong>
          <span className="percent">{Math.round(percent)}%</span>
          <span className="track"><span style={{ width: `${percent}%`, background: color }} /></span>
          {selected === i && <Check aria-hidden="true" />}
        </button>;
      })}
    </div>
  </div>;
}

type topic_props = {
  rows: sample_row[];
  withheld: boolean;
  selected: topic_name | null;
  select: (topic: topic_name | null) => void;
};

export function TopicChart({ rows, withheld, selected, select }: topic_props): ReactElement {
  const [show_method, set_method] = useState<boolean>(false);
  const topics: topic_name[] = ["Billing", "Delivery", "Missing"];
  const groups: group[] = topics.map((name: topic_name, i: number): group => ({
    label: name, color: name === "Missing" ? amber : colors[i]!,
    count: rows.filter((row: sample_row): boolean => (row.topic ?? "Missing") === name).length,
  }));
  return <section className="panel chart_card" aria-labelledby="topic_title">
    <div className="chart_heading">
      <h2 id="topic_title">Topic distribution</h2>
      <button className="info" aria-label="How topics are counted" onClick={(): void => set_method(true)}><Info /></button>
      {!withheld && <span className="unit">1 tile = 1 row</span>}
    </div>
    {withheld ? <div className="withheld"><LockKeyhole /><strong>Topic labels withheld</strong>
      <span>The test split has no public topic labels.</span></div> :
      <Breakdown groups={groups} field="topic" selected={selected && topics.indexOf(selected)}
        select={(i: number | null): void => select(i === null ? null : topics[i]!)} />}
    {show_method && <Modal title="Topic distribution" close={(): void => set_method(false)}>
      <p>Each tile represents one request. Percentages use all {rows.length} previewed rows, before filters.</p>
      <p>Missing means a row has no topic. Withheld means the publisher does not share labels for that split.</p>
      <p>Select a topic to filter records and images. Select it again to clear the filter.</p>
    </Modal>}
  </section>;
}

export type bin = { low: number; high: number; count: number; label: string };
type histogram_props = {
  bins: bin[];
  selected: number | null;
  select: (index: number | null) => void;
  field: string;
};

export function Histogram({ bins, selected, select, field }: histogram_props): ReactElement {
  const step: number = Math.max(1, Math.ceil(Math.max(...bins.map((item: bin): number => item.count)) / 4));
  return <div className="histogram" role="group" aria-label={`Filter by ${field}`}>
    {[4, 3, 2, 1, 0].map((line: number): ReactElement => (
      <div aria-hidden="true" key={line} className="gridline" style={{ bottom: `${line * 25}%` }}>
        <span>{line * step}</span>
      </div>
    ))}
    {bins.map(({ low, count, label }: bin, i: number): ReactElement => {
      const detail: string = `${label}, ${count} ${count === 1 ? "row" : "rows"}`;
      return <button key={i} aria-label={detail} disabled={!count} aria-pressed={selected === i}
        onClick={(): void => select(i === selected ? null : i)}>
        <span className="bar" style={{ height: `${100 * count / (4 * step)}%` }} />
        <span className="bar_tip">{detail}</span>
        {i % 2 === 0 && (i === 0 || i < bins.length - 1) && <span className="tick">{low}</span>}
      </button>;
    })}
    <span aria-hidden="true" className="tick end">{bins.at(-1)?.high}</span>
  </div>;
}

export const bin_width: number = 20;
export function length_label(start: number): string {
  return `${start}–${start + bin_width - 1} characters`;
}
type length_props = {
  rows: sample_row[];
  selected: number | null;
  select: (start: number | null) => void;
};

export function LengthChart({ rows, selected, select }: length_props): ReactElement {
  const [show_method, set_method] = useState<boolean>(false);
  const size: number = Math.max(10, Math.ceil((Math.max(...rows.map((row: sample_row): number => row.length)) + 1) / bin_width));
  const bins: bin[] = Array.from({ length: size }, (_, i: number): bin => {
    const low: number = i * bin_width;
    const high: number = low + bin_width;
    return { low, high, label: length_label(low),
      count: rows.filter((row: sample_row): boolean => row.length >= low && row.length < high).length };
  });
  return <section className="panel chart_card" aria-labelledby="length_title">
    <div className="chart_heading">
      <h2 id="length_title">Message length</h2>
      <button className="info" aria-label="How message length is measured" onClick={(): void => set_method(true)}><Info /></button>
      <span className="unit">Characters</span>
    </div>
    <Histogram bins={bins} field="message length" selected={selected === null ? null : selected / bin_width}
      select={(i: number | null): void => select(i === null ? null : i * bin_width)} />
    {show_method && <Modal title="Message length" close={(): void => set_method(false)}>
      <p>Bars count all {rows.length} previewed messages in groups of 20 characters. We count Unicode code points, including spaces.</p>
      <p>Select a bar to filter the records. Select it again to clear this range. Both charts keep the original sample in view.</p>
    </Modal>}
  </section>;
}
