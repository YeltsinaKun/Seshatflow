import sys
from openpyxl import load_workbook

wb = load_workbook(sys.argv[1], data_only=True)
for ws in wb:
    heads = [c.value for c in ws[1]]
    print("SHEET:", repr(ws.title))
    print("TIEU DE:", heads)
    col = next((i for i, h in enumerate(heads, 1) if str(h).strip().lower() == "delivery"), None)
    if not col:
        print("  -> khong thay cot Delivery")
        continue
    seen = set()
    for r in range(2, ws.max_row + 1):
        c = ws.cell(r, col)
        f, b = c.font.color, c.fill.fgColor
        info = (
            f"chu={f.type}:{f.value}" if f else "chu=mac dinh",
            f"nen={c.fill.fill_type}:{b.type}:{b.value}",
        )
        if info not in seen:
            seen.add(info)
            print(" ", c.coordinate, *info)
    print("  Conditional formatting:", len(ws.conditional_formatting))