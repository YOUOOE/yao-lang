"""
爻语言 v2.0 — 基于易经的AI通用计算语言
=========================================
原创：YOUOOE（爻语言 YaoLang）
import logging
log = logging.getLogger("yaolang.vm")


设计：64卦 = 64指令 · 卦变 = 程序执行 · 阴阳 = 0和1
"""

import random, json, os

# ═══════════════════════════════
# 八卦 → 8操作 × 8修饰 = 64指令
# ═══════════════════════════════

TRIGRAM = [
    ("111", "乾", "CREATE", "创建·输出"),
    ("110", "兑", "COMM",   "通讯·连接"),
    ("101", "离", "TRANSF", "变换·计算"),
    ("100", "震", "ACT",    "行动·触发"),
    ("011", "巽", "INPUT",  "输入·获取"),
    ("010", "坎", "TEST",   "测试·过滤"),
    ("001", "艮", "STORE",  "存储·保持"),
    ("000", "坤", "LOAD",   "接收·加载"),
]

MODIFIER = [
    ("111", "乾", "ALL",   "全量"),
    ("110", "兑", "LINK",  "连接"),
    ("101", "离", "DIFF",  "变化"),
    ("100", "震", "NEW",   "新建"),
    ("011", "巽", "OLD",   "已有"),
    ("010", "坎", "DEEP",  "深度"),
    ("001", "艮", "ONE",   "单个"),
    ("000", "坤", "ZERO",  "归零"),
]

# 64卦表
HEX = {}  # binary -> {name, op, mod, desc}
HEX_BY_NAME = {}  # name -> binary

for up_bin, up_name, up_op, up_desc in TRIGRAM:
    for low_bin, low_name, low_mod, low_desc in MODIFIER:
        hb = up_bin + low_bin
        name = f"{up_name}{low_name}"
        op = up_op
        md = low_mod
        HEX[hb] = {
            "name": name, "op": op, "mod": md,
            "upper": up_name, "lower": low_name,
            "desc": f"{up_desc}·{low_desc}",
            "bin": hb,
        }
        HEX_BY_NAME[name] = hb
        HEX_BY_NAME[f"{op}_{md}"] = hb

# 经典卦名映射
CLASSIC_NAMES = {
    "111111":"乾为天","000000":"坤为地","010010":"坎为水","101101":"离为火",
    "100100":"震为雷","011011":"巽为风","001001":"艮为山","110110":"兑为泽",
    "111000":"天地否","000111":"地天泰","111010":"天水讼","010111":"水天需",
    "101000":"火地晋","000101":"地火明夷","100010":"雷水解","010100":"水雷屯",
}
for hb, cn in CLASSIC_NAMES.items():
    if hb in HEX:
        HEX[hb]["classic"] = cn
        HEX_BY_NAME[cn] = hb

# ── 中文关键词提取（爻语言 TRANSF_DIFF / CREATE_DIFF 的真变换语义）──
_STOP_WORDS = {
    "的","了","是","在","吗","呢","吧","啊","我","你","他","她","它","我们","你们",
    "他们","这个","那个","怎么","什么","为什么","怎样","如何","请","告诉","一下",
    "一个","可以","需要","应该","要","会","能","有","没有","不","很","也","就","都",
    "以及","或者","然后","但是","因为","所以","如果","吗","啊","哦","嗯","哦哦",
    "快","满了","该先","先","该","已经","还是","现在","今天","昨天","时候","问题",
    "情况","步骤","方法","方式","东西","事情","方面","说","做","用","看","问","给",
    "等等","等等等","什么","哪些","多少","多久","为什么","啥",
}

