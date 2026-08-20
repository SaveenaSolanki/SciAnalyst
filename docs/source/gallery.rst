Gallery
=======

The **Demo Gallery** shows every chart type with a real rendered example,
a plain-English description and the exact code: see
`gallery.html <https://saveenasolanki.github.io/SciAnalyst/gallery.html>`_
(and the CSV Analyst there to analyse your own data).

Highlight charts
----------------

.. list-table::
   :header-rows: 1

   * - Chart
     - Function
     - Purpose
   * - Raincloud plot
     - ``sa.raincloud(data, x='group', y='value')``
     - Violin + box + all points; Mann-Whitney U / Welch t
   * - Spline chart
     - ``sa.sc_spline(data, x='x', y='value', series='group')``
     - Smooth curve through points
   * - Sankey diagram
     - ``sa.sc_sankey(sources, targets, values)``
     - Flow quantities between nodes
   * - Dependency wheel
     - ``sa.sc_dependency_wheel(sources, targets, values)``
     - Directed circular flow
   * - Venn diagram
     - ``sa.sc_venn({'A':10,'B':12,'AB':3})``
     - Set overlaps
   * - 3D surface
     - ``sa.sc_3d_surface(X, Y, Z)``
     - Response surface
   * - Gauge
     - ``sa.sc_gauge(value, 0, 100)``
     - KPI vs target
   * - Radar chart
     - ``sa.sc_radar(categories, series_dict)``
     - Multivariate profile

All 90+ charts live under ``scianalyst.plotting`` with scheme-neutral names
scoped to SciAnalyst (no third-party branding).
