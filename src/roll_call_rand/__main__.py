"""支持通过 ``python -m roll_call_rand`` 直接运行 CLI。"""

from roll_call_rand.cli import main

if __name__ == "__main__":
    raise SystemExit(main())
