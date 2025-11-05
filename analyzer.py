import io
import argparse
import sys
import pandas as pd
import matplotlib.pyplot as plt


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(
        description="CSV Analyzer: preview data, summarize, and make a quick group-by chart."
    )
    p.add_argument("--file", required=True, help="Path to the CSV file")
    p.add_argument(
        "--group-by",
        help="Categorical column to group by (e.g., Department). If omitted, no chart is produced.",
    )
    p.add_argument(
        "--agg-col",
        help="Numeric column to aggregate (e.g., Salary). Defaults to the first numeric column if not provided.",
    )
    p.add_argument(
        "--agg",
        default="mean",
        choices=["mean", "sum", "count", "median", "min", "max"],
        help="Aggregation function for the chart.",
    )
    p.add_argument(
        "--show-plot",
        action="store_true",
        help="Show the plot window instead of saving to chart.png.",
    )
    p.add_argument("--limit", type=int, help="Only read first N rows for a quick preview")
    p.add_argument("--encoding", help="Force a specific file encoding (e.g., utf-8, cp1252)")
    p.add_argument("--parse-dates", nargs="*", help="Column names to parse as dates")
    p.add_argument("--plot-out", default="chart.png", help="Output filename for saved chart")
    p.add_argument("--plot-kind", default="bar", choices=["bar","line","area"], help="Chart type")
    p.add_argument("--save-report", help="Write a Markdown summary to this path (e.g., report.md)")


    return p.parse_args()

from pathlib import Path
import io
import pandas as pd

def load_csv(path: str, *, encoding: str | None = None, limit: int | None = None,
             parse_dates: list[str] | None = None) -> pd.DataFrame:
    try:
        # Try UTF-8 first; fall back to Windows-1252 if needed
        encs = [encoding] if encoding else ["utf-8-sig", "cp1252"]
        last_err = None
        for enc in encs:
            try:
                # sep=None + engine="python" lets pandas infer comma/semicolon/tab
                df = pd.read_csv(path, sep=None, engine="python",
                                 encoding=enc, on_bad_lines="skip",
                                 parse_dates=parse_dates)
                return df if not limit else df.head(limit)
            except Exception as e:
                last_err = e
        raise last_err
    except FileNotFoundError:
        print(f"[ERROR] File not found: {path}")
        raise SystemExit(1)
    except Exception as e:
        print(f"[ERROR] Failed to read CSV: {e}")
        raise SystemExit(1)


def pick_first_numeric(df: pd.DataFrame) -> str | None:
    nums = df.select_dtypes(include=["number"]).columns.tolist()
    return nums[0] if nums else None


def summarize(df: pd.DataFrame, file_path: str) -> None:
    print("=== CSV Analyzer ===")
    print(f"Loaded file: {file_path}\n")

    # Head
    print("First 5 rows:")
    print(df.head().to_string(index=False))

       # Info (captured to string for clean printing)
    print("\nBasic info:")
    buf = io.StringIO()
    df.info(buf=buf)
    print(buf.getvalue())


    # Describe numeric
    if len(df.select_dtypes(include=["number"]).columns) > 0:
        print("\nSummary stats (numeric):")
        print(df.describe().to_string())
    else:
        print("\nSummary stats (numeric): [none detected]")

def make_chart(df, group_by, agg_col, agg, show_plot, plot_out, plot_kind):
    # Validate group_by
    if group_by not in df.columns:
        print(f"[ERROR] --group-by column not found: {group_by}")
        raise SystemExit(2)

    # Compute the grouped Series/DataFrame
    if agg == "count":
        # count does not need agg_col
        grouped = df.groupby(group_by).size()
        title = f"Count by {group_by}"
        y_label = "Count"
    else:
        # need a numeric column to aggregate
        if agg_col is None:
            # pick first numeric column if not provided
            num_cols = df.select_dtypes(include=["number"]).columns
            if len(num_cols) == 0:
                print("[ERROR] No numeric columns found for aggregation. Provide --agg-col.")
                raise SystemExit(2)
            agg_col = num_cols[0]
            print(f"[INFO] --agg-col not provided; using first numeric column: {agg_col}")

        if agg_col not in df.columns:
            print(f"[ERROR] --agg-col column not found: {agg_col}")
            raise SystemExit(2)

        if not pd.api.types.is_numeric_dtype(df[agg_col]):
            print(f"[ERROR] --agg-col is not numeric: {agg_col}")
            raise SystemExit(2)

        grouped = getattr(df.groupby(group_by)[agg_col], agg)()
        title = f"{agg.title()} of {agg_col} by {group_by}"
        y_label = f"{agg.title()}({agg_col})"

    # Pretty sort and plot
    grouped = grouped.sort_values(ascending=False)

    plt.figure()
    grouped.plot(kind=plot_kind)
    plt.title(title)
    plt.xlabel(group_by)
    plt.ylabel(y_label)
    plt.tight_layout()

    if show_plot:
        plt.show()
    else:
        plt.savefig(plot_out, dpi=150)
        print(f"[INFO] Saved chart to {plot_out}")

def write_report(path: str, df: pd.DataFrame) -> None:
    # capture df.info() into a string
    buf = io.StringIO()
    df.info(buf=buf)
    info_text = buf.getvalue()

    # head as markdown if available, else plain text fenced
    if hasattr(df, "to_markdown"):
        head_md = df.head().to_markdown(index=False)
    else:
        head_md = "```\n" + df.head().to_string(index=False) + "\n```"

    # numeric summary (optional)
    desc_md = ""
    numcols = df.select_dtypes(include=["number"]).columns
    if len(numcols) > 0:
        desc = df.describe()
        if hasattr(desc, "to_markdown"):
            desc_md = desc.to_markdown()
        else:
            desc_md = "```\n" + desc.to_string() + "\n```"

    content = [
        "# CSV Analyzer Report",
        "## Head",
        head_md,
        "## Info",
        "```\n" + info_text + "\n```",
    ]
    if desc_md:
        content += ["## Summary Stats", desc_md]

    Path(path).write_text("\n".join(content), encoding="utf-8")
    print(f"[INFO] Saved report to {path}")

def main() -> None:
    args = parse_args()
    df = load_csv(
        args.file,
        encoding=args.encoding,
        limit=args.limit,
        parse_dates=args.parse_dates,
    )

    # optional filters if you added them
    if getattr(args, "columns", None):
        missing = [c for c in args.columns if c not in df.columns]
        if missing:
            print(f"[ERROR] Missing columns: {missing}")
            raise SystemExit(2)
        df = df[args.columns]
    if getattr(args, "dropna", False):
        df = df.dropna()

    # >>> ADD THIS HERE <<<
    if args.save_report:
        write_report(args.save_report, df)

    # then continue with chart generation
    if args.group_by:
        make_chart(
            df,
            args.group_by,
            args.agg_col,
            args.agg,
            args.show_plot,
            args.plot_out,
            args.plot_kind,
        )

if __name__ == "__main__":
    main()
