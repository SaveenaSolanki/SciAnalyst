"""SciAnalyst CLI — Scientific visualization, analysis & chart recommendations.

Usage:
    scianalyst inspect <data.csv>           — Profile dataset structure
    scianalyst guide <data.csv>              — Recommend plots + stats
    scianalyst diagnose <data.csv>           — Check for common errors
    scianalyst ask "biological question"     — Find the right analysis
    scianalyst plot <data.csv> <plot_type>   — Generate a publication figure
    scianalyst gallery                       — List all available plot types
    scianalyst compare <file1> <file2>       — Compare two datasets
    scianalyst info                          — Show system information
    scianalyst version                       — Show version

Options:
    --output, -o      Output directory for figures
    --x, --y          Column names for axes
    --group           Grouping column
    --palette         Colour palette (nature, science, cell, okabe_ito)
    --width, --height Figure dimensions in mm
    --dpi             Resolution (default: 600)
"""

from __future__ import annotations
import sys, os, argparse, json, textwrap
from pathlib import Path
from typing import Any


def _import_sa():
    """Lazy import of scianalyst to keep CLI startup fast."""
    sys.path.insert(0, str(Path(__file__).parent.parent))
    import scianalyst as sa
    return sa


def _load_data(path: str) -> Any:
    """Load a CSV/TSV/XLSX/Parquet/JSON file."""
    import pandas as pd
    ext = Path(path).suffix.lower()
    supported = {".csv": lambda: pd.read_csv(path),
                 ".tsv": lambda: pd.read_csv(path, sep="\t"),
                 ".xls": lambda: pd.read_excel(path),
                 ".xlsx": lambda: pd.read_excel(path),
                 ".parquet": lambda: pd.read_parquet(path),
                 ".json": lambda: pd.read_json(path)}
    loader = supported.get(ext)
    if loader is None:
        print(f"Unsupported file format: {ext}")
        print(f"Supported: {', '.join(supported.keys())}")
        sys.exit(1)
    try:
        return loader()
    except Exception as e:
        print(f"Error loading {path}: {e}")
        print("Make sure the file exists and is in the correct format.")
        sys.exit(1)


def _format_rec(rec, indent=0):
    """Format a PlotRecommendation or BioProblem for display."""
    prefix = " " * indent
    # BioProblem has recommended_plot instead of plot_type
    plot_type = getattr(rec, "plot_type", None) or getattr(rec, "recommended_plot", "")
    desc = getattr(rec, "description", getattr(rec, "why_this_plot", ""))
    stat_test = getattr(rec, "statistical_test", getattr(rec, "statistical_test", ""))
    eff_size = getattr(rec, "effect_size", "")
    assumptions = getattr(rec, "assumptions", getattr(rec, "common_mistake", ""))
    alternatives = getattr(rec, "alternatives", [])
    code = getattr(rec, "python_code", getattr(rec, "code_example", ""))
    
    lines = [
        f"{prefix}Plot type:      {plot_type}",
        f"{prefix}Description:    {desc}",
    ]
    if stat_test:
        lines.append(f"{prefix}Statistical test: {stat_test}")
    if eff_size:
        lines.append(f"{prefix}Effect size:    {eff_size}")
    if assumptions:
        if isinstance(assumptions, list):
            lines.append(f"{prefix}Assumptions:    {'; '.join(assumptions[:3])}")
        else:
            lines.append(f"{prefix}Note:           {assumptions[:80]}")
    if alternatives:
        if isinstance(alternatives, list):
            lines.append(f"{prefix}Alternatives:   {', '.join(alternatives[:3])}")
    if code:
        lines.append(f"{prefix}Example code:   {code}")
    return "\n".join(lines)


# ===========================================================================
# CLI COMMANDS
# ===========================================================================

