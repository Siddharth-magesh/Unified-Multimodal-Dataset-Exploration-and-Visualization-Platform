# Choosing visualization tools

A candidate has to answer a user question on the devices people use. Compare a readable table or short summary with each proposed graphic. Verify keyboard access and explanatory text independently of a library's feature list.

| Need | Candidates and references | Example to compare |
| --- | --- | --- |
| Tables and linked charts | Native browser tables, [Vega-Lite](https://vega.github.io/vega-lite/), [Apache ECharts](https://echarts.apache.org/) or [Plotly](https://plotly.com/javascript/) | Select missing labels in a chart, reach the matching rows, read the count without a mouse and clear the selection. |
| Large or highly customized views | [D3](https://d3js.org/) with browser drawing tools or [deck.gl](https://deck.gl/) | Preserve selection and a readable alternative when reducing a large plot. Compare memory use and effort to maintain it. |
| Annotated images and timed media | Native browser image, audio and video controls, [OpenSeadragon](https://openseadragon.github.io/) or [wavesurfer.js](https://wavesurfer.xyz/) | Keep a box aligned after rotation, seek to a transcript interval and stop all reads on cancellation. |
| Maps | [Leaflet](https://leafletjs.com/) or [MapLibre](https://maplibre.org/) | Show safe location precision without exposing coordinates to an unauthorized service. Check map data licenses separately. |
| Graphs and 3D | [Cytoscape.js](https://js.cytoscape.org/) for networks and [Three.js](https://threejs.org/) for 3D scenes | Select a known node or point after reducing the view. Confirm reset, labels, orientation and fallback on a device with limited graphics. |

For each trial record time to first useful view, behavior when resizing, keyboard path, screen reader experience, maximum safe record count, memory after leaving the page, export rights when relevant and effort to match [shared page behavior](../../product/experience/page_behavior.md).

A tool that excels for one specialized view need not control the entire interface. Add a specialist only when a common approach cannot meet the reviewed requirement.
