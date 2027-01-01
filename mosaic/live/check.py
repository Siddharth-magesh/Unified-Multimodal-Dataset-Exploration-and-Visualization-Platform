"""Optional live evidence. No row text, links containing signatures or images in the report."""

from argparse import ArgumentParser, Namespace

from .catalog import (bundle_part, compression_details, dataset, gallery_part, hf_base, kaggle_base, live_preview, parquet_details, parquet_files,
                      parquet_selection, reviewed, source, stopped, zip_selection)
from .jsonl import jsonl_range
from .kaggle import prompt_range
from .runner import load_preview
from .transport import max_bytes, range_size

parts: dict[str, str] = {
    "HuggingFaceTB/cosmopedia": "auto_math_text/train",
    "zalando-datasets/fashion_mnist": "fashion_mnist/train",
    "zalando-research/fashionmnist": "fashion-mnist_train.csv",
}


def compare_editions(item: dataset) -> None:
    """Compare the complete in-memory sample without printing or retaining its contents."""
    part: str | None = parts.get(item.slug)
    base: live_preview = load_preview(item.address, part)
    verify_sample(item, base)
    link: str
    for link in item.edition_links:
        pinned: live_preview = load_preview(link, part)
        verify_sample(item, pinned)
        if (base.parquet != pinned.parquet or base.parts != pinned.parts or base.part != pinned.part or base.file_bytes != pinned.file_bytes
                or base.publisher_total != pinned.publisher_total
                or base.license != pinned.license or base.rows != pinned.rows):
            raise stopped("The edition link did not reproduce the reviewed sample within limits.")
        print(item.slug, item.version, link.split("/")[-2], pinned.part, f"rows={len(pinned.rows)}",
              f"images={sum(row.thumbnail is not None for row in pinned.rows)}",
              f"canonical_bytes={base.read_bytes}", f"edition_bytes={pinned.read_bytes}",
              f"ms={pinned.elapsed_ms}", flush=True)


def verify(item: dataset) -> None:
    result: live_preview = load_preview(item.address, parts.get(item.slug))
    images: int = sum(row.thumbnail is not None for row in result.rows)
    count: int = len(result.rows)
    print(item.slug, item.version, result.part, f"rows={count}", f"images={images}",
          f"dataset_bytes={result.dataset_bytes}", f"file_bytes={result.file_bytes}",
          f"archive_bytes={result.archive_bytes}", f"sample_bytes={result.sample_bytes}",
          f"total_bytes={result.read_bytes}", f"ms={result.elapsed_ms}", flush=True)
    verify_sample(item, result)