def cmd_inspect(args):
    """Inspect a dataset and print its structure."""
    sa = _import_sa()
    df = _load_data(args.file)
    
    print(f"\n{'='*60}")
    print(f"  SciAnalyst Dataset Inspection")
    print(f"{'='*60}")
    print(f"  File:      {args.file}")
    print(f"  Shape:     {df.shape[0]} rows × {df.shape[1]} columns")
    print(f"  Memory:    {df.memory_usage(deep=True).sum() / 1024:.0f} KB")
    print(f"\n  Columns:")
    for col in df.columns:
        dtype = str(df[col].dtype)
        nunique = df[col].nunique()
        missing = df[col].isna().sum()
        kind = "categorical" if df[col].dtype.name == "object" or nunique < 15 else "numerical"
        print(f"    {col:<25s} {dtype:<10s} {nunique:>4d} unique  {missing:>4d} missing  [{kind}]")
    
    # Run Viz Guide analysis
    guide = sa.VizGuide().analyze(df)
    questions = guide.questions()
    
    print(f"\n  Answerable questions ({len(questions)}):")
    for q in questions[:5]:
        print(f"    • {q}")
    if len(questions) > 5:
        print(f"    ... and {len(questions) - 5} more (use `scianalyst guide '{args.file}'`)")
    
    # Run diagnostics
    issues = sa.diagnose(df)
    if issues:
        print(f"\n  ⚠ Potential issues ({len(issues)}):")
        for issue in issues[:3]:
            print(f"    [{issue['severity']}] {issue['issue'][:70]}...")
    
    print(f"\n  Next step: scianalyst guide {args.file} -- for plot recommendations")
    print(f"{'='*60}\n")


def cmd_guide(args):
    """Recommend the best plot and statistical test for your data."""
    sa = _import_sa()
    df = _load_data(args.file)
    guide = sa.VizGuide().analyze(df)
    
    question = args.question or "Compare groups"
    rec = guide.recommend(question=question)
    
    print(f"\n{'='*60}")
    print(f"  SciAnalyst Viz Guide — Recommendation")
    print(f"{'='*60}")
    print(f"  Data:       {args.file} ({df.shape[0]} rows, {df.shape[1]} cols)")
    print(f"  Question:   {question}")
    print(f"\n{_format_rec(rec, indent=2)}")
    print(f"\n  All answerable questions:")
    for i, q in enumerate(guide.questions(), 1):
        print(f"    {i:2d}. {q}")
    print(f"{'='*60}\n")


def cmd_diagnose(args):
    """Check a dataset for common plotting and statistical errors."""
    sa = _import_sa()
    df = _load_data(args.file)
    
    issues = sa.diagnose(df, question=args.question or "Compare groups", plot_type=args.plot_type or "auto")
    
    print(f"\n{'='*60}")
    print(f"  SciAnalyst BioPlot Doctor — Diagnosis")
    print(f"{'='*60}")
    print(f"  Data:  {args.file} ({df.shape[0]} rows)")
    
    if not issues:
        print(f"\n  ✅ No issues detected with this data + plot combination.")
    else:
        print(f"\n  ⚠  Found {len(issues)} potential issue(s):")
        for i, issue in enumerate(issues, 1):
            print(f"\n  [{i}] [{issue['severity'].upper()}] {issue['issue']}")
            print(f"      └─ Fix: {issue['fix']}")
    
    # Also show common errors reference
    print(f"\n  Reference — 15 most common plotting errors:")
    for error in sa.COMMON_ERRORS[:5]:
        print(f"    {error.error_id}: {error.title}")
    print(f"    ... (use `scianalyst errors` for full list)")
    print(f"{'='*60}\n")


def cmd_ask(args):
    """Answer a biological question with the right analysis."""
    sa = _import_sa()
    question = " ".join(args.question)
    
    problem = sa.find_problem(question)
    
    print(f"\n{'='*60}")
    print(f"  SciAnalyst — Biological Question Analysis")
    print(f"{'='*60}")
    print(f"  Question: {question}")
    
    if problem:
        print(f"\n  Matched to: {problem.problem_statement}")
        print(f"\n{_format_rec(problem, indent=2)}")
        if problem.interpretation_guide:
            print(f"\n  Interpretation guide:")
            for line in textwrap.wrap(problem.interpretation_guide, width=70):
                print(f"    {line}")
    else:
        print(f"\n  No specific match found. Try a different phrasing or use:")
        print(f"    scianalyst guide <data.csv>")
    
    print(f"{'='*60}\n")


