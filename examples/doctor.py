"""
BioPlot Doctor — Diagnose common plotting mistakes.

SciAnalyst checks your data for 15 common errors that lead to
biologically misleading figures (bar chart abuse, pseudoreplication,
missing error bar definitions, etc.)
"""
import scianalist as sa

df = sa.load_dataset("penguins").dropna()

# Check for potential issues
issues = sa.diagnose(df, question="Compare groups", plot_type="bar")
print(f"Found {len(issues)} potential issues:")
for issue in issues:
    print(f"  [{issue['severity']}] {issue['issue']}")
    print(f"    Fix: {issue['fix']}")

# Or check a specific biological problem
problem = sa.find_problem("Does this drug combination work better than alone?")
print(f"\nMatched problem: {problem.problem_statement}")
print(f"Recommended: {problem.recommended_plot}")
print(f"Statistical test: {problem.statistical_test}")