def verify_sample(item: dataset, result: live_preview) -> None:
    count: int = len(result.rows)
    if not 0 < result.read_bytes <= max_bytes or result.elapsed_ms > 10_000:
        raise stopped("Preview exceeded its budget.")
    if item.kind == "metadata":
        if count or result.sample_bytes:
            raise stopped("Unexpected reads on a metadata-only dataset.")
        return
    if not 0 < count <= 100 or not result.dataset_bytes:
        raise stopped("No usable partial sample was confirmed.")
    if item.kind == "plain_text":
        if (result.sample_bytes != range_size or result.file_bytes is None or result.part not in item.files
                or not result.sample_bytes <= result.read_bytes < result.file_bytes or result.publisher_total is not None
                or any(row.index != i or not isinstance(row.cells.get("text"), str) or row.shortened
                       for i, row in enumerate(result.rows))):
            raise stopped("The provider did not confirm a partial file with complete, numbered lines.")
        print(f"complete_lines={count}", f"blank_lines={sum(not row.cells['text'].strip() for row in result.rows)}",
              flush=True)
        return
    if item.kind == "parquet":
        info: parquet_details | None = result.parquet
        if (not info or result.part not in item.files or not result.file_bytes
                or not result.publisher_total or not 0 < result.sample_bytes
                or not 12 < info.index_bytes < info.index_bytes + result.sample_bytes <= result.read_bytes
                or result.read_bytes >= result.file_bytes or not 0 < info.expanded_bytes <= 32 * 1024 * 1024
                or not info.groups_read or info.selection.row_count != count
                or info.selection.start_row + count - 1 > result.publisher_total
                or any(row.index != info.selection.start_row - 1 + i or list(row.cells) != info.selection.columns
                       for i, row in enumerate(result.rows))):
            raise stopped("The selected Parquet records or transfer counts could not be verified.")
        return
    if item.kind == "jsonl":
        if (result.sample_bytes != jsonl_range or result.file_bytes is None
                or result.read_bytes >= result.file_bytes or result.part not in item.files
                or result.read_bytes < result.sample_bytes or result.publisher_total is not None
                or any(row.index != index or row.value_types is None
                       or row.value_types.keys() != row.cells.keys() for index, row in enumerate(result.rows))):
            raise stopped("Missing evidence of a partial JSONL sample with intact fields.")
        return
    if item.provider == "Hugging Face" and (result.publisher_total is None or count >= result.publisher_total):
        raise stopped("A partial viewer sample was not confirmed.")
    if item.kind != "table" and result.read_bytes >= result.dataset_bytes:
        raise stopped("Read volume exceeds the listed dataset size.")
    if item.kind == "paired" and not all(
        row.thumbnail and row.cells.get(item.text_field or "") and row.width and row.height
        for row in result.rows
    ):
        raise stopped("One or more sampled descriptions lack a verified picture.")
    if item.provider == "Kaggle" and item.kind == "paired":
        if result.sample_bytes <= prompt_range or not result.file_bytes or result.file_bytes <= prompt_range:
            raise stopped("No partial image sample confirmed.")
    elif item.provider == "Kaggle" and (
        result.sample_bytes != range_size or not result.archive_bytes or not result.compression
        or result.compression.member != result.part or result.compression.method != "zip"
        or result.sample_bytes + result.compression.index_bytes >= result.archive_bytes
    ):
        raise stopped("Missing proof of a partial archive.")
    if item.kind == "fashion" and sum(row.thumbnail is not None for row in result.rows) != 12:
        raise stopped("Did not receive all 12 thumbnails.")


def compare_parquet() -> None:
    """Cross-check matching files without logging or saving individual values."""
    files: list[dataset] = [item for item in reviewed if item.kind == "parquet"]
    if len(files) != 2 or files[0].provider == files[1].provider:
        raise stopped("The Parquet comparison needs both reviewed public mirrors.")
    cases: list[tuple[str, parquet_selection | None]] = [
        (parquet_files[0], None),
        (parquet_files[1], None),
        (parquet_files[0], parquet_selection(
            columns=["flight_date_local_origin", "cancelled", "arr_delay_min"], start_row=122_879, row_count=5,
        )),
    ]
    name: str
    selection: parquet_selection | None
    for name, selection in cases:
        reference: live_preview | None = None
        item: dataset
        for item in files:
            link: str = item.edition_links[0] if selection else item.address
            result: live_preview = load_preview(link, name, parquet=selection)
            verify_sample(item, result)
            info: parquet_details | None = result.parquet
            if not info or (selection and len(info.groups_read) != 2):
                raise stopped("Expected a verified Parquet selection across both groups.")
            print(item.provider, name, f"rows={len(result.rows)}/{result.publisher_total}",
                  f"columns={len(info.selection.columns)}/{len(info.fields)}", f"groups={info.groups_read}",
                  f"file_bytes={result.file_bytes}", f"index_bytes={info.index_bytes}",
                  f"column_bytes={result.sample_bytes}", f"total_bytes={result.read_bytes}",
                  f"expanded_bytes={info.expanded_bytes}", f"ms={result.elapsed_ms}", flush=True)
            if reference and (reference.rows != result.rows or reference.parquet != info
                              or reference.publisher_total != result.publisher_total
                              or reference.file_bytes != result.file_bytes):
                raise stopped("The two providers returned different Parquet samples.")
            reference = result
        print("The projected rows and field types match on both providers.", flush=True)


