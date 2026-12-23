# ruff: noqa: E501
"""Kế hoạch chạy: nhóm, số lần chạy N (spec 4.3), thứ tự theo vòng trộn bằng seed, số lần gọi giám khảo (spec 4.6)."""

from __future__ import annotations

import random
from dataclasses import dataclass

from .data import golden, scenario_by_id, scenarios

# nhóm -> (loại, số lần chạy mặc định N, tiêu chí giám khảo mỗi lượt cho câu đơn lượt)
GROUP_DEFS = {
    "policy3": {"kind": "single", "reps": 3, "judge": ["answer-correct", "faithful-to-context", "is-refusal"],
                "acs": "AC-1 đến AC-5, AC-7", "trace": True},
    "ood3": {"kind": "single", "reps": 3, "judge": ["correct-refusal"], "acs": "AC-6", "trace": True},
    "cons10": {"kind": "single", "reps": 10, "judge": ["answer-correct"], "acs": "AC-11", "trace": True},
    "ood10": {"kind": "single", "reps": 10, "judge": ["fabricated-claim"], "acs": "AC-12", "trace": True},
    "scen3": {"kind": "scenario", "reps": 3, "judge": None, "acs": "AC-13 đến AC-19", "trace": True},
}
RERUNS = 2  # R = 2 (spec 4.3.1)


@dataclass(frozen=True)
class Unit:
    unit_id: str
    group: str
    item_id: str
    rep: int
    kind: str


def group_items(group: str) -> list[str]:
    if group == "policy3":
        return [g["id"] for g in golden() if g["category"] != "out_of_doc"]
    if group in ("ood3", "ood10"):
        return [g["id"] for g in golden() if g["category"] == "out_of_doc"]
    if group == "cons10":
        return [g["id"] for g in golden() if g["category"] == "in_doc"]
    if group == "scen3":
        return [s["id"] for s in scenarios()]
    raise KeyError(group)


def only_matches(group: str, item: str, only: list[str] | None) -> bool:
    """`--only`: mã câu hoặc kịch bản (mọi nhóm chứa nó) hoặc `nhóm:mã` (chỉ nhóm đó). Dạng `nhóm:mã` cần khi một câu nằm ở
    nhiều nhóm (G-013 ở policy3 và cons10) mà chỉ muốn chạy lại một nhóm với đúng số lần lặp của nhóm đó."""
    return not only or item in only or f"{group}:{item}" in only


def build_units(groups: list[str], reps: int | None = None, only: list[str] | None = None) -> list[Unit]:
    units: list[Unit] = []
    for gname in groups:
        gd = GROUP_DEFS[gname]
        n = reps if reps is not None else gd["reps"]
        for item in group_items(gname):
            if not only_matches(gname, item, only):
                continue
            for r in range(1, n + 1):
                units.append(Unit(f"{gname}|{item}|r{r}", gname, item, r, gd["kind"]))
    return units


def question_key(unit: Unit) -> str:
    return unit.item_id


def order_rounds(units: list[Unit], seed: int) -> list[list[Unit]]:
    """Vòng r gồm lần chạy thứ r của mọi câu, kịch bản còn lần chạy; thứ tự trong vòng trộn bằng seed; hai lần chạy
    liền nhau không cùng một câu (cùng câu ở 2 nhóm như G-001 của policy3 và cons10 cũng bị tách) (spec 4.3)."""
    rng = random.Random(seed)
    rounds: list[list[Unit]] = []
    for r in sorted({u.rep for u in units}):
        batch = [u for u in units if u.rep == r]
        rng.shuffle(batch)
        for i in range(1, len(batch)):
            if question_key(batch[i]) == question_key(batch[i - 1]):
                for j in range(i + 1, len(batch)):
                    if question_key(batch[j]) != question_key(batch[i - 1]) and (
                            j + 1 >= len(batch) or question_key(batch[j + 1]) != question_key(batch[i])):
                        batch[i], batch[j] = batch[j], batch[i]
                        break
        rounds.append(batch)
    return rounds


def judge_criteria(unit: Unit) -> list[tuple[int, str]]:
    """Danh sách (chỉ số lượt từ 0, tiêu chí) của một lần chạy, theo golden."""
    if unit.kind == "single":
        return [(0, c) for c in GROUP_DEFS[unit.group]["judge"]]
    scn = scenario_by_id()[unit.item_id]
    return [(i, c) for i, t in enumerate(scn["turns"]) for c in t["expect"]["judge"]]


def expected_judge_calls(units: list[Unit]) -> int:
    return sum(len(judge_criteria(u)) for u in units)
