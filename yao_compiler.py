"""
☰ 爻语言编译器 v1 — 爻语言 → Python 代码翻译器
==============================================
将爻语言程序（卦象序列）编译为可独立运行的Python代码。
不依赖 yao2.py 虚拟机。
"""

import os, sys

# 卦象 → Python代码映射
OP_MAP = {
    # CREATE
    "111111": "out = data  # 乾为天：输出数据",
    "111110": "mem['link'] = data  # 乾兑：连接",
    "111101": "out = f'transformed({data})'  # 乾离：变换输出",
    "111100": "out = data  # 乾震：触发输出",
    "111011": "data = input()  # 乾巽：获取输入",
    "111010": "if regs[0]: regs[5]=1  # 天水讼：条件分支",
    "111001": "v_idx = len(mem); mem[f'v{v_idx}'] = data; out = f'v{v_idx}'  # 艮为山：存储",
    "111000": "regs = [None]*6  # 坤：归零",
    
    # INPUT operations
    "011111": "data = data  # 巽乾：输入全部",
    "011110": "data = str(data)  # 巽兑：输入连接",
    "011101": "data = str(data)[::-1]  # 巽离：输入变换",
    "011100": "data = data if data else 'trigger'  # 巽震：输入触发",
    "011011": "data = input('> ')  # 巽巽：交互输入",
    "011010": "data = bool(data)  # 巽坎：输入测试",
    "011001": "data = data  # 巽艮：输入单个（从参数接收）",
    "011000": "data = None  # 巽坤：输入归零",
    
    # STORE operations
    "001111": "v_idx = len(mem); mem[f'v{v_idx}']=data  # 艮乾：存储全部",
    "001110": "mem['link'] = data  # 艮兑：存储连接",
    "001101": "data = str(data)[:100]  # 艮离：存储变换",
    "001100": "data = str(data).upper() if isinstance(data, str) else data  # 艮震：存储行动",
    "001011": "data = str(data).lower() if isinstance(data, str) else data  # 艮巽：存储输入",
    "001010": "data = str(data).strip() if isinstance(data, str) else data  # 艮坎：存储测试",
    "001001": "v_idx = len(mem); mem[f'v{v_idx}']=data  # 艮为山：存储单个",
    "001000": "data = None  # 艮坤：存储归零",
    
    # TRANSF (transform) operations
    "101111": "data = str(data)  # 离乾：变换全部",
    "101110": "data = data + data if isinstance(data, str) else data * 2  # 离兑：变换连接",
    "101101": "data = data[::-1] if isinstance(data, str) else -data  # 离为火：变换",
    "101100": "data = list(data) if isinstance(data, (str, tuple)) else data  # 离震：变换行动",
    "101011": "data = str(data).swapcase()  # 离巽：变换输入",
    "101010": "data = len(data) if hasattr(data, '__len__') else abs(data)  # 离坎：变换测试",
    "101001": "data = data[0] if isinstance(data, (list, str, tuple)) else data  # 离艮：变换单个",
    "101000": "data = 0 if isinstance(data, (int, float)) else ''  # 离坤：变换归零",
}

# LIB标准库 → Python代码映射
LIB_MAP = {
    "时间.现在":     "import time; out = time.time()",
    "时间.格式化":   "import time; out = time.ctime()",
    "数据.长度":     "out = len(data) if data else 0",
    "数据.排序":     "out = sorted(data) if data else []",
    "数据.合并":     "out = ''.join(data) if data else ''",
    "文件.读取":     "out = open(data).read() if data else ''",
    "文件.列表":     "import os; out = os.listdir(data) if data else []",
    "文件.是否存在": "import os; out = os.path.exists(data) if data else False",
    "数学.求和":     "out = sum(data) if data else 0",
    "数学.平均":     "out = sum(data)/len(data) if data and len(data) else 0",
}


def compile_to_python(hexagrams: list, lib_regs: dict = None) -> str:
    """将爻语言卦象序列编译为Python代码"""
    lines = [
        "#!/usr/bin/env python3",
        "# 由爻语言编译器 v1 自动生成",
        "",
        "def main(data=None):",
        "    if data is None: data = \"\"",
        "    mem = {}",
        "    regs = [None] * 6",
        "    out = None",
        "",
    ]
    
    for hb in hexagrams:
        if hb.startswith("LIB:"):
            lib_name = hb[4:]
            if lib_name in LIB_MAP:
                lines.append(f"    # {hb}")
                lines.append(f"    {LIB_MAP[lib_name]}")
                lines.append(f"    data = out")
            else:
                lines.append(f"    # {hb} (未实现)")
        elif hb.startswith("PY:"):
            fn_name = hb[3:]
            lines.append(f"    # {hb}")
            lines.append(f"    import builtins")
            lines.append(f"    _fn = getattr(builtins, '{fn_name}', None)")
            lines.append(f"    if _fn: out = _fn(data) if data else _fn()")
            lines.append(f"    data = out")
        elif hb in OP_MAP:
            code = OP_MAP[hb]
            lines.append(f"    # {hb}")
            lines.append(f"    {code}")
        else:
            lines.append(f"    # {hb} (未知指令)")
    
    lines.extend([
        "",
        "    return out",
        "",
        'if __name__ == "__main__":',
        "    result = main()",
        "    print(result)",
    ])
    
    return "\n".join(lines)


def transpile(yao_code: str, output_path: str = None) -> str:
    """爻语言源码 → Python文件"""
    from yao2 import YaoREPL
    repl = YaoREPL()
    prog = repl.vm.compile(yao_code)
    
    py_code = compile_to_python(prog)
    
    if output_path:
        os.makedirs(os.path.dirname(output_path) or ".", exist_ok=True)
        with open(output_path, "w") as f:
            f.write(py_code)
        os.chmod(output_path, 0o755)
    
    return py_code


if __name__ == "__main__":
    # 测试编译
    test_code = "INPUT_ALL TRANSF_DIFF CREATE_ALL"
    print(transpile(test_code))


def safe_run(func):
    """错误处理包装器"""
    def wrapper(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except Exception as e:
            log.error("{func.__name__} failed: {e}")
            return {"success": False, "error": str(e)[:200]}
    return wrapper