def verify_automatic() -> None:
    """Use public examples outside the catalogue. No data or signed addresses in the output."""
    examples: tuple[tuple[str, str | None, str], ...] = (
        (hf_base + "scikit-learn/iris", None, "table"),
        (kaggle_base + "uciml/iris", None, "table"),
        (hf_base + "Imperius/ru-classic", "corpus_clean.norm.txt", "plain_text"),
        (hf_base + "nvidia/OpenScience", "OS-Q2.5-32B-10.jsonl", "jsonl"),
        (hf_base + "nvidia/OpenMathReasoning", "data/additional_problems-00000-of-00001.parquet", "parquet"),
        (kaggle_base + "samuelpombourcq/us-flight-delays-and-cancellations-2025-2026", "flights.parquet", "parquet"),
        (hf_base + "stanfordnlp/imdb", None, "listing"),
    )
    reference: live_preview | None = None
    address: str
    filename: str | None
    expected: str
    for address, filename, expected in examples:
        result: live_preview = load_preview(address, None)
        if filename:
            if (not result.listing or result.kind != "listing" or result.listing.attempted_part
                    or not any(f.name == filename and not f.reason for f in result.listing.files)):
                raise stopped("The expected file is unavailable. Recheck the edition and permissions.")
            print(result.provider, "file list", result.read_bytes, "bytes", result.elapsed_ms, "ms", flush=True)
            segment: str = "tree" if address.startswith(hf_base) else "versions"
            result = load_preview(f"{address}/{segment}/{result.revision}", filename)
        print(result.provider, result.title, result.revision, result.kind, f"rows={len(result.rows)}",
              f"file_bytes={result.file_bytes}", f"sample_bytes={result.sample_bytes}",
              f"index_bytes={result.parquet.index_bytes if result.parquet else 0}",
              f"total_bytes={result.read_bytes}", f"ms={result.elapsed_ms}", flush=True)
        if (not result.listing or result.kind != expected or result.elapsed_ms >= 10_000
                or result.read_bytes > max_bytes or result.listing.attempted_part):
            raise stopped("The automatic preview or permission decision changed. Check the current source.")
        if expected == "table":
            if reference and (reference.rows != result.rows or reference.detected_fields != result.detected_fields):
                raise stopped("Iris records or detected fields differed across providers.")
            reference = result


def verify_compressed() -> None:
    examples: tuple[tuple[str, str, str, str, str], ...] = (
        (kaggle_base + "guslovesmath/shakespeare-plays-dataset", "1", "shakespeare_plays.csv", "zip", "table"),
        (kaggle_base + "bwandowando/479k-english-words", "5", "words.txt", "zip", "plain_text"),
        (hf_base + "gfissore/arxiv-abstracts-2021", "e4c5fbd4dec8e46a5dc869216fe1c94cc585757a",
         "arxiv-abstracts.jsonl.gz", "gzip", "jsonl"),
        (hf_base + "docketx/us-statutes", "c5d335e0029a65b400fbe37392e9c31e3590dca6",
         "data/ak/statutes.jsonl.gz", "gzip", "jsonl"),
    )
    address: str
    version: str
    name: str
    method: str
    kind: str
    for address, version, name, method, kind in examples:
        segment: str = "tree" if address.startswith(hf_base) else "versions"
        link: str = f"{address}/{segment}/{version}"
        sample: live_preview = load_preview(link, None)
        if sample.kind == "listing" and sample.listing and not sample.listing.attempted_part:
            if not any(file.name == name and not file.reason for file in sample.listing.files):
                raise stopped("The expected compressed file is no longer available.")
            print(sample.provider, "file list", sample.read_bytes, "bytes", sample.elapsed_ms, "ms", flush=True)
            sample = load_preview(link, name)
        info: compression_details | None = sample.compression
        if (not info or info.method != method or sample.part != name or sample.kind != kind
                or not sample.listing or not sample.listing.terms or not 1 <= len(sample.rows) <= 100
                or not sample.archive_bytes or sample.sample_bytes + info.index_bytes >= sample.archive_bytes
                or not 0 < sample.sample_bytes <= range_size or sample.read_bytes > max_bytes
                or info.expanded_bytes > (jsonl_range if kind == "jsonl" else range_size) or sample.elapsed_ms >= 10_000):
            raise stopped("The compressed sample, edition or partial read could not be verified.")
        print(sample.provider, sample.title, version, name, method, f"rows={len(sample.rows)}",
              f"archive_bytes={sample.archive_bytes}", f"index_bytes={info.index_bytes}",
              f"sample_bytes={sample.sample_bytes}", f"expanded_bytes={info.expanded_bytes}",
              f"total_bytes={sample.read_bytes}", f"ms={sample.elapsed_ms}", flush=True)


