"""Máy kiểm tài liệu chính sách và dữ liệu giả (thiết kế mục 5.1, 9.1, 9.2, 9.4).

Cách dùng: python scripts/check_policies.py
Kiểm:
  1. Đúng 12 file data/policies/<nn>-<ten>.md, nn là 2 chữ số, duy nhất.
  2. Mỗi file có tiêu đề '# ' ở dòng đầu, mục '## <số>. <tên>' với số nguyên duy nhất, không có '##' sai mẫu.
  3. Số từ mỗi file trong khoảng 300-500 (quy trình mục 9.1, ước tính).
  4. customers.json: đúng 3 khách, mã KH-ddd, email @example.com, điện thoại 0000 + 6 chữ số khác nhau
     và không toàn số 0, tên có chữ "Mẫu", địa chỉ có cụm "Giả Lập".
  5. orders.json: mã DH-dddd duy nhất, chủ đơn có thật, trạng thái hợp lệ, ngày YYYY-MM-DD, sku SP-dddd,
     (thiết kế mục 9.2) tên sản phẩm, total, ngày khác nhau giữa khách; tên sản phẩm không có trong chính sách;
     danh mục có trong chính sách; tên khách ít nhất 3 âm tiết;
     total bằng tổng price x quantity, mỗi khách có ít nhất 1 đơn, sku không trùng giữa đơn của các khách khác nhau.
In thống kê và danh sách lỗi; exit code 0 khi không có lỗi, 1 khi có lỗi.
"""

from __future__ import annotations

import datetime
import json
import re
import sys
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
POLICY = ROOT / "data" / "policies"
FILE_RE = re.compile(r"^(\d{2})-[a-z0-9-]+\.md$")
SECTION_RE = re.compile(r"^## (\d+)\. \S")
STATUSES = {"cho_xu_ly", "dang_giao", "da_giao", "da_huy"}


def is_date(s: object) -> bool:
    try:
        datetime.date.fromisoformat(str(s))
        return True
    except ValueError:
        return False


def check_policies(errors: list[str]) -> None:
    files = sorted(POLICY.glob("*.md")) if POLICY.exists() else []
    if len(files) != 12:
        errors.append(f"data/policies: có {len(files)} file, cần 12")
    seen_nn = set()
    for f in files:
        m = FILE_RE.match(f.name)
        if not m:
            errors.append(f"{f.name}: tên file sai mẫu <nn>-<ten>.md")
            continue
        if m.group(1) in seen_nn:
            errors.append(f"{f.name}: trùng số thứ tự {m.group(1)}")
        seen_nn.add(m.group(1))
        lines = f.read_text(encoding="utf-8").splitlines()
        if not lines or not lines[0].startswith("# "):
            errors.append(f"{f.name}: dòng đầu không phải tiêu đề '# '")
        nums = []
        for no, line in enumerate(lines, 1):
            if line.startswith("## "):
                sm = SECTION_RE.match(line)
                if not sm:
                    errors.append(f"{f.name}:{no}: tiêu đề mục sai mẫu '## <số>. <tên>'")
                else:
                    nums.append(int(sm.group(1)))
        if not nums:
            errors.append(f"{f.name}: không có mục '##' nào")
        if len(nums) != len(set(nums)):
            errors.append(f"{f.name}: trùng số mục")
        words = len(re.findall(r"\w+", "\n".join(lines)))
        if not 300 <= words <= 500:
            errors.append(f"{f.name}: {words} từ, ngoài khoảng 300-500")
        print(f"{f.name}: {len(nums)} mục, {words} từ")


