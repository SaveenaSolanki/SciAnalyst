#!/usr/bin/env python3
"""Generate gallery images for the Highcharts-style chart library (docs/gallery/).

Writes PNG + SVG thumbnails for all hc_* plot types so the GitHub Pages
gallery can display them. Run from the repo root:
    python scripts/generate_hc_gallery.py
"""
import os, sys, warnings
import numpy as np
import pandas as pd

warnings.filterwarnings("ignore")
os.environ["MPLBACKEND"] = "Agg"
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import scianalyst as sa

OUT = os.path.join(os.path.dirname(__file__), "..", "docs", "gallery")
os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(2024)

# ---------------- sample data ------------------------------------------------
x12 = np.arange(12)
line_df = pd.DataFrame({"x": x12, "alpha": rng.normal(10, 2, 12), "beta": rng.normal(12, 2, 12)})
long_df = pd.melt(line_df, id_vars=["x"], var_name="series", value_name="value")
cat_df = pd.DataFrame({"category": ["A", "B", "C", "D"], "sales": [12, 19, 8, 5],
                       "cost": [6, 9, 14, 11]})
cat_long = pd.melt(cat_df, id_vars=["category"], var_name="series", value_name="value")
neg_df = pd.DataFrame({"x": x12, "y": [5, -3, 7, -2, 4, -6, 8, -1, 3, -4, 6, 2]})
ts_df = pd.DataFrame({"date": pd.date_range("2024-01-01", periods=12, freq="MS"),
                      "value": rng.normal(50, 10, 12)})
wide = pd.DataFrame(rng.normal(0, 1, (5, 7)), columns=[f"V{i}" for i in range(7)])

