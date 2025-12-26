import pandas as pd
import argparse
import sys


def parquet_to_binary_csv(parquet_file_path: str, csv_file_path: str) -> None:
    """
    Converts a Parquet file to a binary CSV format.
    For selected columns (excluding specified ones), non-empty values are encoded as 1 and empty/null as 0.

    Args:
        parquet_file_path (str): Path to the input .parquet file.
        csv_file_path (str): Path to the output .csv file.

    Returns:
        None
    """
    try:
        # Load the Parquet file into a DataFrame
        df = pd.read_parquet(parquet_file_path)
        # Columns to exclude from transformation
        exclude_columns = ["pid", "referenceTimePoint", "eventTime", "exitTime", "lastRecordDate", "encounterId"]

        # Columns to transform: all except excluded ones
        transform_columns = [col for col in df.columns if col not in exclude_columns]

        # Make a copy and apply binary transformation: 1 = not null/empty, 0 = null/empty
        binary_df = df.copy()
        binary_df[transform_columns] = (
                df[transform_columns].notna() & df[transform_columns].astype(str).ne('')
        ).astype(int)

        # Export to CSV
        binary_df.to_csv(csv_file_path, index=False)
        print(f"✅ Successfully converted '{parquet_file_path}' to binary '{csv_file_path}'")

    except Exception as e:
        print(f"❌ Error: {e}")
        sys.exit(1)


def main():
    """
     Parses command-line arguments and initiates the conversion process.
     """
    parser = argparse.ArgumentParser(
        description="Convert a Parquet file to a binary CSV file (1 = not empty, 0 = empty)."
    )
    parser.add_argument("path_to_parquet", help="Path to the input .parquet file")
    parser.add_argument("path_to_output_csv", help="Path to the output .csv file")

    args = parser.parse_args()

    parquet_to_binary_csv(args.path_to_parquet, args.path_to_output_csv)


if __name__ == "__main__":
    if len(sys.argv) == 1:
        print("❗ Usage: python3 dataset_to_obiba_availability_data.py <path_to_parquet> <path_to_output_csv>")
        sys.exit(1)
    main()
