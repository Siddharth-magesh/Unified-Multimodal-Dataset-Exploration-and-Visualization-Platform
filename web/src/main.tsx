import { useEffect, useRef, useState, type ChangeEvent, type FormEvent, type ReactElement, type RefObject } from "react";
import { createRoot } from "react-dom/client";
import {
  ArrowRight, BookOpen, ChevronDown, CircleHelp, Database, FlaskConical, Info, PanelLeft,
  Layers, Link2, LoaderCircle, X,
} from "lucide-react";
import "@fontsource-variable/inter";
import mark from "./mark.svg";
import {
  examples, initial_selection, original_url, use_preview,
  type preview, type selection, type split_name,
} from "./preview";
import { Modal } from "./modal";
import { Records } from "./records";
import "./style.css";
import { LiveDataset } from "./live";
import { Library } from "./library";

type choose = (input: selection | null) => void;
const initial: selection | null = initial_selection();

function Source({ provider }: { provider: preview["provider"] }): ReactElement {
  return <span className="source"><Database />{provider}</span>;
}

function Split({ value, choose }: { value: selection; choose: choose }): ReactElement {
  return (
    <label className="split">
      <Layers /> <span>Split</span>
      <select aria-label="Split" value={value.split ?? ""} onChange={(event: ChangeEvent<HTMLSelectElement>): void => {
        const split: split_name = event.target.value === "training" ? "training" : "test";
        choose({ source_url: value.source_url, split });
      }}>
        <option value="training">Training</option>
        <option value="test">Test</option>
      </select>
      <ChevronDown />
    </label>
  );
}

function Dataset({ data, choose }: { data: preview; choose: choose }): ReactElement {
  const [info, set_info] = useState<boolean>(false);
  const reference: string = data.source_url.slice("https://".length);
  const name: string = data.split === "training" ? "Training" : "Test";
  return (
    <>
      <div className="dataset_heading">
        <div>
          <div className="title_line">
            <h1>Support Topics</h1>
            <span className="example_label"><FlaskConical />Example data</span>
          </div>
          <div className="metadata">
            <Source provider={data.provider} /><span className="slash">/</span>
            <span>mosaic-demo</span><i /> <span>Revision {data.revision}</span><i /> <span>English</span>
          </div>
        </div>
        <div className="actions">
          <button className="secondary" aria-label="Dataset info" onClick={(): void => set_info(true)}><BookOpen />Dataset info</button>
          <button className="icon_button" aria-label="Close dataset" title="Close dataset" onClick={(): void => choose(null)}><X /></button>
        </div>
      </div>
      {!data.split ? (
        <section className="panel prompt">
          <Layers /><h2>Choose a split</h2>
          <p>Training includes topic labels. Test keeps them hidden.</p>
          <div className="choices">
            <button className="primary" onClick={(): void => choose({ source_url: data.source_url, split: "training" })}>Training</button>
            <button className="secondary" onClick={(): void => choose({ source_url: data.source_url, split: "test" })}>Test</button>
          </div>
        </section>
      ) : (
        <>
          <div className="sample">
            <Split value={data} choose={choose} />
            <span className="sample_note">
              First <strong>{data.rows.length}</strong> of <strong>{data.publisher_total?.toLocaleString("en-US")}</strong> rows
              <button className="info" aria-label="About this sample" onClick={(): void => set_info(true)}><Info /></button>
            </span>
          </div>
          <Records key={data.source_url + data.split} data={data} />
        </>
      )}
      {info && <Modal title="Dataset info" close={(): void => set_info(false)}>
        <p>Support Topics is an invented collection of support requests. Each row has a message, a date, a topic when available and any linked images.</p>
        <dl>
          <dt>Source</dt><dd>{data.provider} example</dd>
          <dt>Dataset</dt><dd>mosaic-demo/support-topics</dd>
          <dt>Revision</dt><dd>{data.revision} · English</dd>
          {data.split && <>
            <dt>Split</dt><dd>{name}</dd>
            <dt>Publisher total</dt><dd>{data.publisher_total?.toLocaleString("en-US")} rows</dd>
            <dt>Preview</dt><dd>First {data.rows.length} rows in date order</dd>
          </>}
          <dt>Terms</dt><dd>Local example data only</dd>
        </dl>
        <p>Charts describe the preview. Later rows may differ. Images are linked by request and unavailable images stay in their original place.</p>
        <h3>Example address</h3><code>https://{reference}</code>
      </Modal>}
    </>
  );
}