def _extract_keywords(text) -> str:
    """从文本中提取中文概念关键词（2-6字词组，过滤停用词）。
    这是爻语言'变化/DIFF'的真实语义：把输入变换为概念集合，供后续推理使用。"""
    if text is None:
        return ""
    if not isinstance(text, str):
        return str(text)
    import re as _re
    # 中文词组：2-6字连续中文
    words = _re.findall(r'[\u4e00-\u9fff]{2,6}', text)
    # 英文/数字词
    en_words = _re.findall(r'[A-Za-z][A-Za-z0-9_\-]{1,30}', text)
    result = []
    seen = set()
    for w in words + en_words:
        w2 = w.strip()
        if len(w2) < 2 or len(w2) > 20:
            continue
        if w2 in _STOP_WORDS:
            continue
        if w2 not in seen:
            seen.add(w2)
            result.append(w2)
    return " ".join(result[:12])  # 最多12个关键词

# ═══════════════════════════════
# 爻语言虚拟机
# ═══════════════════════════════

class YaoVM:
    def __init__(self):
        self.mem = {}
        self.regs = [None]*6
        self.pc = 0
        self.prog = []
        self.trace = []
        self.state = "000000"
        self._subs = {}
        self._call_stack = []
        self._loop_stack = []  # 循环栈
        self._lib_programs = {}  # 爻语言写的标准库
    
    def reg_lib(self, name: str, yao_code: str):
        """用爻语言注册标准库函数"""
        self._lib_programs[name] = yao_code
    
    def reg_sub(self, name: str, hex_list: list):
        """注册子程序"""
        self._subs[name] = [h for h in hex_list if h in HEX]
    
    def compile(self, src: str) -> list:
        """编译：简体中文卦名 / 英文操作码 / 二进制 / CALL:名称 / PY:函数"""
        result = []
        for token in src.replace("\n"," ").split():
            t = token.strip()
            if not t: continue
            if t in HEX:
                result.append(t)
            elif t in HEX_BY_NAME:
                result.append(HEX_BY_NAME[t])
            elif t.startswith("CALL:") and t[5:] in self._subs:
                result.append(t)
            elif t.startswith("LIB:"):
                result.append(t)  # 标准库调用
            elif t.startswith("PY:"):
                result.append(t)  # 兼容旧版
            elif len(t)==6 and all(c in "01" for c in t) and t in HEX:
                result.append(t)
        return result
    
    def load(self, prog_hex: list):
        self.prog = [h for h in prog_hex if h in HEX or (isinstance(h, str) and (h.startswith("CALL:") or h.startswith("LIB:") or h.startswith("PY:")))]
        self.pc = 0; self.trace = []
        return len(self.prog)
    
    def exec_one(self, hb: str, data=None) -> dict:
        """执行单条指令（含标准库扩展）"""
        if hb not in HEX:
            # 爻语言标准库调用 LIB:模块.函数
            if hb.startswith("LIB:"):
                _lib_path = hb[4:]
                # 优先执行爻语言写的标准库
                if _lib_path in self._lib_programs:
                    _code = self._lib_programs[_lib_path]
                    _prog = self.compile(_code)
                    if _prog:
                        _saved_prog = list(self.prog)
                        _saved_pc = self.pc
                        self.load(_prog)
                        _results = self.run(lambda i: data)
                        self.prog = _saved_prog
                        self.pc = _saved_pc
                        _last_out = _results[-1].get("out", "") if _results else ""
                        return {"inst": hb, "name": f"lib.{_lib_path}", "op": "LIB", "mod": "", "out": str(_last_out)[:200]}
                try:
                    # 标准库映射表（Python lambda回退）
                    _LIB_MAP = {
                        # ── 时间 ──
                        "时间.现在":     (lambda *a: __import__('time').time(), "当前时间戳"),
                        "时间.格式化":   (lambda *a: __import__('time').ctime(), "格式化时间"),
                        "时间.日期":     (lambda *a: __import__('time').strftime('%Y-%m-%d'), "当前日期"),
                        "时间.等待":     (lambda *a: __import__('time').sleep(a[0]) if a else None, "等待秒数"),
                        # ── 数据 ──
                        "数据.长度":     (lambda *a: len(a[0]) if a else 0, "计算长度"),
                        "数据.分割":     (lambda *a: str(a[0]).split(str(a[1]) if len(a)>1 else ' '), "分割字符串"),
                        "数据.排序":     (lambda *a: sorted(a[0]) if a else [], "排序"),
                        "数据.合并":     (lambda *a: ''.join(a[0]) if a else '', "合并字符串"),
                        "数据.反转":     (lambda *a: a[0][::-1] if a else '', "反转"),
                        "数据.去重":     (lambda *a: list(set(a[0])) if a else [], "去重"),
                        "数据.切片":     (lambda *a: a[0][:int(a[1])] if len(a)>1 and a[0] else '', "取前N个"),
                        "数据.格式化":   (lambda *a: str(a[0]) if a else '', "转为字符串"),
                        # ── 数学 ──
                        "数学.求和":     (lambda *a: sum(a[0]) if a and hasattr(a[0],'__iter__') else a[0] if a else 0, "求和"),
                        "数学.平均":     (lambda *a: sum(a[0])/len(a[0]) if a and a[0] else 0, "平均值"),
                        "数学.最大值":   (lambda *a: max(a[0]) if a and a[0] else 0, "最大值"),
                        "数学.最小值":   (lambda *a: min(a[0]) if a and a[0] else 0, "最小值"),
                        "数学.绝对值":   (lambda *a: abs(a[0]) if a else 0, "绝对值"),
                        "数学.取整":     (lambda *a: round(a[0]) if a else 0, "四舍五入"),
                        "数学.乘方":     (lambda *a: a[0]**a[1] if len(a)>1 else a[0]**2 if a else 0, "乘方"),
                        # ── 文件 ──
                        "文件.读取":     (lambda *a: open(a[0]).read() if a else '', "读取文件"),
                        "文件.写入":     (lambda *a: open(a[0],'w').write(str(a[1])) if len(a)>1 else None, "写入文件"),
                        "文件.列表":     (lambda *a: __import__('os').listdir(a[0]) if a else [], "列出目录"),
                        "文件.是否存在": (lambda *a: __import__('os').path.exists(a[0]) if a else False, "检查存在"),
                        "文件.大小":     (lambda *a: __import__('os').path.getsize(a[0]) if a and __import__('os').path.exists(a[0]) else 0, "文件大小"),
                        "文件.目录名":   (lambda *a: __import__('os').path.dirname(a[0]) if a else '', "目录名"),
                        # ── 系统 ──
                        "系统.信息":     (lambda *a: f"cpu_count:{__import__('os').cpu_count()}", "系统信息"),
                        "系统.环境变量": (lambda *a: __import__('os').environ.get(str(a[0]),'') if a else '', "环境变量"),
                        "系统.进程ID":   (lambda *a: str(__import__('os').getpid()), "进程ID"),
                        # ── 记忆 ──
                        "记忆.存储":     (lambda *a: open(__import__('os').path.expanduser('~/.yaolang/memory.jsonl'),'a').write(__import__('json').dumps({'t':__import__('time').time(),'d':str(a[0])[:200]},ensure_ascii=False)+'\n') or 'ok' if a else '', "存储记忆"),
                        "记忆.检索":     (lambda *a: [__import__('json').loads(l)['d'] for l in open(__import__('os').path.expanduser('~/.yaolang/memory.jsonl')).readlines()[-5:]][::-1] if __import__('os').path.exists(__import__('os').path.expanduser('~/.yaolang/memory.jsonl')) else [], "最近记忆"),
                        "记忆.统计":     (lambda *a: str(sum(1 for _ in open(__import__('os').path.expanduser('~/.yaolang/memory.jsonl')))) if __import__('os').path.exists(__import__('os').path.expanduser('~/.yaolang/memory.jsonl')) else '0', "记忆数量"),
                        # ── 网络 ──
                        "网络.获取":     (lambda *a: __import__('urllib.request').urlopen(a[0], timeout=5).read().decode('utf-8','ignore')[:500] if a else '', "HTTP GET"),
                        "网络.检查":     (lambda *a: __import__('urllib.request').urlopen(a[0], timeout=3).getcode() if a else 0, "HTTP状态码"),
                    }
                    _fn, _desc = _LIB_MAP.get(_lib_path, (None, None))
                    if _fn:
                        _args = [data]
                        _result = _fn(*_args)
                        return {"inst": hb, "name": f"lib.{_lib_path}", "op": "LIB", "mod": "", "out": str(_result)[:200]}
                except:
                    pass
            return {"error": f"未知卦 {hb}"}
        
        inst = HEX[hb]
        op, mod = inst["op"], inst["mod"]
        r = {"inst": hb, "name": inst.get("classic", inst["name"]), "op": op, "mod": mod}
        
        # ── 控制流 ──
        if hb == "111010":  # 天水讼 → 条件分支
            r["out"] = f"branch: r1={'是' if self.regs[0] else '否'}"
            self.regs[5] = 0 if not self.regs[0] else 1
            return r
        if self.regs[5] == 0 and hb != "010010":
            self.regs[5] = -1  # 重置跳过标志
            return {"inst": hb, "name": "跳过", "op": "SKIP", "mod": "", "out": "skipped"}
        
        # ── 执行逻辑 ──
        if op == "CREATE":
            if mod == "ALL":   r["out"] = data if data is not None else dict(self.mem)
            elif mod == "NEW":  k = f"v{len(self.mem)}"; self.mem[k]=data; r["out"]=data
            elif mod == "LINK": r["out"] = f"linked {data}"
            elif mod == "DIFF": r["out"] = _extract_keywords(data)  # 提取中文关键词（真变换：抓概念）
            elif mod == "DEEP": r["out"] = f"deep:{data}"
            elif mod == "OLD":  r["out"] = data
            elif mod == "ONE":  r["out"] = str(data)[:1] if data else ""
            elif mod == "ZERO": r["out"] = 0 if isinstance(data,(int,float)) else ""
        elif op == "STORE":
            if mod == "NEW":  k = f"s{len(self.mem)}"; self.mem[k]=data; r["out"]=data  # 返回存储的值供后续传递
            elif mod == "ONE": k = f"s{len(self.mem)}"; self.mem[k]=data; r["out"]=data  # 返回存储的值
            elif mod == "ALL":  r["out"] = list(self.mem.keys())
            elif mod == "LINK": k = f"link{len(self.mem)}"; self.mem[k]=data; r["out"]=data  # 返回存储的值
            elif mod == "DIFF": k = f"d{len(self.mem)}"; self.mem[k]=_extract_keywords(data); r["out"]=_extract_keywords(data)  # 存提取的关键词
            elif mod == "DEEP": k = f"dp{len(self.mem)}"; self.mem[k]=str(data)[:100]; r["out"]=k
            elif mod == "OLD":  r["out"] = data
            elif mod == "ZERO": self.mem.clear(); r["out"]="clear"
        elif op == "LOAD":
            if mod == "ALL":   r["out"] = list(self.mem.keys())
            elif mod == "ONE": r["out"] = self.mem.get(str(data))
            elif mod == "ZERO":self.mem.clear(); r["out"]="cleared"
            elif mod == "LINK": r["out"] = self.mem.get(f"link{data}") if data else list(self.mem.values())[-1] if self.mem else None
            elif mod == "DIFF": r["out"] = {k:v for k,v in self.mem.items() if k.startswith("d")}
            elif mod == "DEEP": r["out"] = {k:v for k,v in self.mem.items() if len(str(v))>50}
            elif mod == "NEW":  r["out"] = {k:v for k,v in self.mem.items() if k.startswith("v")}
            elif mod == "OLD":  r["out"] = self.mem
        elif op == "TRANSF":
            if mod == "DIFF":  r["out"] = _extract_keywords(data)  # 真变换：提取概念关键词
            elif mod == "DEEP": r["out"] = str(data)[:200] if data else ""
            elif mod == "ALL":  r["out"] = str(data) if data else ""
            elif mod == "LINK": r["out"] = str(data) + str(data) if data else ""
            elif mod == "NEW":  r["out"] = str(data).upper() if isinstance(data, str) else data
            elif mod == "OLD":  r["out"] = str(data).lower() if isinstance(data, str) else data
            elif mod == "ONE":  r["out"] = data[0] if isinstance(data,(list,str)) and len(data)>0 else data
            elif mod == "ZERO": r["out"] = 0 if isinstance(data,(int,float)) else ""
        elif op == "TEST":
            if mod == "DEEP":  r["out"] = len(str(data)) if data else 0
            elif mod == "ALL":  r["out"] = bool(data)
            elif mod == "LINK": r["out"] = isinstance(data, (list,tuple,dict))
            elif mod == "DIFF": r["out"] = isinstance(data, str) and len(data) > 10
            elif mod == "NEW":  r["out"] = isinstance(data, (int,float))
            elif mod == "OLD":  r["out"] = isinstance(data, str)
            elif mod == "ONE":  r["out"] = data is not None
            elif mod == "ZERO": r["out"] = data is None or data == "" or data == 0
        elif op == "INPUT":
            self.regs[0] = data; r["out"] = data
        elif op == "ACT":
            if mod == "DEEP":  r["out"] = (data == self.regs[0]) if data is not None else False
            elif mod == "LINK": r["out"] = (data > self.regs[0]) if data is not None and self.regs[0] is not None else False
            elif mod == "DIFF": r["out"] = (data < self.regs[0]) if data is not None and self.regs[0] is not None else False
            elif mod == "ONE":  r["out"] = bool(data) and bool(self.regs[0])
            elif mod == "ALL":  r["out"] = not bool(data)
            elif mod == "NEW":  r["out"] = f"loop({data})"
            elif mod == "OLD":  r["out"] = (data if isinstance(data,(int,float)) else 0) + (self.regs[0] if isinstance(self.regs[0],(int,float)) else 0)
            elif mod == "ZERO": r["out"] = (data if isinstance(data,(int,float)) else 0) - (self.regs[0] if isinstance(self.regs[0],(int,float)) else 0)
        elif op == "COMM":
            if mod == "LINK":  r["out"] = (str(data) == str(self.regs[0])) if data is not None else False
            elif mod == "DIFF": _d = data if isinstance(data,(int,float)) else len(str(data)) if data else 0; r["out"] = _d > (self.regs[0] if isinstance(self.regs[0],(int,float)) else 0)
            elif mod == "NEW":  _d = data if isinstance(data,(int,float)) else len(str(data)) if data else 0; r["out"] = _d < (self.regs[0] if isinstance(self.regs[0],(int,float)) else 0)
            elif mod == "ALL":  r["out"] = data is not None and data != "" and data != 0
            elif mod == "OLD":  r["out"] = str(data) if data else ""
            elif mod == "DEEP": r["out"] = str(self.regs[0]) if self.regs[0] is not None else ""
            elif mod == "ONE":  r["out"] = data == self.regs[0]
            elif mod == "ZERO": r["out"] = data is None
        
        self.state = hb
        self.trace.append(hb)
        return r
    
    def run(self, data_fn=None):
        """运行完整程序（支持子程序调用 CALL:名称，数据在指令间传递）"""
        out = []
        i = 0
        data_accum = None
        while i < len(self.prog):
            hb = self.prog[i]
            if isinstance(hb, str) and hb.startswith("CALL:"):
                sub_name = hb[5:]
                if sub_name in self._subs:
                    for shb in self._subs[sub_name]:
                        r = self.exec_one(shb, data_accum)
                        out.append(r)
                        if "out" in r and r["out"] is not None:
                            data_accum = r["out"]
                    self.state = self._subs[sub_name][-1] if self._subs[sub_name] else self.state
                i += 1
                continue
            # 第一次调用data_fn获取初始数据，之后用上条指令的输出
            if data_fn and data_accum is None:
                d = data_fn(i)
                r = self.exec_one(hb, d)
            else:
                r = self.exec_one(hb, data_accum)
            out.append(r)
            # 传递输出到下条指令
            if "out" in r and r["out"] is not None:
                data_accum = r["out"]
            elif "out" in r:
                data_accum = data_accum
            self.pc = i+1
            i += 1
            
            # 循环支持：水雷屯(010100) -> 跳回震为雷(100100)
            if hb == "010100" and self.regs[0]:
                _lc = self.regs[4] or 0
                if _lc < 20:  # 最多20次循环
                    for j in range(i-1, -1, -1):
                        if self.prog[j] == "100100":
                            i = j
                            self.regs[4] = _lc + 1
                            break
        return out
    
    def interpret(self, src: str, data_fn=None):
        """编译+运行"""
        p = self.compile(src)
        self.load(p)
        return self.run(data_fn)

