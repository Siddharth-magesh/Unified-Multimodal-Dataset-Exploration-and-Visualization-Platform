# Graphs and 3D data

A graph describes connections. A 3D dataset describes positions or surfaces. Both can be too large to draw in full. State whether each count describes the original data, a selection or the part currently drawn.

## Networks

- Define a node, an edge, direction, weight and the meaning of repeated connections. Identify links to missing nodes and decide how to report them.
- Offer counts, connections per node, groups of connected nodes and isolated nodes. For directed graphs, distinguish incoming from outgoing connections.
- Select a node to inspect its neighbors and source fields. Explain what was excluded by a depth or size limit. A layout chosen for readability need not represent real distance.

**Hand check.** Nodes A, B, C and D have directed links A to B, B to A and B to C. There are four nodes, three links and one isolated node. From C no outgoing link reaches B. A view ignoring direction answers a different question.

## 3D points and surfaces

- Establish axes, origin, scale, physical units, valid coordinates and how any camera, image or label relates to the scene.
- Show object count, points or faces, coordinate ranges, missing values and a bounded preview. Explain how the preview selected points or simplified surfaces.
- Allow rotation, inspection and reset with keyboard alternatives. Provide readable dimensions and a selection summary. Do not infer physical size without known units.

**Hand check.** A reference object is two meters wide. A file describing the same object in centimeters should show 200 centimeters. Verify conversion, orientation and selection after rotation. If a reduced view hides a small feature, label the reduction and preserve the full-data dimensions only if independently known.