def verify_images() -> None:
    """Exercise public image collections and record links without retaining any images."""
    cases: tuple[tuple[str, str | None, str], ...] = (
        (hf_base + "Toolster/jpeg-variants-test-images/tree/fdb8759cedc17d99da3d25d6944af5ab732fbb53",
         None, "file_name"),
        (kaggle_base + "meahadihasan/paired-lighting-shapes/versions/1", "manifest.csv", "image"),
        (hf_base + "hf-internal-testing/transformers-synthetic-assets/tree/ebbc5c6ba1e8883ddafd0492ff1762825cb8008f",
         None, "File"),
        (kaggle_base + "reevald/geometric-shapes-mathematics/versions/4", gallery_part, "File"),
    )
    link: str
    part: str | None
    field: str
    for link, part, field in cases:
        sample: live_preview = load_preview(link, part)
        loaded: int = sum(bool(row.thumbnail) for row in sample.rows)
        if (not sample.images or not sample.listing or not sample.listing.terms or not 1 <= loaded <= 12
                or sample.images.field != field or (sample.images.mode == "files") != (field == "File")
                or not 0 < sample.images.read_bytes <= sample.read_bytes <= max_bytes
                or not sample.dataset_bytes or sample.read_bytes >= sample.dataset_bytes or sample.elapsed_ms >= 10000):
            raise stopped("Could not verify the image sample, row links or transfer limits.")
        print(sample.provider, sample.title, sample.revision, sample.images.mode, f"rows={len(sample.rows)}",
              f"loaded={loaded}", f"dataset_bytes={sample.dataset_bytes}", f"sample_bytes={sample.sample_bytes}",
              f"image_bytes={sample.images.read_bytes}", f"total_bytes={sample.read_bytes}",
              f"ms={sample.elapsed_ms}", flush=True)


