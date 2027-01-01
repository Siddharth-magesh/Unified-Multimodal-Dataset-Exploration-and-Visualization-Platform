# Release 07 · Graphs and 3D data

**Proposed outcome.** People can examine a network or a 3D scene, select individual objects and tell which parts a reduced view omits. Build on linked selections and size limits from [01](../01_inspection/README.md) and spatial conventions from [06](../06_time_and_place/README.md).

## Milestones

1. **Choose supported structures.** Review a network with directed connections, a cloud of 3D points and a surface built from faces. Identify required IDs, dimensions, units and format limits.
2. **Inspect a network.** Show nodes, links, isolated nodes, repeated edges and connectivity. Explain which network the statistics describe when only a neighborhood is drawn.
3. **Inspect a 3D object.** Support deliberate movement, reset, selection and readable geometry summaries. Preserve orientation, units and any linked annotations.
4. **Reduce large views.** Explain which points or connections were omitted. Offer a bounded view on devices with limited graphics memory and an equivalent table for key facts.
5. **Relate views.** A selected point or node should reveal the correct source information. Keep mathematical graph positions distinct from physical coordinates.
6. **Trial and release.** Review malformed structures, disconnected components, extreme coordinates and large inputs. Verify safe recovery when rendering is unavailable.

## Release evidence

A small directed network yields independently verified counts. Users can distinguish an isolated node from a hidden one. A reference object preserves scale and a known selected point after rotation. A reduced view states exactly what was reduced. Use [graphs and 3D cases](../../analysis/views/graphs_and_3d.md).

## Limits and recovery

Defer editing, reconstruction and simulation. If a viewer exceeds device limits, stop drawing, preserve the selection where possible and show trusted counts, dimensions and limitations.