CASES = [
    # (filename, tag, callable)
    ("hc_line", "hc_line", lambda: sa.hc_line(long_df, x="x", y="value", series="series")),
    ("hc_spline", "hc_spline", lambda: sa.hc_spline(long_df, x="x", y="value", series="series")),
    ("hc_line_labels", "hc_line_labels", lambda: sa.hc_line_labels(line_df, x="x", y="alpha")),
    ("hc_line_log", "hc_line_log", lambda: sa.hc_line_log(line_df, x="x", y="alpha")),
    ("hc_time_series", "hc_time_series", lambda: sa.hc_time_series(ts_df, "date", "value")),
    ("hc_area", "hc_area", lambda: sa.hc_area(long_df, x="x", y="value", series="series")),
    ("hc_area_stacked", "hc_area_stacked", lambda: sa.hc_area_stacked(long_df, x="x", y="value", series="series")),
    ("hc_area_percentage", "hc_area_percentage", lambda: sa.hc_area_percentage(long_df, x="x", y="value", series="series")),
    ("hc_area_negative", "hc_area_negative", lambda: sa.hc_area_negative(neg_df, x="x", y="y")),
    ("hc_area_range", "hc_area_range", lambda: sa.hc_area_range(x12, rng.normal(5, .5, 12) - 1, rng.normal(5, .5, 12) + 1)),
    ("hc_streamgraph", "hc_streamgraph", lambda: sa.hc_streamgraph(long_df, x="x", y="value", series="series")),
    ("hc_column", "hc_column", lambda: sa.hc_column(cat_long, x="category", y="value", series="series")),
    ("hc_column_stacked", "hc_column_stacked", lambda: sa.hc_column_stacked(cat_long, x="category", y="value", series="series")),
    ("hc_column_grouped", "hc_column_grouped", lambda: sa.hc_column_grouped(cat_long, x="category", group="series", y="value")),
    ("hc_column_negative", "hc_column_negative", lambda: sa.hc_column_negative(neg_df, x="x", y="y")),
    ("hc_column_range", "hc_column_range", lambda: sa.hc_column_range([2, 3, 5, 4, 3], [5, 7, 9, 6, 8], labels=list("ABCDE"))),
    ("hc_waterfall", "hc_waterfall", lambda: sa.hc_waterfall(["Start", "R&D", "Sales", "Ops"], [100, -30, 45, -25])),
    ("hc_pareto", "hc_pareto", lambda: sa.hc_pareto(cat_df, x="category", y="sales")),
    ("hc_histogram", "hc_histogram", lambda: sa.hc_histogram(rng.normal(0, 1, 800))),
    ("hc_bar", "hc_bar", lambda: sa.hc_bar(cat_long, x="category", y="value", series="series")),
    ("hc_bar_stacked", "hc_bar_stacked", lambda: sa.hc_bar_stacked(cat_long, x="category", y="value", series="series")),
    ("hc_pie", "hc_pie", lambda: sa.hc_pie(["A", "B", "C", "D"], [10, 20, 30, 40])),
    ("hc_donut", "hc_donut", lambda: sa.hc_donut(["A", "B", "C", "D"], [10, 20, 30, 40])),
    ("hc_semi_donut", "hc_semi_donut", lambda: sa.hc_semi_donut(["A", "B", "C"], [10, 20, 30])),
    ("hc_pie_variable", "hc_pie_variable", lambda: sa.hc_pie_variable(["A", "B", "C", "D"], [10, 20, 30, 40])),
    ("hc_scatter", "hc_scatter", lambda: sa.hc_scatter(rng.normal(0, 1, 60), rng.normal(0, 1, 60),
                                                       groups=np.repeat(["G1", "G2"], 30))),
    ("hc_scatter_jitter", "hc_scatter_jitter", lambda: sa.hc_scatter_jitter(np.repeat(["Ctrl", "Drug"], 30), rng.normal(0, 1, 60))),
    ("hc_bubble", "hc_bubble", lambda: sa.hc_bubble(rng.normal(0, 1, 25), rng.normal(0, 1, 25), rng.uniform(1, 10, 25))),
    ("hc_packed_bubble", "hc_packed_bubble", lambda: sa.hc_packed_bubble([10, 20, 30, 40, 15, 25], labels=list("ABCDEF"))),
    ("hc_boxplot", "hc_boxplot", lambda: sa.hc_boxplot(long_df, x="series", y="value")),
    ("hc_errorbar", "hc_errorbar", lambda: sa.hc_errorbar(["A", "B", "C", "D"], [10, 12, 11, 13], [8, 10, 9, 11], [12, 14, 13, 15])),
    ("hc_heatmap", "hc_heatmap", lambda: sa.hc_heatmap(wide)),
    ("hc_treemap", "hc_treemap", lambda: sa.hc_treemap(list("ABCDEF"), [10, 20, 30, 40, 15, 25])),
    ("hc_sunburst", "hc_sunburst", lambda: sa.hc_sunburst(list("ABCDEF"), [10, 20, 30, 40, 15, 25])),
    ("hc_sankey", "hc_sankey", lambda: sa.hc_sankey(["A", "A", "B", "B"], ["X", "Y", "X", "Z"], [5, 3, 4, 2])),
    ("hc_chord", "hc_chord", lambda: sa.hc_chord(["A", "A", "B", "B"], ["B", "C", "C", "A"], [5, 3, 4, 2])),
    ("hc_networkgraph", "hc_networkgraph", lambda: sa.hc_networkgraph([("A", "B"), ("B", "C"), ("C", "A"), ("A", "D"), ("D", "B")])),
    ("hc_arc_diagram", "hc_arc_diagram", lambda: sa.hc_arc_diagram(["A", "A", "B"], ["B", "C", "C"], [5, 3, 4])),
    ("hc_funnel", "hc_funnel", lambda: sa.hc_funnel(["Visits", "Signups", "Purchases"], [1000, 400, 120])),
    ("hc_pyramid", "hc_pyramid", lambda: sa.hc_pyramid(["0-18", "19-35", "36-60"], [30, 45, 25])),
    ("hc_radar", "hc_radar", lambda: sa.hc_radar(["Speed", "Power", "Accuracy", "Range"], {"S1": [3, 4, 2, 5], "S2": [4, 2, 4, 3]})),
    ("hc_polar", "hc_polar", lambda: sa.hc_polar(["A", "B", "C", "D", "E"], [3, 4, 2, 5, 4])),
    ("hc_gauge", "hc_gauge", lambda: sa.hc_gauge(72, 0, 100)),
    ("hc_solid_gauge", "hc_solid_gauge", lambda: sa.hc_solid_gauge(72, 0, 100)),
    ("hc_bell_curve", "hc_bell_curve", lambda: sa.hc_bell_curve(rng.normal(0, 1, 800))),
    ("hc_xrange", "hc_xrange", lambda: sa.hc_xrange([0, 1, 2, 1], [2, 4, 6, 3], labels=list("ABCD"))),
    ("hc_timeline", "hc_timeline", lambda: sa.hc_timeline(["Discovery", "Preclinical", "Phase I", "Phase II"], ["2023-01-01", "2024-03-15", "2025-06-30", "2026-01-10"])),
    ("hc_parallel_coordinates", "hc_parallel_coordinates", lambda: sa.hc_parallel_coordinates(
        pd.DataFrame({"gene1": rng.normal(0, 1, 40), "gene2": rng.normal(0, 1, 40), "gene3": rng.normal(0, 1, 40)})
        .assign(g=np.repeat(["Mutant", "WT"], 20)), group="g")),
    ("hc_vector", "hc_vector", lambda: sa.hc_vector(
        np.tile(np.arange(6), 6), np.repeat(np.arange(6), 6),
        rng.normal(0, 0.5, 36), rng.normal(0, 0.5, 36))),
    ("hc_wind_rose", "hc_wind_rose", lambda: sa.hc_wind_rose(rng.uniform(0, 360, 300), rng.uniform(0, 20, 300))),
    ("hc_bullet", "hc_bullet", lambda: sa.hc_bullet([75, 60, 88], [90, 70, 95], [[60, 80, 100]] * 3, labels=["A", "B", "C"])),
]


