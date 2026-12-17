"""CLI 入口集成测试。"""

from pathlib import Path

import pytest

from roll_call_rand.cli import main

SAMPLE_ROSTER = str(Path(__file__).resolve().parents[1] / "data" / "sample_roster.json")


def test_cli_list_strategies(capsys: pytest.CaptureFixture[str]) -> None:
    exit_code = main(["--list-strategies"])
    captured = capsys.readouterr()

    assert exit_code == 0
    assert "uniform" in captured.out


def test_cli_draw_with_seed_and_explain(capsys: pytest.CaptureFixture[str]) -> None:
    exit_code = main(
        [
            "--roster",
            SAMPLE_ROSTER,
            "--count",
            "2",
            "--seed",
            "42",
            "--at",
            "2026-12-17T19:30:00",
            "--explain",
        ]
    )
    captured = capsys.readouterr()

    assert exit_code == 0
    assert "本次抽中 2 人" in captured.out
    assert "权重评估明细:" in captured.out
    assert "uniform=1.000" in captured.out


def test_cli_unknown_strategy_returns_error(capsys: pytest.CaptureFixture[str]) -> None:
    exit_code = main(["--roster", SAMPLE_ROSTER, "--strategies", "nonexistent"])
    captured = capsys.readouterr()

    assert exit_code == 1
    assert "错误:" in captured.err
