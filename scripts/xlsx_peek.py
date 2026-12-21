"""In cấu trúc một file Excel thật gọn, để agent không phải đọc nguyên file.

Dùng:  python scripts/xlsx_peek.py <file.xlsx> [--rows 5] [--width 28]
In: tên sheet, kích thước, ô gộp, N dòng đầu mỗi sheet (cắt ô dài).
"""

import argparse
import sys

from openpyxl import load_workbook


def clip(value, width):
    if value is None:
        return ""
    text = str(value).replace("\n", " ").replace("\r", " ")
    return text if len(text) <= width else text[: width - 1] + "…"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file")
    parser.add_argument("--rows", type=int, default=5, help="số dòng đầu mỗi sheet")
    parser.add_argument("--width", type=int, default=28, help="độ dài tối đa mỗi ô")
    args = parser.parse_args()

    try:
        workbook = load_workbook(args.file, data_only=True)
    except Exception as error:  # noqa: BLE001
        print(f"KHÔNG ĐỌC ĐƯỢC {args.file}: {error}")
        return 2

    print(f"{args.file}: {len(workbook.sheetnames)} sheet")
    for sheet in workbook.worksheets:
        print(f"\n[{sheet.title!r}] {sheet.max_row} dòng x {sheet.max_column} cột")
        merged = [str(item) for item in sheet.merged_cells.ranges]
        if merged:
            shown = ", ".join(merged[:10])
            more = f" (+{len(merged) - 10})" if len(merged) > 10 else ""
            print(f"  ô gộp: {shown}{more}")
        last_row = min(args.rows, sheet.max_row)
        for row_index, row in enumerate(
            sheet.iter_rows(min_row=1, max_row=last_row, values_only=True), start=1
        ):
            cells = [clip(value, args.width) for value in row]
            while cells and cells[-1] == "":
                cells.pop()
            print(f"  {row_index:>3}: " + " | ".join(cells))
    return 0


if __name__ == "__main__":
    sys.exit(main())