def main():
    ok, fail = 0, 0
    for name, tag, fn in CASES:
        plt.close("all")
        try:
            sa.figure(width_mm=89, height_mm=70, journal="nature")
            fn()
            sa.save(f"{OUT}/{name}.png", dpi=150)
            sa.save(f"{OUT}/{name}.svg")
            ok += 1
            print(f"OK   {name}")
        except Exception as e:
            fail += 1
            print(f"FAIL {name}: {type(e).__name__}: {e}")

    # ---------------- extended families (21) --------------------------------
    xx = np.arange(10)
    mesh = np.meshgrid(np.linspace(-2, 2, 30), np.linspace(-2, 2, 30))
    Z3 = np.sin(np.sqrt(mesh[0] ** 2 + mesh[1] ** 2))
    frames_line = [rng.normal(0, 1, 20) + i for i in range(6)]
    EXTRA = [
        ("hc_combo_column_line", lambda: sa.hc_combo_column_line(list("ABCD"), [10, 20, 15, 25], [5, 12, 9, 18])),
        ("hc_combo_multi_axes", lambda: sa.hc_combo_multi_axes(xx, {"Temp": rng.normal(20, 3, 10), "Rain": rng.normal(60, 20, 10)})),
        ("hc_combo_column_pie", lambda: sa.hc_combo_column_pie(list("ABCD"), [10, 20, 15, 25], ["Win", "Lose"], [3, 2])),
        ("hc_combo_pareto", lambda: sa.hc_combo_pareto(list("ABCD"), [10, 20, 15, 25])),
        ("hc_3d_scatter", lambda: sa.hc_3d_scatter(rng.normal(0, 1, 40), rng.normal(0, 1, 40), rng.normal(0, 1, 40),
                                                    groups=np.repeat(["G1", "G2"], 20))),
        ("hc_3d_column", lambda: sa.hc_3d_column(list("ABCD"), [10, 20, 15, 25])),
        ("hc_3d_line", lambda: sa.hc_3d_line(np.arange(25), rng.normal(0, 1, 25), rng.normal(0, 1, 25))),
        ("hc_3d_surface", lambda: sa.hc_3d_surface(mesh[0], mesh[1], Z3)),
        ("hc_dependency_wheel", lambda: sa.hc_dependency_wheel(["A", "A", "B", "B"], ["B", "C", "C", "A"], [5, 3, 4, 2])),
        ("hc_lollipop", lambda: sa.hc_lollipop(np.arange(10), rng.normal(0, 1, 10))),
        ("hc_venn", lambda: sa.hc_venn({"A": 10, "B": 12, "AB": 3}, labels=["Set A", "Set B"])),
        ("hc_venn3", lambda: sa.hc_venn({"A": 8, "B": 6, "C": 7, "AB": 2, "AC": 1, "BC": 2, "ABC": 1}, labels=["A", "B", "C"])),
        ("hc_neural_network", lambda: sa.hc_neural_network([3, 4, 2])),
        ("hc_column_pyramid", lambda: sa.hc_column_pyramid(list("ABCD"), [10, 20, 15, 25])),
        ("hc_organization", lambda: sa.hc_organization([("CEO", "CTO"), ("CEO", "CFO"), ("CTO", "Dev1"), ("CTO", "Dev2")])),
        ("hc_annotated_chart", lambda: sa.hc_annotated_chart(
            pd.DataFrame({"x": xx, "y": rng.normal(0, 1, 10)}), x="x", y="y",
            annotations=[{"x": 4, "text": "Peak response"}, {"x": 8, "text": "Trough"}])),
        ("hc_tilemap", lambda: sa.hc_tilemap(rng.normal(0, 1, (4, 6)), shape="hex")),
        ("hc_variwide", lambda: sa.hc_variwide(list("ABCD"), [10, 20, 15, 25], [1, 2, 3, 4])),
        ("hc_windbarb", lambda: sa.hc_windbarb(np.arange(6), np.zeros(6), [0, 45, 90, 135, 180, 270], [5, 10, 15, 20, 25, 30])),
    ]
    for name, fn in EXTRA:
        plt.close("all")
        try:
            sa.figure(width_mm=89, height_mm=70, journal="nature")
            fn()
            sa.save(f"{OUT}/{name}.png", dpi=150)
            sa.save(f"{OUT}/{name}.svg")
            ok += 1
            print(f"OK   {name}")
        except Exception as e:
            fail += 1
            print(f"FAIL {name}: {type(e).__name__}: {e}")

    # ---------------- dynamic: static frame + animated GIF -----------------
    for name, anim_fn in [
        ("hc_dynamic_line", lambda: sa.hc_dynamic_line(frames_line, interval_ms=300)),
        ("hc_dynamic_gauge", lambda: sa.hc_dynamic_gauge([20, 40, 60, 80, 100], interval_ms=300)),
    ]:
        plt.close("all")
        try:
            sa.figure(width_mm=89, height_mm=70, journal="nature")
            anim = anim_fn()
            fig = anim._fig
            fig.canvas.draw()
            fig.savefig(f"{OUT}/{name}.png", dpi=150)
            fig.savefig(f"{OUT}/{name}.svg")
            anim.save(f"{OUT}/{name}.gif", writer="pillow", fps=4, dpi=120)
            ok += 1
            print(f"OK   {name} (static + GIF)")
        except Exception as e:
            fail += 1
            print(f"FAIL {name}: {type(e).__name__}: {e}")

    print(f"\nGenerated {ok}/{len(CASES) + len(EXTRA) + 2} gallery images ({fail} failed) -> {os.path.abspath(OUT)}")


if __name__ == "__main__":
    main()
