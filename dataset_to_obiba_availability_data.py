"""
Dataset availability extractor.

This script converts multiple Parquet files in a given folder into a single
merged CSV file where feature columns are one of the followings:

- 1 → value present (non-null and non-empty)
- 0 → value missing or empty

The script processes only the immediate children of the input folder
(no recursive traversal).
"""

import pandas as pd
import argparse
import sys
from pathlib import Path

#: Columns that should NOT be binarized.
EXCLUDE_COLUMNS = [
    "pid",
    "referenceTimePoint",
    "eventTime",
    "exitTime",
    "lastRecordDate",
    "encounterId",
]


def parquet_to_binary_df(parquet_file_path: Path) -> pd.DataFrame:
    """
    Loads a Parquet file and converts selected columns into binary indicators.

    All columns except those listed in ``EXCLUDE_COLUMNS`` are transformed
    according to the following rule:

    - Value is non-null AND non-empty → 1
    - Value is null or empty          → 0

    Parameters
    ----------
    parquet_file_path : Path
        Path to the input Parquet file.

    Returns
    -------
    pd.DataFrame
        A DataFrame containing the original columns, where transformable
        columns have been binarized.
    """
    df = pd.read_parquet(parquet_file_path)

    transform_columns = [
        col for col in df.columns if col not in EXCLUDE_COLUMNS
    ]

    df[transform_columns] = (
            df[transform_columns].notna()
            & df[transform_columns].astype(str).ne("")
    ).astype(int)

    return df


def process_folder_and_merge(input_folder: Path, output_csv: Path) -> None:
    """
    Processes all Parquet files in a folder and merges them into a single CSV file.

    Each Parquet file is:
    1. Loaded
    2. Binary-transformed
    3. Appended row-wise to the output CSV

    Parameters
    ----------
    input_folder : Path
        Path to a directory containing Parquet files.

    output_csv : Path
        Path to the merged output CSV file.

    Notes
    -----
    - Only files with the ``.parquet`` extension are processed.
    - Subdirectories are ignored.
    - All Parquet files are assumed to share the same schema.
    - Failures in individual files do not stop the overall process.
    """
    parquet_files = sorted(input_folder.glob("*.parquet"))

    if not parquet_files:
        print(f"⚠️ No parquet files found in: {input_folder}")
        return

    print(f"📂 Found {len(parquet_files)} parquet file(s)")
    print(f"📄 Output CSV: {output_csv}")

    header_written = False
    success = 0
    failed = 0

    for i, parquet_file in enumerate(parquet_files, start=1):
        print(f"\n▶️ [{i}/{len(parquet_files)}] Processing: {parquet_file.name}")

        try:
            binary_df = parquet_to_binary_df(parquet_file)

            binary_df.to_csv(
                output_csv,
                mode="a",
                index=False,
                header=not header_written,
            )

            header_written = True
            success += 1
            print(f"✅ Appended {len(binary_df)} rows")

        except Exception as e:
            failed += 1
            print(f"❌ Failed: {parquet_file.name}")
            print(f"   ↳ Error: {e}")

    print("\n📊 Merge summary")
    print(f"   ✅ Files processed: {success}")
    print(f"   ❌ Files failed:    {failed}")
    print(f"   📄 Final CSV:       {output_csv}")


def main():
    """
    Entry point for command-line execution.

    Parses command-line arguments, validates input paths, and initiates
    the folder processing and CSV merge workflow.
    """
    parser = argparse.ArgumentParser(
        description="Convert all Parquet files in a folder into a single merged binary CSV file (1 = not empty, 0 = empty)."
    )
    parser.add_argument(
        "input_folder",
        help="Path to folder containing Parquet files"
    )
    parser.add_argument(
        "output_csv",
        help="Path to output merged CSV file"
    )

    args = parser.parse_args()

    input_folder = Path(args.input_folder)
    output_csv = Path(args.output_csv)

    if not input_folder.exists() or not input_folder.is_dir():
        print(f"❌ Input folder does not exist or is not a directory: {input_folder}")
        sys.exit(1)

    if output_csv.exists():
        print(f"⚠️ Output CSV already exists and will be overwritten: {output_csv}")
        output_csv.unlink()

    process_folder_and_merge(input_folder, output_csv)


if __name__ == "__main__":
    if len(sys.argv) == 1:
        print(
            "❗ Usage: python3 dataset_to_obiba_availability_data.py "
            "<input_folder> <output_csv>"
        )
        sys.exit(1)

    main()