function Explorer(): ReactElement {
  const { state, open } = use_preview(initial);
  const [url, set_url] = useState<string>(initial?.source_url ?? "");
  const [collapsed, set_collapsed] = useState<boolean>(false);
  const [dialog, set_dialog] = useState<"examples" | "help" | null>(null);
  const input: RefObject<HTMLInputElement | null> = useRef<HTMLInputElement>(null);
  const heading: RefObject<HTMLElement | null> = useRef<HTMLElement>(null);
  const move_focus: RefObject<boolean> = useRef<boolean>(false);

  useEffect((): (() => void) => {
    if (window.location.search || window.location.hash || !["/", "/open"].includes(window.location.pathname)) {
      history.replaceState(null, "", "/open");
    }
    const leave: () => void = (): void => {
      open(null);
      set_dialog(null);
      set_url("");
    };
    window.addEventListener("pagehide", leave);
    return (): void => window.removeEventListener("pagehide", leave);
  }, []);
  useEffect((): void => {
    if (move_focus.current && state.kind !== "loading") {
      move_focus.current = false;
      if (state.kind === "empty") input.current?.focus();
      else heading.current?.focus();
    }
  }, [state]);

  function choose(value: selection | null): void {
    set_dialog(null);
    set_url(value?.source_url ?? "");
    history.replaceState(null, "", "/open");
    move_focus.current = true;
    open(value);
  }
  const active: string = state.kind === "ready" ? state.result.source_url : "";
  return (
    <div className={collapsed ? "workspace collapsed" : "workspace"}>
      <a className="skip" href="#explorer">Skip to preview</a>
      <header>
        <div className="nav">
          <div className="identity">
            <a href="/" aria-label="MOSAIC home" className="brand"><img src={mark} alt="" />MOSAIC</a>
            <button className="icon_button toggle" aria-label="Toggle datasets" aria-expanded={!collapsed}
              onClick={(): void => set_collapsed(!collapsed)}><PanelLeft /></button>
          </div>
          <form className="address" onSubmit={(event: FormEvent<HTMLFormElement>): void => {
            event.preventDefault();
            choose({ source_url: original_url(url.trim()), split: null });
          }}>
            <Link2 />
            <input aria-label="Dataset URL" value={url} ref={input} autoComplete="off" spellCheck={false}
              placeholder="Paste a Hugging Face or Kaggle dataset URL" maxLength={512} required
              onChange={(event: ChangeEvent<HTMLInputElement>): void => set_url(event.target.value)} />
            <button className="primary" type="submit" disabled={state.kind === "loading"}>Open <ArrowRight /></button>
          </form>
          <div className="nav_actions">
            <button className="browse" onClick={(): void => set_dialog("examples")}><Database />Datasets<ChevronDown /></button>
            <button className="help" aria-label="Help" onClick={(): void => set_dialog("help")}><CircleHelp /> Help</button>
          </div>
        </div>
      </header>
      <aside aria-label="Datasets">
        <Library choose={choose} active={active} />
      </aside>
      <main id="explorer" ref={heading} className="shell" tabIndex={-1}>
        {state.kind === "empty" && <section className="panel prompt">
          <Database /><h1>Explore a dataset</h1>
          <p>Paste a public Hugging Face or Kaggle dataset link, or choose an example.</p>
          <button className="secondary" onClick={(): void => set_dialog("examples")}><Database />Browse datasets</button>
        </section>}
        {state.kind === "loading" && <section className="panel prompt">
          <LoaderCircle className="loading" /><h2 role="status">Loading preview…</h2>
          {state.selection.split && <Split value={state.selection} choose={choose} />}
          <button className="secondary" onClick={(): void => choose(null)}>Cancel</button>
        </section>}
        {state.kind === "error" && <section className="panel prompt">
          <Info /><h1>Couldn’t open this dataset</h1>
          <p role="alert">{state.detail}</p>
          <div className="choices">
            {state.retryable && <button className="primary" onClick={(): void => choose(state.selection)}>Try again</button>}
            <button className="secondary" onClick={(): void => choose(null)}>Browse datasets</button>
          </div>
        </section>}
        {state.kind === "ready" && (state.result.example
          ? <Dataset data={state.result} choose={choose} />
          : <LiveDataset data={state.result} choose={choose} />)}
      </main>
      {dialog === "examples" && <Modal title="Datasets" close={(): void => set_dialog(null)}>
        <Library choose={choose} active={active} compact />
      </Modal>}
      {dialog === "help" && <Modal title="Using MOSAIC" close={(): void => set_dialog(null)}>
        <p>Paste a public Hugging Face or Kaggle dataset link. MOSAIC checks access and terms for CSV, TSV, JSONL, text, Parquet and image files. Open a ZIP to search its contents and preview one text file at a time. GZIP supports a single text stream. Choose a file if asked, or use Preview images to inspect the collection.</p>
        <p>JPEG, PNG and WebP pictures can appear beside records that name a file in the same edition. Check Image availability to find missing pictures. Transfer details shows how much MOSAIC read for the first 12 rows.</p>
        <code>{examples["Hugging Face"]}</code><code>{examples.Kaggle}</code>
        <h3>Open by prefix</h3>
        <p>Put the local MOSAIC address before the provider name. For example, open the following link.</p>
        <a className="example_link" href="/huggingface.co/datasets/mosaic-demo/support-topics">
          {window.location.origin}/huggingface.co/datasets/mosaic-demo/support-topics
        </a>
        <h3>Return to the same edition</h3>
        <p>Use Copy version link to save the provider address for this edition. Paste it here to reopen it. Choose the file or split again if prompted.</p>
        <p>Hugging Face links need a full revision after /tree/ or /commit/. Kaggle links use /versions/ followed by a number. MOSAIC checks the current edition and stops if a version link no longer matches.</p>
        <h3>Explore the preview</h3>
        <p>Each tile represents one previewed row. Select a group or a range to filter the records and images together. Open a row to see its fields. Charts always count the full preview. Close the dataset to discard your selection. Live previews are temporary. Private datasets and arbitrary files are unavailable.</p>
      </Modal>}
    </div>
  );
}

createRoot(document.getElementById("root")!).render(<Explorer />);