def cmd_plot(args):
    """Generate a publication-quality figure from data."""
    sa = _import_sa()
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    
    df = _load_data(args.file)
    plot_type = args.plot_type.lower()
    width = args.width or 89
    height = args.height or 70
    
    sa.figure(width, height, color_cycle=args.palette)
    
    # Route to the right plot function
    plot_functions = {
        "raincloud": lambda: sa.raincloud(data=df, x=args.x or df.columns[0], y=args.y or df.columns[1]),
        "boxplot": lambda: sa.box_violin_beeswarm(data=df, x=args.x or df.columns[0], y=args.y or df.columns[1]),
        "scatter": lambda: sa.scatter_regression(data=df, x=args.x or df.columns[0], y=args.y or df.columns[1]),
        "heatmap": lambda: sa.correlation_heatmap(data=df),
        "split_heatmap": lambda: sa.split_heatmap(data=df),
        "ecdf": lambda: sa.ecdf(data=df, x=args.x or df.columns[0], hue=args.group or (df.columns[1] if len(df.columns) > 1 else None)),
        "paired": lambda: sa.paired_dot(data=df, x=args.x or df.columns[0], y=args.y or df.columns[1],
                                        subject=args.group or "subject"),
        "ridge": lambda: sa.ridgeline(data=df, x=args.x or df.columns[0], y=df.columns[1] if len(df.columns) > 1 else None),
    }
    
    fn = plot_functions.get(plot_type)
    if fn is None:
        print(f"Unknown plot type: {plot_type}")
        print(f"Available: {', '.join(plot_functions.keys())}")
        return
    
    try:
        fn()
        output_dir = args.output or "."
        os.makedirs(output_dir, exist_ok=True)
        name = f"{output_dir}/{Path(args.file).stem}_{plot_type}.svg"
        sa.save(name)
        print(f"✅ Figure saved: {name}")
    except Exception as e:
        print(f"❌ Error generating {plot_type} plot: {e}")


def cmd_gallery(args):
    """List all available plot types with descriptions."""
    sa = _import_sa()
    
    print(f"\n{'='*60}")
    print(f"  SciAnalyst — Plot Gallery ({len(sa.DATA_PATTERNS)} data patterns)")
    print(f"{'='*60}")
    
    categories = {
        "Distribution": ["raincloud", "half_violin", "ridgeline", "ecdf", "boxen", "mirrored_density", "distribution_histogram"],
        "Comparison": ["box_violin_beeswarm", "paired_dot", "dumbbell", "slopegraph", "bump_chart"],
        "Correlation": ["scatter_regression", "correlation_heatmap", "split_heatmap", "bubble_heatmap", "pair_matrix"],
        "Benchmarking": ["critical_difference", "win_tie_loss", "rank_heatmap", "performance_landscape"],
        "Advanced": ["state_compass", "embedding_scatter", "circular_heatmap", "upset_plot", "sankey_flow", "evidence_network", "molecular_attribution"],
    }
    
    # Build plot -> description map from DATA_PATTERNS
    desc_map = {}
    for dp in sa.DATA_PATTERNS:
        key = dp.plot_type.lower().split(" ")[0].replace("–", "").replace("—", "").replace("+", "").strip()
        desc_map[key] = dp.why[:80]
    
    for cat, plots in categories.items():
        print(f"\n  {cat}:")
        for p in plots:
            # Match
            desc = ""
            for key, d in desc_map.items():
                if key[:4] in p.lower() or p[:4] in key:
                    desc = d
                    break
            print(f"    • {p:<30s} {desc}")
    
    print(f"\n  Use: scianalyst plot <data.csv> <plot_type> --x col --y col")
    print(f"{'='*60}\n")


def cmd_errors(args):
    """List all common plotting errors."""
    sa = _import_sa()
    
    print(f"\n{'='*60}")
    print(f"  SciAnalyst — 15 Common Plotting Errors")
    print(f"{'='*60}\n")
    
    for error in sa.COMMON_ERRORS:
        sev = error.severity.upper()
        freq = "●" * ({"rare": 1, "common": 2, "very_common": 3}[error.frequency])
        print(f"  {error.error_id} [{sev}] {freq}")
        print(f"     {error.title}")
        print(f"     ⚠ {error.symptom[:80]}...")
        print(f"     ✓ {error.how_to_fix[:80]}...\n")


def cmd_compare(args):
    """Compare two datasets."""
    sa = _import_sa()
    df1 = _load_data(args.file1)
    df2 = _load_data(args.file2)
    
    print(f"\n{'='*60}")
    print(f"  Dataset Comparison")
    print(f"{'='*60}")
    print(f"  File 1: {args.file1} — {df1.shape}")
    print(f"  File 2: {args.file2} — {df2.shape}")
    
    shared_cols = set(df1.columns) & set(df2.columns)
    only1 = set(df1.columns) - set(df2.columns)
    only2 = set(df2.columns) - set(df1.columns)
    
    print(f"  Shared columns: {len(shared_cols)}")
    if shared_cols:
        print(f"    {', '.join(list(shared_cols)[:10])}")
    if only1:
        print(f"  Only in File 1: {'; '.join(list(only1)[:5])}")
    if only2:
        print(f"  Only in File 2: {'; '.join(list(only2)[:5])}")
    print(f"{'='*60}\n")