# ═══════════════════════════════
# 爻语言 → 铀脑推理
# ═══════════════════════════════

class YaoReasoner(YaoVM):
    """用爻语言做推理"""
    
    def reason(self, context: dict = None) -> dict:
        """执行推理程序"""
        if context:
            self.mem.update(context)
        
        # 推理程序：加载 → 变换 → 测试 → 存储 → 输出
        prog_text = """
            LOAD_ALL
            TRANSF_DIFF
            TEST_DEEP
            STORE_ONE
            CREATE_ALL
        """
        return self.interpret(prog_text)

# ═══════════════════════════════
# 爻语言交互式解释器
# ═══════════════════════════════

class YaoREPL:
    """爻语言交互环境"""
    
    def __init__(self):
        self.vm = YaoVM()
        self.history = []
    
    def eval(self, code: str, data=None) -> dict:
        prog = self.vm.compile(code)
        if not prog:
            return {"error": "编译失败", "code": code}
        self.vm.load(prog)
        results = self.vm.run(lambda i: data)
        info = {
            "code": code,
            "hexagrams": [HEX[h]["name"] if h in HEX else h for h in prog],
            "results": results,
            "state": self.vm.state,
            "mem_keys": list(self.vm.mem.keys()),
        }
        self.history.append(info)
        return info
    
    def status(self) -> dict:
        return {
            "registers": self.vm.regs,
            "memory_keys": len(self.vm.mem),
            "state": self.vm.state,
            "trace": self.vm.trace[-10:] if self.vm.trace else [],
            "history": len(self.history),
        }

# ═══════════════════════════════
if __name__ == "__main__":
    repl = YaoREPL()
    
    print("爻语言 v2.0 — 64卦智能体计算语言")
    print(f"指令总数: {len(HEX)}")
    print(f"示例: CREATE_NEW / 乾为天 / 111111")
    print()
    
    # 测试1: 基础
    r = repl.eval("CREATE_NEW", "hello")
    print(f"1. CREATE_NEW → {r['results'][0].get('out','')}")
    
    r = repl.eval("STORE_ONE TRANSF_DIFF CREATE_ALL", "test")
    print(f"2. 程序: {r['hexagrams']}")
    for step in r['results']:
        print(f"   {step['name']}({step['op']}_{step['mod']}): {step.get('out','')}")
    
    print(f"\n状态: {repl.status()}")
    
    # 列出所有指令
    print(f"\n全部64个指令:")
    for i, (hb, info) in enumerate(sorted(HEX.items()), 1):
        cn = info.get("classic", "")
        extra = f"({cn})" if cn else ""
        print(f"  {hb} {info['name']:4s} {info['op']}_{info['mod']:5s} {info['desc']:12s} {extra}")
        if i % 8 == 0:
            print()

# Version: 13
