"""基于 JSON 文件的成员名单仓库实现。"""

from __future__ import annotations

import json
from collections.abc import Mapping, Sequence
from datetime import datetime, time
from pathlib import Path
from typing import Any

from roll_call_rand.exceptions import RosterLoadError
from roll_call_rand.models import Member, TimeSlot
from roll_call_rand.storage.base import MemberRepository


def _parse_timeslot(raw: Mapping[str, Any]) -> TimeSlot:
    return TimeSlot(
        weekday=int(raw["weekday"]),
        start=time.fromisoformat(str(raw["start"])),
        end=time.fromisoformat(str(raw["end"])),
    )


def _serialize_timeslot(slot: TimeSlot) -> dict[str, Any]:
    return {
        "weekday": slot.weekday,
        "start": slot.start.strftime("%H:%M"),
        "end": slot.end.strftime("%H:%M"),
    }


def _parse_member(raw: Mapping[str, Any]) -> Member:
    raw_schedule = raw.get("schedule", [])
    if not isinstance(raw_schedule, list):
        raise TypeError("schedule 字段必须为数组")

    raw_tags = raw.get("tags", [])
    if not isinstance(raw_tags, list):
        raise TypeError("tags 字段必须为数组")

    raw_last = raw.get("last_selected_at")
    last_selected_at = datetime.fromisoformat(str(raw_last)) if raw_last else None

    return Member(
        member_id=str(raw["member_id"]),
        name=str(raw["name"]),
        group=str(raw.get("group", "")),
        activity_score=float(raw.get("activity_score", 0.0)),
        schedule=tuple(_parse_timeslot(item) for item in raw_schedule),
        past_selections=int(raw.get("past_selections", 0)),
        last_selected_at=last_selected_at,
        tags=tuple(str(tag) for tag in raw_tags),
    )


def _serialize_member(member: Member) -> dict[str, Any]:
    return {
        "member_id": member.member_id,
        "name": member.name,
        "group": member.group,
        "activity_score": member.activity_score,
        "schedule": [_serialize_timeslot(slot) for slot in member.schedule],
        "past_selections": member.past_selections,
        "last_selected_at": (
            member.last_selected_at.isoformat(timespec="seconds")
            if member.last_selected_at is not None
            else None
        ),
        "tags": list(member.tags),
    }


class JsonMemberRepository(MemberRepository):
    """使用 UTF-8 编码 JSON 文件读写成员名单。"""

    def __init__(self, path: str | Path) -> None:
        self._path = Path(path)

    @property
    def path(self) -> Path:
        """当前仓库关联的 JSON 文件路径。"""
        return self._path

    def load_members(self) -> list[Member]:
        """读取并校验 JSON 名单文件；支持 ``{\"members\": [...]}`` 或顶层数组格式。"""
        try:
            content = self._path.read_text(encoding="utf-8")
            payload = json.loads(content)
            if isinstance(payload, dict):
                raw_members = payload.get("members")
                if not isinstance(raw_members, list):
                    raise TypeError("JSON 对象必须包含数组类型的 'members' 字段")
            elif isinstance(payload, list):
                raw_members = payload
            else:
                raise TypeError("JSON 顶层结构必须为对象或数组")

            return [_parse_member(item) for item in raw_members]
        except (OSError, json.JSONDecodeError, KeyError, TypeError, ValueError) as exc:
            raise RosterLoadError(f"无法从 '{self._path}' 加载成员名单: {exc}") from exc

    def save_members(self, members: Sequence[Member]) -> None:
        """将成员列表写回 JSON 文件。"""
        try:
            self._path.parent.mkdir(parents=True, exist_ok=True)
            payload = {"members": [_serialize_member(member) for member in members]}
            self._path.write_text(
                json.dumps(payload, indent=2, ensure_ascii=False) + "\n",
                encoding="utf-8",
            )
        except OSError as exc:
            raise RosterLoadError(f"无法写入成员名单到 '{self._path}': {exc}") from exc
