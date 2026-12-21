"""So sánh hai file Excel, chỉ in các ô khác nhau (giá trị, màu chữ, màu nền).

Dùng:  python scripts/xlsx_diff.py <thực-tế.xlsx> <mong-đợi.xlsx> [--max 40]
Mã thoát: 0 giống hệt, 1 có khác biệt, 2 không đọc được file.
"""

import argparse
import sys

from openpyxl import load_workbook


def color_of(color):
    """Trả mã màu RGB dạng chuỗi, hoặc '-' nếu không có màu rõ ràng."""
    if color is None:
        return "-"
    if getattr(color, "type", None) == "rgb" and isinstance(color.rgb, str):
        rgb = color.rgb[-6:]
        return "-" if rgb == "000000" and color.rgb.startswith("FF") else rgb.upper()
    if getattr(color, "type", None) == "theme":
        return f"theme{color.theme}"
    if getattr(color, "type", None) == "indexed":
        return f"idx{color.indexed}"
    return "-"


def font_color(cell):
    return color_of(cell.font.color) if cell.font else "-"


def fill_color(cell):
    fill = cell.fill
    if fill is None or fill.fill_type in (None, "none"):
        return "-"
    return color_of(fill.fgColor)


def normal(value):
    if value is None:
        return ""
    if isinstance(value, float) and value == int(value):
        return str(int(value))
    return str(value).strip()


def load(path):
    try:
        return load_workbook(path, data_only=True)
    except Exception as error:  # noqa: BLE001
        print(f"KHÔNG ĐỌC ĐƯỢC {path}: {error}")
        return None


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("actual")
    parser.add_argument("expected")
    parser.add_argument("--max", type=int, default=40, help="số khác biệt in tối đa")
    args = parser.parse_args()

    actual = load(args.actual)
    expected = load(args.expected)
    if actual is None or expected is None:
        return 2

    diffs = []
    actual_names = actual.sheetnames
    expected_names = expected.sheetnames
    for name in expected_names:
        if name not in actual_names:
            diffs.append(f"[{name}] thiếu sheet trong kết quả")
    for name in actual_names:
        if name not in expected_names:
            diffs.append(f"[{name}] sheet thừa so với mong đợi")
    if actual_names != expected_names and set(actual_names) == set(expected_names):
        diffs.append(f"thứ tự sheet khác: {actual_names} so với {expected_names}")

    for name in expected_names:
        if name not in actual_names:
            continue
        sheet_a = actual[name]
        sheet_e = expected[name]
        rows = max(sheet_a.max_row, sheet_e.max_row)
        cols = max(sheet_a.max_column, sheet_e.max_column)
        for row in range(1, rows + 1):
            for col in range(1, cols + 1):
                cell_a = sheet_a.cell(row=row, column=col)
                cell_e = sheet_e.cell(row=row, column=col)
                where = f"[{name}]{cell_e.coordinate}"
                if normal(cell_a.value) != normal(cell_e.value):
                    diffs.append(
                        f"{where} giá trị: thực tế {normal(cell_a.value)!r}, "
                        f"mong đợi {normal(cell_e.value)!r}"
                    )
                if font_color(cell_a) != font_color(cell_e):
                    diffs.append(
                        f"{where} màu chữ: thực tế {font_color(cell_a)}, "
                        f"mong đợi {font_color(cell_e)}"
                    )
                if fill_color(cell_a) != fill_color(cell_e):
                    diffs.append(
                        f"{where} màu nền: thực tế {fill_color(cell_a)}, "
                        f"mong đợi {fill_color(cell_e)}"
                    )

    if not diffs:
        print("GIỐNG HỆT")
        return 0

    print(f"{len(diffs)} khác biệt")
    for line in diffs[: args.max]:
        print("  " + line)
    if len(diffs) > args.max:
        print(f"  … và {len(diffs) - args.max} khác biệt nữa")
    return 1


if __name__ == "__main__":
    sys.exit(main())
