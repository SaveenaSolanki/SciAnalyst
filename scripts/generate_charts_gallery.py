#!/usr/bin/env python3
"""Generate gallery images for the SciAnalyst chart chart library (docs/gallery/).

Writes PNG + SVG thumbnails for all sc_* plot types so the GitHub Pages
gallery can display them. Run from the repo root:
    python scripts/generate_charts_gallery.py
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
    ("sc_line", "sc_line", lambda: sa.sc_line(long_df, x="x", y="value", series="series")),
    ("sc_spline", "sc_spline", lambda: sa.sc_spline(long_df, x="x", y="value", series="series")),
    ("sc_line_labels", "sc_line_labels", lambda: sa.sc_line_labels(line_df, x="x", y="alpha")),
    ("sc_line_log", "sc_line_log", lambda: sa.sc_line_log(line_df, x="x", y="alpha")),
    ("sc_time_series", "sc_time_series", lambda: sa.sc_time_series(ts_df, "date", "value")),
    ("sc_area", "sc_area", lambda: sa.sc_area(long_df, x="x", y="value", series="series")),
    ("sc_area_stacked", "sc_area_stacked", lambda: sa.sc_area_stacked(long_df, x="x", y="value", series="series")),
    ("sc_area_percentage", "sc_area_percentage", lambda: sa.sc_area_percentage(long_df, x="x", y="value", series="series")),
    ("sc_area_negative", "sc_area_negative", lambda: sa.sc_area_negative(neg_df, x="x", y="y")),
    ("sc_area_range", "sc_area_range", lambda: sa.sc_area_range(x12, rng.normal(5, .5, 12) - 1, rng.normal(5, .5, 12) + 1)),
    ("sc_streamgraph", "sc_streamgraph", lambda: sa.sc_streamgraph(long_df, x="x", y="value", series="series")),
    ("sc_column", "sc_column", lambda: sa.sc_column(cat_long, x="category", y="value", series="series")),
    ("sc_column_stacked", "sc_column_stacked", lambda: sa.sc_column_stacked(cat_long, x="category", y="value", series="series")),
    ("sc_column_grouped", "sc_column_grouped", lambda: sa.sc_column_grouped(cat_long, x="category", group="series", y="value")),
    ("sc_column_negative", "sc_column_negative", lambda: sa.sc_column_negative(neg_df, x="x", y="y")),
    ("sc_column_range", "sc_column_range", lambda: sa.sc_column_range([2, 3, 5, 4, 3], [5, 7, 9, 6, 8], labels=list("ABCDE"))),
    ("sc_waterfall", "sc_waterfall", lambda: sa.sc_waterfall(["Start", "R&D", "Sales", "Ops"], [100, -30, 45, -25])),
    ("sc_pareto", "sc_pareto", lambda: sa.sc_pareto(cat_df, x="category", y="sales")),
    ("sc_histogram", "sc_histogram", lambda: sa.sc_histogram(rng.normal(0, 1, 800))),
    ("sc_bar", "sc_bar", lambda: sa.sc_bar(cat_long, x="category", y="value", series="series")),
    ("sc_bar_stacked", "sc_bar_stacked", lambda: sa.sc_bar_stacked(cat_long, x="category", y="value", series="series")),
    ("sc_pie", "sc_pie", lambda: sa.sc_pie(["A", "B", "C", "D"], [10, 20, 30, 40])),
    ("sc_donut", "sc_donut", lambda: sa.sc_donut(["A", "B", "C", "D"], [10, 20, 30, 40])),
    ("sc_semi_donut", "sc_semi_donut", lambda: sa.sc_semi_donut(["A", "B", "C"], [10, 20, 30])),
    ("sc_pie_variable", "sc_pie_variable", lambda: sa.sc_pie_variable(["A", "B", "C", "D"], [10, 20, 30, 40])),
    ("sc_scatter", "sc_scatter", lambda: sa.sc_scatter(rng.normal(0, 1, 60), rng.normal(0, 1, 60),
                                                       groups=np.repeat(["G1", "G2"], 30))),
    ("sc_scatter_jitter", "sc_scatter_jitter", lambda: sa.sc_scatter_jitter(np.repeat(["Ctrl", "Drug"], 30), rng.normal(0, 1, 60))),
    ("sc_bubble", "sc_bubble", lambda: sa.sc_bubble(rng.normal(0, 1, 25), rng.normal(0, 1, 25), rng.uniform(1, 10, 25))),
    ("sc_packed_bubble", "sc_packed_bubble", lambda: sa.sc_packed_bubble([10, 20, 30, 40, 15, 25], labels=list("ABCDEF"))),
    ("sc_boxplot", "sc_boxplot", lambda: sa.sc_boxplot(long_df, x="series", y="value")),
    ("sc_errorbar", "sc_errorbar", lambda: sa.sc_errorbar(["A", "B", "C", "D"], [10, 12, 11, 13], [8, 10, 9, 11], [12, 14, 13, 15])),
    ("sc_heatmap", "sc_heatmap", lambda: sa.sc_heatmap(wide)),
    ("sc_treemap", "sc_treemap", lambda: sa.sc_treemap(list("ABCDEF"), [10, 20, 30, 40, 15, 25])),
    ("sc_sunburst", "sc_sunburst", lambda: sa.sc_sunburst(list("ABCDEF"), [10, 20, 30, 40, 15, 25])),
    ("sc_sankey", "sc_sankey", lambda: sa.sc_sankey(["A", "A", "B", "B"], ["X", "Y", "X", "Z"], [5, 3, 4, 2])),
    ("sc_chord", "sc_chord", lambda: sa.sc_chord(["A", "A", "B", "B"], ["B", "C", "C", "A"], [5, 3, 4, 2])),
    ("sc_networkgraph", "sc_networkgraph", lambda: sa.sc_networkgraph([("A", "B"), ("B", "C"), ("C", "A"), ("A", "D"), ("D", "B")])),
    ("sc_arc_diagram", "sc_arc_diagram", lambda: sa.sc_arc_diagram(["A", "A", "B"], ["B", "C", "C"], [5, 3, 4])),
    ("sc_funnel", "sc_funnel", lambda: sa.sc_funnel(["Visits", "Signups", "Purchases"], [1000, 400, 120])),
    ("sc_pyramid", "sc_pyramid", lambda: sa.sc_pyramid(["0-18", "19-35", "36-60"], [30, 45, 25])),
    ("sc_radar", "sc_radar", lambda: sa.sc_radar(["Speed", "Power", "Accuracy", "Range"], {"S1": [3, 4, 2, 5], "S2": [4, 2, 4, 3]})),
    ("sc_polar", "sc_polar", lambda: sa.sc_polar(["A", "B", "C", "D", "E"], [3, 4, 2, 5, 4])),
    ("sc_gauge", "sc_gauge", lambda: sa.sc_gauge(72, 0, 100)),
    ("sc_solid_gauge", "sc_solid_gauge", lambda: sa.sc_solid_gauge(72, 0, 100)),
    ("sc_bell_curve", "sc_bell_curve", lambda: sa.sc_bell_curve(rng.normal(0, 1, 800))),
    ("sc_xrange", "sc_xrange", lambda: sa.sc_xrange([0, 1, 2, 1], [2, 4, 6, 3], labels=list("ABCD"))),
    ("sc_timeline", "sc_timeline", lambda: sa.sc_timeline(["Discovery", "Preclinical", "Phase I", "Phase II"], ["2023-01-01", "2024-03-15", "2025-06-30", "2026-01-10"])),
    ("sc_parallel_coordinates", "sc_parallel_coordinates", lambda: sa.sc_parallel_coordinates(
        pd.DataFrame({"gene1": rng.normal(0, 1, 40), "gene2": rng.normal(0, 1, 40), "gene3": rng.normal(0, 1, 40)})
        .assign(g=np.repeat(["Mutant", "WT"], 20)), group="g")),
    ("sc_vector", "sc_vector", lambda: sa.sc_vector(
        np.tile(np.arange(6), 6), np.repeat(np.arange(6), 6),
        rng.normal(0, 0.5, 36), rng.normal(0, 0.5, 36))),
    ("sc_wind_rose", "sc_wind_rose", lambda: sa.sc_wind_rose(rng.uniform(0, 360, 300), rng.uniform(0, 20, 300))),
    ("sc_bullet", "sc_bullet", lambda: sa.sc_bullet([75, 60, 88], [90, 70, 95], [[60, 80, 100]] * 3, labels=["A", "B", "C"])),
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
        ("sc_combo_column_line", lambda: sa.sc_combo_column_line(list("ABCD"), [10, 20, 15, 25], [5, 12, 9, 18])),
        ("sc_combo_multi_axes", lambda: sa.sc_combo_multi_axes(xx, {"Temp": rng.normal(20, 3, 10), "Rain": rng.normal(60, 20, 10)})),
        ("sc_combo_column_pie", lambda: sa.sc_combo_column_pie(list("ABCD"), [10, 20, 15, 25], ["Win", "Lose"], [3, 2])),
        ("sc_combo_pareto", lambda: sa.sc_combo_pareto(list("ABCD"), [10, 20, 15, 25])),
        ("sc_3d_scatter", lambda: sa.sc_3d_scatter(rng.normal(0, 1, 40), rng.normal(0, 1, 40), rng.normal(0, 1, 40),
                                                    groups=np.repeat(["G1", "G2"], 20))),
        ("sc_3d_column", lambda: sa.sc_3d_column(list("ABCD"), [10, 20, 15, 25])),
        ("sc_3d_line", lambda: sa.sc_3d_line(np.arange(25), rng.normal(0, 1, 25), rng.normal(0, 1, 25))),
        ("sc_3d_surface", lambda: sa.sc_3d_surface(mesh[0], mesh[1], Z3)),
        ("sc_dependency_wheel", lambda: sa.sc_dependency_wheel(["A", "A", "B", "B"], ["B", "C", "C", "A"], [5, 3, 4, 2])),
        ("sc_lollipop", lambda: sa.sc_lollipop(np.arange(10), rng.normal(0, 1, 10))),
        ("sc_venn", lambda: sa.sc_venn({"A": 10, "B": 12, "AB": 3}, labels=["Set A", "Set B"])),
        ("sc_venn3", lambda: sa.sc_venn({"A": 8, "B": 6, "C": 7, "AB": 2, "AC": 1, "BC": 2, "ABC": 1}, labels=["A", "B", "C"])),
        ("sc_neural_network", lambda: sa.sc_neural_network([3, 4, 2])),
        ("sc_column_pyramid", lambda: sa.sc_column_pyramid(list("ABCD"), [10, 20, 15, 25])),
        ("sc_organization", lambda: sa.sc_organization([("CEO", "CTO"), ("CEO", "CFO"), ("CTO", "Dev1"), ("CTO", "Dev2")])),
        ("sc_annotated_chart", lambda: sa.sc_annotated_chart(
            pd.DataFrame({"x": xx, "y": rng.normal(0, 1, 10)}), x="x", y="y",
            annotations=[{"x": 4, "text": "Peak response"}, {"x": 8, "text": "Trough"}])),
        ("sc_tilemap", lambda: sa.sc_tilemap(rng.normal(0, 1, (4, 6)), shape="hex")),
        ("sc_variwide", lambda: sa.sc_variwide(list("ABCD"), [10, 20, 15, 25], [1, 2, 3, 4])),
        ("sc_windbarb", lambda: sa.sc_windbarb(np.arange(6), np.zeros(6), [0, 45, 90, 135, 180, 270], [5, 10, 15, 20, 25, 30])),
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
        ("sc_dynamic_line", lambda: sa.sc_dynamic_line(frames_line, interval_ms=300)),
        ("sc_dynamic_gauge", lambda: sa.sc_dynamic_gauge([20, 40, 60, 80, 100], interval_ms=300)),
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
