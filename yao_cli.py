#!/usr/bin/env python3
"""YaoLang CLI — 爻语言命令行入口。

用法:
  python3 yao_cli.py list                      查看 64 条指令
  python3 yao_cli.py run "艮艮 离离 乾乾" --data hello
  python3 yao_cli.py run "CREATE_ALL" --data hello
  python3 yao_cli.py compile "INPUT_ALL TRANSF_DIFF CREATE_ALL" -o out.py
"""
from __future__ import annotations

import json
import sys

from yao2 import HEX, YaoREPL

USAGE = __doc__


def cmd_list() -> None:
    """打印 64 卦指令表。"""
    for hb, info in sorted(HEX.items()):
        cn = info.get("classic", "")
        extra = f" ({cn})" if cn else ""
        print(f"{hb}  {info['name']}  {info['op']}_{info['mod']}  {info['desc']}{extra}")


def cmd_run(args: list[str]) -> None:
    code = args[0] if args else ""
    data = None
    if "--data" in args:
        data = args[args.index("--data") + 1]
    result = YaoREPL().eval(code, data)
    print(json.dumps(result, ensure_ascii=False, indent=2))


def cmd_compile(args: list[str]) -> None:
    code = args[0] if args else ""
    out = None
    if "-o" in args:
        out = args[args.index("-o") + 1]
    from yao_compiler import transpile

    print(transpile(code, out))


def main() -> None:
    args = sys.argv[1:]
    if not args or args[0] in ("-h", "--help"):
        print(USAGE)
        return
    command, rest = args[0], args[1:]
    if command == "list":
        cmd_list()
    elif command == "run":
        cmd_run(rest)
    elif command == "compile":
        cmd_compile(rest)
    else:
        print(f"unknown command: {command}")
        print(USAGE)
        sys.exit(2)


if __name__ == "__main__":
    main()