def cmd_info(args):
    """Show system information."""
    sa = _import_sa()
    
    print(f"\n{'='*60}")
    print(f"  SciAnalyst — System Information")
    print(f"{'='*60}")
    print(f"  Version:        {sa.__version__}")
    print(f"  Python:         {sys.version}")
    print(f"  Plots:          26 publication-quality types")
    print(f"  Data patterns:  {len(sa.DATA_PATTERNS)}")
    print(f"  Bio problems:   {len(sa.BIO_PROBLEMS)}")
    print(f"  Common errors:  {len(sa.COMMON_ERRORS)} with fixes")
    print(f"  Colour palettes: Okabe-Ito, Tol, Nature, Science, Cell, custom")
    print(f"  Export formats:  SVG (editable fonts), PDF, TIFF, PNG")
    print(f"  A4 dimensions:   89 mm (single), 183 mm (double), 247 mm (height)")
    print(f"{'='*60}\n")


def cmd_version(args):
    """Show version."""
    sa = _import_sa()
    print(f"SciAnalyst v{sa.__version__}")


# ===========================================================================
# MAIN CLI PARSER
# ===========================================================================

def main():
    parser = argparse.ArgumentParser(
        prog="scianalyst",
        description="🧪 Scientific visualization, statistical analysis & chart recommendations.",
        epilog="For details: https://github.com/saveena97/scianalyst",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    subparsers = parser.add_subparsers(dest="command", help="Available commands")
    
    # inspect
    p = subparsers.add_parser("inspect", help="Profile a dataset's structure")
    p.add_argument("file", help="Path to data file (CSV, TSV, XLSX, Parquet)")
    
    # guide
    p = subparsers.add_parser("guide", help="Recommend optimal plot + statistical test")
    p.add_argument("file", help="Path to data file")
    p.add_argument("--question", "-q", help="Your biological question", default="")
    p.add_argument("--output", "-o", help="Output directory", default=".")
    
    # diagnose
    p = subparsers.add_parser("diagnose", help="Check data for common plotting errors")
    p.add_argument("file", help="Path to data file")
    p.add_argument("--question", "-q", help="Your biological question", default="")
    p.add_argument("--plot-type", help="Plot type to check", default="")
    
    # ask
    p = subparsers.add_parser("ask", help="Find the right analysis for a biological question")
    p.add_argument("question", nargs="+", help="Your biological question in natural language")
    
    # plot
    p = subparsers.add_parser("plot", help="Generate a publication-quality figure")
    p.add_argument("file", help="Path to data file")
    p.add_argument("plot_type", help="Plot type (raincloud, boxplot, scatter, heatmap, ecdf, paired, ridge, split_heatmap)")
    p.add_argument("--x", help="X-axis column")
    p.add_argument("--y", help="Y-axis column")
    p.add_argument("--group", help="Grouping column")
    p.add_argument("--output", "-o", help="Output directory", default=".")
    p.add_argument("--width", type=int, default=89, help="Figure width in mm (default: 89)")
    p.add_argument("--height", type=int, default=70, help="Figure height in mm (default: 70)")
    p.add_argument("--palette", help="Colour palette (nature, science, cell, okabe_ito)", default="okabe_ito")
    p.add_argument("--dpi", type=int, default=600, help="Export DPI (default: 600)")
    
    # gallery
    subparsers.add_parser("gallery", help="List all available plot types")
    
    # errors
    subparsers.add_parser("errors", help="List 15 common plotting errors with fixes")
    
    # compare
    p = subparsers.add_parser("compare", help="Compare two datasets")
    p.add_argument("file1", help="First data file")
    p.add_argument("file2", help="Second data file")
    
    # info / version
    subparsers.add_parser("info", help="Show system information")
    subparsers.add_parser("version", help="Show version")
    
    args = parser.parse_args()
    
    # Dispatch
    commands = {
        "inspect": cmd_inspect,
        "guide": cmd_guide,
        "diagnose": cmd_diagnose,
        "ask": cmd_ask,
        "plot": cmd_plot,
        "gallery": cmd_gallery,
        "errors": cmd_errors,
        "compare": cmd_compare,
        "info": cmd_info,
        "version": cmd_version,
    }
    
    if args.command in commands:
        commands[args.command](args)
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
