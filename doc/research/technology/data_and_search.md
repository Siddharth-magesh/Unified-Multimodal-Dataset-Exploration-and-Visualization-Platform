# Reading, storing and searching data

These choices serve different needs. Evaluate only the rows required by the agreed release. A preview may not require a permanent copy of the data.

| Need | Candidates to investigate | Decision exercise |
| --- | --- | --- |
| Read tables under a limit | [DuckDB](https://duckdb.org/docs/), [Polars](https://docs.pola.rs/), [PyArrow](https://arrow.apache.org/docs/python/) or the source's preview service | Read selected fields from delimited text and a column-based file such as Parquet. Measure actual bytes and peak memory. Try late type changes and a cancelled read. |
| Store small amounts of project state | [SQLite](https://sqlite.org/docs.html) or [PostgreSQL](https://www.postgresql.org/docs/) | Compare a single-user trial with simultaneous updates, separate users, backups and recovery. Identify when a managed database becomes justified. |
| Keep approved large files | Temporary processing, a managed file service or object storage such as [S3](https://docs.aws.amazon.com/s3/) | Compare access controls, read limits, deletion, region and transfer cost. The [project drive](../../data/storage/project_drive.md) has a separate research role. |
| Find datasets by words | Provider search, database text search or [OpenSearch](https://docs.opensearch.org/) | Compare exact IDs, phrases, language changes, misspellings, result freshness, incomplete provider coverage and removal. |
| Find similar items | A direct comparison on a small collection, [pgvector](https://github.com/pgvector/pgvector) or a managed vector search service | Measure useful matches, filtering by permissions, replacement cost, update delay and deletion. Start only after [model evaluation](../ai/evaluation.md). |
| Keep relationships | A table of evidence and references, or a graph database such as [Neo4j](https://neo4j.com/docs/) | Trace a collection through editions, papers and models. Check how much work is needed to correct one false link. |

## File and workload questions

- Can the source return just the selected columns and records? A small visible table may still require a very large transfer. Test compressed files and sources that cannot read a range.
- How will delimited files preserve leading zeros, quoted newlines, date formats and missing markers? What happens to nested JSON lists, mixed types and unsupported encodings?
- At what size or level of concurrent use do delays become unacceptable? Measure the same query with empty and populated temporary storage. Separate provider delay from computation.
- Can every temporary copy, profile and search entry be traced to the permission that allowed it? What happens when two users have different rights or the source is removed?

Keep a second copy only if the measured benefit, cost and rights justify it. Evaluate a new database when the existing option fails an important task or makes safe operation too costly.
