
import argparse
import json
import sys
from pathlib import Path

from scripts.run_analysis import run_analysis


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="AI Data Analyst - Analyze business datasets."
    )

    parser.add_argument(
        "file",
        help="Path to the input CSV or XLSX dataset.",
    )

    parser.add_argument(
        "--clean",
        action="store_true",
        help="Clean the dataset and analyze a separate copy.",
    )

    parser.add_argument(
        "--clean-output",
        help="Path for the cleaned dataset.",
    )

    parser.add_argument(
        "--question",
        help="Ask a business question about the dataset.",
    )

    parser.add_argument(
        "--format",
        choices=["markdown", "json"],
        default="markdown",
        help="Report format. Default: markdown.",
    )

    parser.add_argument(
        "--output",
        help="Path to save the generated report.",
    )

    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()

    try:
        if args.clean and not args.clean_output:
            parser.error(
                "--clean-output is required when --clean is used."
            )

        if args.clean_output and not args.clean:
            parser.error(
                "--clean must be used with --clean-output."
            )

        report_path = (
            Path(args.output) if args.output else None
        )

        if report_path and report_path.exists():
            raise FileExistsError(
                f"Report output already exists: {report_path}"
            )

        result = run_analysis(
            input_file=args.file,
            clean=args.clean,
            clean_output_file=args.clean_output,
            report_format=args.format,
            question=args.question,
        )

        report_content = result["report"]["content"]

        if report_path:
            report_path.parent.mkdir(
                parents=True,
                exist_ok=True,
            )

            report_path.write_text(
                report_content,
                encoding="utf-8",
            )

            print(f"Report saved to: {report_path}")

        else:
            print(report_content)

        if result["cleaning"]:
            print(
                "\nCleaned dataset saved to: "
                f"{result['cleaning']['output_file']}",
                file=sys.stderr,
            )

        if result["qa"]:
            print("\nBusiness Question:")
            print(
                result["qa"].get("answer", result["qa"])
            )

        return 0

    except SystemExit:
        raise

    except Exception as exc:
        print(
            f"Error: {exc}",
            file=sys.stderr,
        )
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