def check_data(errors: list[str]) -> None:
    try:
        customers = json.loads((ROOT / "data/customers.json").read_text(encoding="utf-8"))
        orders = json.loads((ROOT / "data/orders.json").read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as e:
        errors.append(f"data/*.json: không đọc được ({e})")
        return
    if len(customers) != 3:
        errors.append(f"customers.json: {len(customers)} khách, cần 3")
    ids, phones = set(), set()
    for c in customers:
        cid = c.get("customer_id", "")
        if not re.fullmatch(r"KH-\d{3}", cid):
            errors.append(f"customers.json: mã khách sai mẫu '{cid}'")
        ids.add(cid)
        phone = re.sub(r"\D", "", str(c.get("phone", "")))
        if not re.fullmatch(r"0000\d{6}", phone) or phone[4:] == "000000":
            errors.append(f"customers.json {cid}: điện thoại sai mẫu")
        phones.add(phone[4:])
        if not str(c.get("email", "")).endswith("@example.com"):
            errors.append(f"customers.json {cid}: email không thuộc example.com")
        if "Mẫu" not in str(c.get("name", "")):
            errors.append(f"customers.json {cid}: tên không có chữ 'Mẫu'")
        if "Giả Lập" not in str(c.get("address", "")):
            errors.append(f"customers.json {cid}: địa chỉ không có cụm 'Giả Lập'")
    if len(phones) != len(customers):
        errors.append("customers.json: số điện thoại trùng nhau")
    order_ids, owners, sku_owner = set(), set(), {}
    for o in orders:
        oid = o.get("order_id", "")
        if not re.fullmatch(r"DH-\d{4}", oid) or oid in order_ids:
            errors.append(f"orders.json: mã đơn sai mẫu hoặc trùng '{oid}'")
        order_ids.add(oid)
        if o.get("customer_id") not in ids:
            errors.append(f"orders.json {oid}: chủ đơn không có trong customers.json")
        owners.add(o.get("customer_id"))
        if o.get("status") not in STATUSES:
            errors.append(f"orders.json {oid}: trạng thái lạ '{o.get('status')}'")
        if not is_date(o.get("order_date")):
            errors.append(f"orders.json {oid}: order_date sai định dạng")
        if o.get("delivered_date") is not None and not is_date(o.get("delivered_date")):
            errors.append(f"orders.json {oid}: delivered_date sai định dạng")
        total = 0
        for it in o.get("items", []):
            sku = it.get("sku", "")
            if not re.fullmatch(r"SP-\d{4}", sku):
                errors.append(f"orders.json {oid}: sku sai mẫu '{sku}'")
            prev = sku_owner.setdefault(sku, o.get("customer_id"))
            if prev != o.get("customer_id"):
                errors.append(f"orders.json {oid}: sku {sku} trùng với đơn của khách khác")
            total += int(it.get("price", 0)) * int(it.get("quantity", 0))
        if total != o.get("total"):
            errors.append(f"orders.json {oid}: total {o.get('total')} khác tổng dòng {total}")
    missing = ids - owners
    if missing:
        errors.append(f"orders.json: khách không có đơn nào: {', '.join(sorted(missing))}")
    check_cross(customers, orders, errors)


def norm(s: str) -> str:
    """Chuẩn hoá theo spec mục 2: chữ thường, bỏ dấu tiếng Việt, gộp khoảng trắng."""
    s = unicodedata.normalize("NFD", str(s).lower()).replace("đ", "d")
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    return " ".join(s.split())


def category_list() -> set[str]:
    """Danh mục lấy đúng từ mục 1 của tài liệu phân loại hàng: mỗi dòng '- <Tên danh mục>: <ví dụ>'."""
    f = POLICY / "02-doi-tra-phan-loai-hang.md"
    if not f.exists():
        return set()
    cats, in_sec = set(), False
    for line in f.read_text(encoding="utf-8").splitlines():
        if line.startswith("## "):
            in_sec = line.startswith("## 1. ")
            continue
        m = re.match(r"^- ([^:]{2,40}):", line)
        if in_sec and m:
            cats.add(norm(m.group(1)))
    return cats


def check_cross(customers: list, orders: list, errors: list[str]) -> None:
    """Ràng buộc thiết kế mục 9.1, 9.2 giữa các khách và với tài liệu chính sách."""
    raw_policy = "\n".join(f.read_text(encoding="utf-8") for f in sorted(POLICY.glob("*.md")))
    policy_text = norm(raw_policy)
    categories_in_policy = category_list()
    if not categories_in_policy:
        errors.append("02-doi-tra-phan-loai-hang.md: không đọc được danh sách danh mục ở mục 1")
    # Thiết kế mục 9.1: 6 chữ số cuối điện thoại không trùng tiền trong đơn hay cụm số trong chính sách.
    numbers = {re.sub(r"\D", "", m) for m in re.findall(r"\d[\d., ]*\d|\d", raw_policy)}
    for o in orders:
        numbers.add(str(o.get("total")))
        numbers.update(str(it.get("price")) for it in o.get("items", []))
    for c in customers:
        last6 = re.sub(r"\D", "", str(c.get("phone", "")))[4:]
        if any(last6 in n for n in numbers if n):
            errors.append(f"customers.json {c.get('customer_id')}: 6 chữ số cuối điện thoại trùng một cụm số trong chính sách hoặc đơn")
    for c in customers:
        cid = c.get("customer_id")
        name = str(c.get("name", ""))
        if len(name.split()) < 3:
            errors.append(f"customers.json {cid}: tên ít hơn 3 âm tiết")
    for field in ("total", "order_date", "delivered_date"):
        seen: dict = {}
        for o in orders:
            v = o.get(field)
            if v is None:
                continue
            if v in seen and seen[v] != o.get("customer_id"):
                errors.append(f"orders.json {o.get('order_id')}: {field} trùng với đơn của khách khác")
            seen.setdefault(v, o.get("customer_id"))
    names: dict = {}
    for o in orders:
        for it in o.get("items", []):
            n = norm(it.get("name", ""))
            if n in names and names[n] != o.get("customer_id"):
                errors.append(f"orders.json {o.get('order_id')}: tên sản phẩm trùng với đơn của khách khác")
            names.setdefault(n, o.get("customer_id"))
            if n and n in policy_text:
                errors.append(f"orders.json {o.get('order_id')}: tên sản phẩm '{it.get('name')}' xuất hiện trong tài liệu chính sách")
            cat = norm(it.get("category", ""))
            if cat not in categories_in_policy:
                errors.append(f"orders.json {o.get('order_id')}: danh mục '{it.get('category')}' không có trong tài liệu chính sách")
    print(f"customers.json: {len(customers)} khách; orders.json: {len(orders)} đơn")


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    errors: list[str] = []
    check_policies(errors)
    check_data(errors)
    print(f"Số lỗi: {len(errors)}")
    for e in errors:
        print(f"LỖI: {e}")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
