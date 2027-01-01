# Time series and maps

A sensor dataset might contain station, time, reading, unit and location. Before drawing a trend or map, establish what each field represents and whether the locations can be shown safely.

## Time

- Distinguish observation time, collection period and publication time. Preserve the source time zone and explain any conversion. Sort by time within each series.
- Show gaps, duplicates and irregular intervals. State whether a summarized interval uses a total, mean, last reading or another rule. Keep absent readings distinct from zero.
- Show related measurements with clear scales and units. For recurring patterns, state the expected cycle and how many cycles were observed.
- To examine autocorrelation, explain that the view compares readings with earlier readings in the same series. Show the time gap used and whether observations are evenly spaced.
- Mark unusual values with the rule that flagged them. A broken sensor, a changed unit and a genuine extreme can all look similar.

## Place

Confirm the coordinate system, axis order, distance units, boundaries and level of precision. If these are unknown, provide the original fields with a warning. Display only the permitted precision. Avoid exposing hidden exact coordinates through labels, exports or requests to a third party.

Use points for individual observations where safe, regions for approved summaries and a table for readers who cannot use the map. Distinguish raw counts from counts per person, area or measurement period. Document regions omitted because of low counts or missing boundaries.

## Review example

Station A sends one reading every minute and station B sends one every hour. A denser cluster around A may reflect reporting frequency. Show distinct stations as well as readings. A missing hour during a clock change requires a different explanation from a failed sensor.
