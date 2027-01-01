# Release 06 · Time and place

**Proposed outcome.** A researcher can tell where and when observations were collected, which periods or areas are missing and whether comparisons are fair. Use the selection rules in [01](../01_inspection/README.md) and comparison rules in [03](../03_comparison/README.md).

## Milestones

1. **Establish meaning.** Review examples with time zones, irregular intervals, different measurement units, coordinate systems and varying precision. Separate event time from upload time.
2. **Explore time.** Show trends, gaps, repeated time marks and multiple series. Let users inspect aggregation intervals and original observations.
3. **Explore place.** Map permitted points or regions and provide a readable table of coverage. Show approximations and exclude sensitive precision. Check permission before sending coordinates to a map service.
4. **Connect the views.** Selecting an interval should update the map and counts consistently. Distinguish no measurement from a recorded zero.
5. **Investigate patterns.** Offer recurring patterns, relationships across time and unusual values only where the observations support them. Show the method and its limitations.
6. **Trial and release.** Check clock changes, map boundaries, sparse regions, missing observations, performance and privacy. Ask users what the map leaves out.

## Release evidence

Reconcile a known series across a daylight saving change. Show a gap without inventing readings. Explain why two regions cannot be compared by raw count alone. Verify that restricted coordinates never reach a map, a log or a shared output. Review the [time and map examples](../../analysis/views/time_and_maps.md).

## Limits and recovery

Defer forecasting and causal claims. If the time zone or spatial units are unclear, show original values with the limitation. Disable geographic detail where it could expose individuals.
