import { useEffect, useState, type ChangeEvent, type ReactElement } from "react";
import { FileJson, FileText, FlaskConical, Image, Info, Search, Table2, type LucideIcon } from "lucide-react";
import { examples, source_schema, type live_source, type selection } from "./preview";

type item = Omit<live_source, "kind"> & { kind: live_source["kind"] | "example" };
const providers: live_source["provider"][] = ["Hugging Face", "Kaggle"];
const local: item[] = providers.map((provider): item => ({
  title: "Support Topics", provider, source_url: examples[provider], kind: "example",
}));
const icons: Record<item["kind"], LucideIcon> = {
  example: FlaskConical, plain_text: FileText, listing: Info, parquet: Table2, jsonl: FileJson, text: FileText, paired: Image, fashion: Image, table: Table2, metadata: Info,
};
type library_props = {
  choose: (input: selection) => void;
  active: string;
  compact?: boolean;
};

export function Library({ choose, active, compact }: library_props): ReactElement {
  const [sources, set_sources] = useState<live_source[] | null>(null);
  const [query, set_query] = useState<string>("");
  useEffect((): (() => void) => {
    const controller: AbortController = new AbortController();
    void fetch("/api/sources", { signal: controller.signal })
      .then((response: Response): Promise<unknown> => response.json())
      .then((content: unknown): void => set_sources(source_schema.array().parse(content)))
      .catch((): void => { if (!controller.signal.aborted) set_sources([]); });
    return (): void => controller.abort();
  }, []);
  const matches = (source: item): boolean =>
    `${source.provider} ${source.title} ${source.kind}`.toLowerCase().includes(query.toLowerCase().trim());
  const groups: [string, item[]][] = [
    ["Local examples", local.filter(matches)],
    ...providers.map((name): [string, item[]] => [
      name, (sources ?? []).filter((source: live_source): boolean => name === source.provider && matches(source)),
    ]),
  ];

  return <div className="library">
    {!compact && <h2>Datasets</h2>}
    <label className="search"><Search />
      <input type="search" aria-label="Find a dataset" placeholder="Find a dataset" autoComplete="off"
        value={query} onChange={(event: ChangeEvent<HTMLInputElement>): void => set_query(event.target.value)} />
    </label>
    {groups.map(([name, items]): ReactElement | null => !items.length ? null :
      <section key={name} aria-label={name}>
        <h3>{name}</h3>
        {items.map((source: item): ReactElement => {
          const Icon: LucideIcon = icons[source.kind];
          const subtitle: string = source.kind === "example" ? source.provider :
            source.kind === "metadata" ? "Metadata only" : source.kind === "jsonl" ? "JSONL" :
              source.kind === "parquet" ? "Parquet" : source.kind === "plain_text" ? "Plain text" : "";
          return <button key={source.source_url} aria-current={active === source.source_url ? "page" : undefined}
            onClick={(): void => choose({ source_url: source.source_url, split: source.kind === "example" ? "training" : null })}>
            <Icon /><span>{source.title}{subtitle && <small>{subtitle}</small>}</span>
          </button>;
        })}
      </section>)}
    {!sources ? <p>Loading public datasets…</p> : !sources.length ? <p>The public list is unavailable.</p> :
      !groups.some(([, items]): boolean => items.length > 0) && <p>No datasets match this search.</p>}
  </div>;
}
