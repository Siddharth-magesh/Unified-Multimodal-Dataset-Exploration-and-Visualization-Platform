# Release 01 · Parquet previews

On 2026-12-31 UTC, Codex verified two large public files from Arimancy LLC on both Hugging Face and Kaggle. The same files are available on both sites. This made it possible to compare the actual records and types returned by each provider. The checks cover these specific editions and files.

## Try a sample

Open [Hugging Face locally](http://127.0.0.1:8101/huggingface.co/datasets/Arimancy/bts-flights-weather) or [Kaggle locally](http://127.0.0.1:8101/www.kaggle.com/datasets/arimancy/observed-weather-us-flights) after [setup](../../../README.md). Both start at row 1 in `flights_weather_recent_24mo.parquet`. Choose `airport_hourly_weather.parquet` under **File** for weather observations.

1. Select **Edit sample**. Search the column list and select one to four columns. The list shows the field types from the file.
2. Choose a starting row and 1 to 100 consecutive rows. The last requested row must be within the file. **Apply sample** requests those columns and rows and clears the previous filters.
3. Try `flight_date_local_origin`, `cancelled` and `arr_delay_min` from row 122879 for five rows. This crosses a storage boundary. Open a row after sorting to check its original number.
4. **Transfer details** separates the provider listing, file index and column bytes. Filtering or sorting the current sample needs no further reads. Reopening a version link starts the default sample.

Parquet puts a block of rows together in a *row group*. Within that group, each column has its own section. Reading five rows can still require the whole section for each chosen column. Crossing a group boundary can require two sections per column.

## Live measurements

Each line below is one anonymous preview of 100 rows and four columns. Totals are response body bytes read by the server, excluding headers and other requests. Times include starting the isolated reader. Network conditions can change them.

| File and provider | File bytes | Index bytes | Column bytes | Provider metadata bytes | Total bytes read | Time |
| --- | --- | --- | --- | --- | --- | --- |
| Flights on Hugging Face | 1,176,263,775 | 2,513,983 | 481,597 | 6,189 | 3,001,769 | 3,500 ms |
| Flights on Kaggle | 1,176,263,775 | 2,513,983 | 481,597 | 26,225 | 3,021,805 | 4,469 ms |
| Hourly weather on Hugging Face | 270,323,856 | 476,458 | 176,833 | 6,189 | 659,480 | 2,312 ms |
| Hourly weather on Kaggle | 270,323,856 | 476,458 | 176,833 | 26,225 | 679,516 | 3,641 ms |

- **Flights** has 14,062,629 rows, 211 columns and 115 groups. The first preview uses `operating_carrier`, `origin_iata`, `dep_delay_min` and `distance_miles`.
- **Hourly weather** has 22,285,324 rows, 28 columns and 182 groups. The first preview uses `flight_category`, `temp_c`, `wind_speed_ms` and `wx_rain`.
- **Rows 122,879–122,883** of Flights returned the same five records from groups 1 and 2. The three columns above required 280,095 bytes. Totals were 2,800,267 bytes on Hugging Face and 2,820,303 on Kaggle.
- **Last three rows** reached group 115 for Flights and group 182 for Hourly weather on both sites. A timestamp was among the selected fields in each case. All four requests stayed below 3 MB each.

The file totals come from the index. All comparisons matched the chosen samples. The checks say nothing about the remaining values or how well the first records represent the rest of each file.

## Reading and limits

The server checks access, version, license, file list and storage destination. It requests the last eight bytes to locate the footer, verifies the four-byte header and reads just the footer. These three reads make up the index count. Each response must confirm the requested byte interval and file size with HTTP 206. An ignored range, a changed object or an unexpected destination stops the preview before the response body is read.

The server locates the selected columns in the relevant groups, checks their sizes together, and requests those exact ranges. [Apache Arrow for Python](https://arrow.apache.org/docs/python/generated/pyarrow.parquet.ParquetFile.html) 25.0.1 decodes the selected sections in memory. It receives no network address. This keeps provider and transfer checks in the existing reader. A database or query service would add setup for a task currently limited to 100 rows. The tradeoff is a native dependency and repeated index reads when a sample changes.

- The [automatic limits](build_plan.md) cover the entire preview, including the listing and index. They allow 10 MiB transferred, 32 MiB expanded, 512 MiB of worker memory and 10 seconds. The reader checks declared expansion before fetching columns and counts decoded batch sizes while processing. It writes no dataset files.
- This reader accepts a footer up to 4 MiB, up to 512 flat fields and 4,096 groups. One preview can touch at most two groups of up to one million rows each. Each text value can contain up to 4,096 characters. These implementation limits can be revisited with more examples.
- Supported types are text, whole numbers, floating-point numbers, booleans, dates and timestamps. Categories and numeric distributions use the current sample. A selection without numeric fields shows categories alone. Missing numbers stay out of the histogram. Nested columns, encrypted files, direct file links and unreviewed datasets remain unsupported.

## Editions and rights

[US Flights Joined to Observed Airport Weather](https://huggingface.co/datasets/Arimancy/bts-flights-weather), © 2026 Arimancy LLC, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The [license and attribution instructions](https://huggingface.co/datasets/Arimancy/bts-flights-weather/blob/b6888c82f0036d6927687f8fabe492af11e3d49f/LICENSE.txt) credit US DOT BTS, NOAA NCEI and OurAirports. MOSAIC selects records and columns, formats values and produces sample charts. The source files remain unchanged.

- [Hugging Face revision](https://huggingface.co/datasets/Arimancy/bts-flights-weather/tree/b6888c82f0036d6927687f8fabe492af11e3d49f) `b6888c82f0036d6927687f8fabe492af11e3d49f`
- [Kaggle version 2](https://www.kaggle.com/datasets/arimancy/observed-weather-us-flights/versions/2)

These operational flight and weather records are suitable for temporary local inspection under the published terms. Preserve the credit and keep individual records, aircraft identifiers and temporary storage links out of logs and test fixtures. Recheck [rights and privacy](../../data/rights_and_privacy.md) before other uses or editions.

## Verify again

After installing the locked dependencies, run these optional network checks from the repository root. The first compares both files and the five-row selection across providers. The second compares the default flight sample with its exact edition links. Neither prints individual values.

```powershell
.\.venv\Scripts\python.exe -m mosaic.live.check --parquet
.\.venv\Scripts\python.exe -m mosaic.live.check --parquet --editions
```

On Windows with Python 3.12, the edition links matched the default sample. Chrome checks covered pasted and prefixed URLs, file changes, keyboard controls, original row numbers, transfer details and small screens. The offline checks use a generated Parquet file to verify skipped columns, row alignment across groups and refusal of invalid ranges or excessive expansion. Linux and hosted performance remain unverified.