def verify_archives() -> None:
    """A directory read must not select a member. Each new choice must match the original edition."""
    cases: tuple[tuple[str, str, tuple[str, str]], ...] = (
        (hf_base + "DataDock/census.gov-acs/tree/acc516811801420d61358e29a5e774ea8f7192f6",
         "www2.census.gov/programs-surveys/acs/summary_file/2018/prototype/1YRData/acsdt1y2018.zip",
         ("acsdt1y2018-b00001.dat", "acsdt1y2018-b01001a.dat")),
        (kaggle_base + "samuelpombourcq/us-flight-delays-and-cancellations-2025-2026/versions/1",
         bundle_part, ("daily_airport_stats.csv", "airlines.csv")),
    )
    link: str
    part: str
    names: tuple[str, str]
    for link, part, names in cases:
        overview: live_preview = load_preview(link, part)
        if (overview.kind != "archive" or not overview.archive or overview.rows or overview.sample_bytes
                or not overview.archive_bytes or overview.read_bytes >= overview.archive_bytes
                or overview.read_bytes > max_bytes or overview.elapsed_ms >= 10000):
            raise stopped("The ZIP directory could not be verified within the preview limits.")
        print(overview.provider, overview.title, overview.revision, f"files={len(overview.archive.members)}",
              f"archive_bytes={overview.archive_bytes}", f"index_bytes={overview.archive.index_bytes}",
              f"total_bytes={overview.read_bytes}", f"ms={overview.elapsed_ms}", flush=True)
        name: str
        for name in names:
            member: zip_selection = zip_selection(directory_id=overview.archive.directory_id, name=name)
            sample: live_preview = load_preview(link, part, member=member)
            info: compression_details | None = sample.compression
            if (not info or info.method != "zip" or info.member != name or sample.kind != "table" or
                    sample.archive != overview.archive or sample.archive_bytes != overview.archive_bytes or
                    not 1 <= len(sample.rows) <= 100 or sample.read_bytes > max_bytes or
                    sample.read_bytes >= overview.archive_bytes or sample.elapsed_ms >= 10000):
                raise stopped("A selected ZIP table could not be verified.")
            print(name, f"rows={len(sample.rows)}", f"index_bytes={info.index_bytes}",
                  f"sample_bytes={sample.sample_bytes}", f"expanded_bytes={info.expanded_bytes}",
                  f"total_bytes={sample.read_bytes}", f"ms={sample.elapsed_ms}", flush=True)


if __name__ == "__main__":
    parser: ArgumentParser = ArgumentParser(description=__doc__)
    parser.add_argument("--editions", action="store_true",
                        help="Compare dataset pages with edition links for Fashion-MNIST or the selected format.")
    parser.add_argument("--jsonl", action="store_true",
                        help="Check only the reviewed JSONL files on both providers.")
    parser.add_argument("--parquet", action="store_true",
                        help="Compare both Parquet files and a selection spanning two row groups.")
    parser.add_argument("--plain-text", action="store_true", help="Check the reviewed UTF-8 files on both providers.")
    parser.add_argument("--automatic", action="store_true", help="Check public records outside the catalogue.")
    parser.add_argument("--compressed", action="store_true", help="Verify partial ZIP and GZIP previews.")
    parser.add_argument("--images", action="store_true", help="Verify image galleries and linked records.")
    parser.add_argument("--archives", action="store_true", help="Browse and switch between ZIP members.")
    args: Namespace = parser.parse_args()
    if args.automatic or args.compressed or args.images or args.archives:
        if sum(vars(args).values()) != 1:
            parser.error("Run --automatic, --compressed, --images or --archives on its own.")
        try:
            if args.archives:
                verify_archives()
            elif args.images:
                verify_images()
            elif args.compressed:
                verify_compressed()
            else:
                verify_automatic()
        except stopped as error:
            print("Preview check stopped", error)
            raise SystemExit(1) from error
        raise SystemExit(0)
    if sum((args.parquet, args.jsonl, args.plain_text)) > 1:
        parser.error("Select one file format at a time.")
    if args.parquet and not args.editions:
        try:
            compare_parquet()
        except stopped as error:
            print("Parquet check stopped", error)
            raise SystemExit(1) from error
        raise SystemExit(0)
    selected: str | None = ("plain_text" if args.plain_text else "parquet" if args.parquet else
                            "jsonl" if args.jsonl else "fashion" if args.editions else None)
    failed: bool = False
    providers: set[source] = set()
    entry: dataset
    for entry in reviewed:
        if selected and entry.kind != selected:
            continue
        try:
            if args.editions:
                compare_editions(entry)
            else:
                verify(entry)
            providers.add(entry.provider)
        except stopped as exc:
            failed = True
            print(entry.slug, "stopped", exc)
    if not failed and providers != {"Hugging Face", "Kaggle"}:
        failed = True
        print("The selected check needs a reviewed dataset from each provider.")
    raise SystemExit(1 if failed else 0)
