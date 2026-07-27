"""SciAnalyst CLI — Scientific Figure Intelligence System."""
from __future__ import annotations
import sys, os, argparse
from pathlib import Path


def _import_sa():
    sys.path.insert(0, str(Path(__file__).parent.parent))
    import scianalyst as sa
    return sa


def cmd_info(args):
    sa = _import_sa()
    print("🧪 SciAnalyst — Scientific Figure Intelligence System")
    print(f"   Version: {sa.__version__}")
    print(f"   Journal profiles: {', '.join(sa.list_profiles())}")
    print(f"   Palettes: {', '.join(sa.PALETTES.keys())}")
    print(f"   Workflow: Data → Design Audit → Stats → Plot → Journal Compliance → Export")


def cmd_version(args):
    sa = _import_sa()
    print(f"SciAnalyst v{sa.__version__}")


def cmd_design(args):
    """Infer experimental design from a dataset."""
    sa = _import_sa()
    import pandas as pd
    df = pd.read_csv(args.file)
    design = sa.infer_design(df)
    print(f"\n📋 Experimental Design Inference")
    print(f"{'='*60}")
    print(f"  File: {args.file} ({df.shape[0]} rows × {df.shape[1]} cols)")
    if design.experimental_unit:
        print(f"  Experimental unit: {design.experimental_unit}")
    if design.pairing_key:
        print(f"  Pairing key: {design.pairing_key}")
    print(f"  Repeated measures: {design.repeated_measures}")
    print(f"  Has fold column: {design.has_fold}")
    print(f"  Has seed column: {design.has_seed}")
    print(f"  Has batch column: {design.has_batch}")
    if design.pseudoreplication_warning:
        print(f"\n  ⚠ {design.pseudoreplication_warning}")
    print(f"\n  Variable types:")
    for col, vt in design.variable_types.items():
        ng = design.n_groups.get(col, "")
        ng_str = f" ({ng} groups)" if ng else ""
        print(f"    {col:<25s} {vt}{ng_str}")


def cmd_stats(args):
    """Recommend statistical test for your data."""
    sa = _import_sa()
    import pandas as pd
    df = pd.read_csv(args.file)
    design = sa.infer_design(df)

    outcome = args.outcome or (df.select_dtypes(include="number").columns[0] if len(df.select_dtypes(include="number").columns) > 0 else None)
    grouping = args.group or (df.select_dtypes(exclude="number").columns[0] if len(df.select_dtypes(exclude="number").columns) > 0 else None)

    if not outcome:
        print("No numeric column found. Specify --outcome")
        return

    n_groups = df[grouping].nunique() if grouping and grouping in df.columns else 2
    rec = sa.recommend_test(df, outcome, grouping, design.pairing_key, n_groups)

    print(f"\n📊 Statistical Recommendation")
    print(f"{'='*60}")
    print(f"  Outcome:   {outcome}")
    print(f"  Group:     {grouping or '(none)'}")
    print(f"  Pairing:   {rec.pairing}")
    print(f"  Test:      {rec.test_label}")
    print(f"  Effect:    {rec.effect_size_label}")
    print(f"  CI method: {rec.ci_method}")
    print(f"  Assumptions: {', '.join(rec.assumptions)}")
    if rec.notes:
        print(f"  Notes: {rec.notes}")


def main():
    parser = argparse.ArgumentParser(
        prog="scianalyst",
        description="🧪 Scientific Figure Intelligence System",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    sub = parser.add_subparsers(dest="command")
    sub.add_parser("version", help="Show version")
    sub.add_parser("info", help="System overview")
    p = sub.add_parser("design", help="Analyse experimental design from CSV")
    p.add_argument("file", help="CSV file")
    p = sub.add_parser("stats", help="Recommend statistical test")
    p.add_argument("file", help="CSV file")
    p.add_argument("--outcome", help="Outcome column")
    p.add_argument("--group", help="Group column")

    args = parser.parse_args()
    if args.command == "version": cmd_version(args)
    elif args.command == "info": cmd_info(args)
    elif args.command == "design": cmd_design(args)
    elif args.command == "stats": cmd_stats(args)
    else: parser.print_help()


if __name__ == "__main__":
    main()
