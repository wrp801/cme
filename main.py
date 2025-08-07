import pandas as pd
import polars as pl
import argparse
import os
import sys
from typing import Union, Optional


def get_args():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "file",  help="The file to convert"
    )
    parser.add_argument(
        "-c",
        "--convert-to",
        dest="convert_to",
        help="The file type to convert to",
        choices=["csv", "parquet", "xlsx", 'json'],
    )
    parser.add_argument(
        "-o",
        "--output-file",
        dest="output_file",
        default=None,
        help="The output file to write. If omitted, the original filename will be preserved.",
        required=False,
    )
    parser.add_argument(
        "--use-pandas",
        dest="use_pandas",
        action="store_true",
        default=False,
        help="Determines whether to use the pandas engine. This can help if conversion fails with the default (polars)",
    )
    parser.add_argument(
        "--exclude-header",
        action="store_true",
        default=False,
        help="Whether to exclude headers. Only applicable for CSV files.",
    )
    parser.add_argument(
        "--compression",
        dest="compression",
        default="snappy",
        choices=["snappy", "gzip", "lzo", "zstd"],
        required=False,
        help="The compression type to use. Only applicable for parquet files",
    )

    return parser.parse_args()


def get_file_type(file_name: str):
    """Helper function to return the file extension

    Args:
        file_name:

    Returns:

    """
    return str(os.path.splitext(file_name)[1]).replace('.','').lower()


def read_file(engine: str, file: str) -> pd.DataFrame | pl.DataFrame:
    """Wrapper function to read the file with the appropriate engine and appropriate file type

    Args:
        engine: Choices include polars or pandas
        file: The name of the file

    Returns:

    """
    file_type = get_file_type(file)
    if engine == "pandas":
        if file_type == "csv":
            return pd.read_csv(file)
        elif file_type == "xlsx":
            return pd.read_excel(file)
        elif file_type == 'json':
            return pd.read_json(file)
        else:
            return pd.read_parquet(file)
    else:
        if file_type == "csv":
            return pl.read_csv(file)
        elif file_type == "xlsx":
            return pl.read_excel(file)
        elif file_type == 'json':
            return pl.read_json(file)
        else:
            return pl.read_parquet(file)


def write_file(
    engine: str,
    data: Union[pd.DataFrame, pl.DataFrame],
    output_file: str,
    file_type: str,
    header: Optional[bool] = True,
):
    target_file = f"{output_file}.{file_type}"
    if engine == "pandas":
        if file_type == "csv":
            data.to_csv(target_file, header=header, index = False)
            print(f"Created csv file {target_file}")
        elif file_type == "xlsx":
            data.to_excel(target_file, index = False)
            print(f"Created excel file {target_file}")
        elif file_type == 'json':
            data.to_json(target_file)
            print(f"Created JSON file {target_file}")
        else:
            data.to_parquet(target_file, compression="snappy")
            print(f"Created parquet file {target_file}")

    else:
        if file_type == "csv":
            data.write_csv(file=target_file, include_header=header)
            print(f"Created csv file {target_file}")
        elif file_type == "xlsx":
            data.write_excel(workbook=target_file)
            print(f"Created excel file {target_file}")
        elif file_type == 'json':
            data.write_json(target_file)
            print(f"Created JSON file {target_file}")
        else:
            data.write_parquet(target_file, compression="snappy")
            print(f"Created parquet file {target_file}")


def main():
    args = get_args()
    file = args.file
    convert_to = args.convert_to
    output_file = args.output_file
    use_pandas = args.use_pandas
    header = True if not args.exclude_header else False

    engine = "pandas" if use_pandas else "polars"

    if not output_file:
        output_file = os.path.splitext(file)[0]

    data = read_file(engine, file)

    write_file(
        engine,
        data=data,
        output_file=output_file,
        file_type=convert_to,
        header=header,
    )


if __name__ == "__main__":
    main()
