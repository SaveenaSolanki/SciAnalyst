"""
Viz Guide — Intelligent chart chooser.

SciAnalyst automatically analyses your data structure and recommends
the optimal plot + statistical test + effect size.
"""
import scianalist as sa

# Load any dataset
df = sa.load_dataset("penguins")

# Get auto-recommendation
rec = sa.recommend_plot(df, question="Compare groups")
print(f"Recommended plot: {rec.plot_type}")
print(f"Statistical test: {rec.statistical_test}")
print(f"Effect size: {rec.effect_size}")
print(f"Code: {rec.python_code}")

# Or use the interactive guide
guide = sa.VizGuide().analyze(df)
print(f"\nAnswerable questions: {len(guide.questions())}")
for q in guide.questions()[:3]:
    print(f"  - {q}")
