"""겹치는 시간 계산 — 결정론적 로직 (LLM이 아니라 코드로 처리)."""

from __future__ import annotations

from dataclasses import dataclass


# 참석자 이름 -> 그 사람이 가능한 슬롯 라벨 목록
Availability = dict[str, list[str]]


@dataclass
class SlotStatus:
    slot: str
    available_count: int
    available_people: list[str]
    missing: list[str]


@dataclass
class CommonSlotResult:
    candidate_slots: list[str]
    participants: list[str]
    full_match: list[str]  # 전원이 가능한 슬롯
    per_slot: list[SlotStatus]  # 슬롯별 가능 인원 (부분 일치 확인용)


def _norm(s: str) -> str:
    return s.strip().lower()


def find_common_slots(
    participants: list[str],
    candidate_slots: list[str],
    availability: Availability,
) -> CommonSlotResult:
    """candidate_slots 각각에 대해 participants 전원의 교집합을 구한다.

    이름 비교는 공백/대소문자 무시.
    """
    avail_by_person: dict[str, set[str]] = {
        _norm(person): {_norm(slot) for slot in slots}
        for person, slots in availability.items()
    }

    per_slot: list[SlotStatus] = []
    for slot in candidate_slots:
        slot_key = _norm(slot)
        available_people: list[str] = []
        missing: list[str] = []
        for p in participants:
            person_slots = avail_by_person.get(_norm(p))
            if person_slots and slot_key in person_slots:
                available_people.append(p)
            else:
                missing.append(p)
        per_slot.append(
            SlotStatus(
                slot=slot,
                available_count=len(available_people),
                available_people=available_people,
                missing=missing,
            )
        )

    full_match = [
        s.slot for s in per_slot if not s.missing and participants
    ]

    return CommonSlotResult(
        candidate_slots=candidate_slots,
        participants=participants,
        full_match=full_match,
        per_slot=per_slot,
    )
