# ☰ YaoLang · 爻语言

[![License: YaoLang v1.0](https://img.shields.io/badge/license-YaoLang%20v1.0-E8B45A)](#-使用规则--license)
[![Python 3.9+](https://img.shields.io/badge/python-3.9%2B-35C4A0)](https://www.python.org)
[![Dependencies: none](https://img.shields.io/badge/dependencies-none-5A6B8A)](.)
[![Instructions: 64](https://img.shields.io/badge/instructions-64-E8B45A)](docs/INSTRUCTIONS.md)

![YaoLang banner](docs/banner.png)

> **64 hexagrams. 64 instructions. One hexagram is one line of code.**
>
> 一本《易经》就是一本指令手册 —— 六位卦象即一条指令，上卦管「做什么」，下卦管「怎么做」。

**YaoLang（爻语言）** is an original esoteric programming language built on the
64 hexagrams of the I Ching. Every hexagram is an opcode: the upper trigram is
the **operation**, the lower trigram is the **modifier**, and a program is a
sequence of hexagrams. It ships with a Python virtual machine, a transpiler, a
command-line tool and a small standard library — zero dependencies.

**原创设计 · Original design by [YOUOOE](https://github.com/YOUOOE).**

---

## 📖 Table of contents

- [为什么有趣](#-为什么有趣)
- [Quick start](#-quick-start)
- [语言结构](#-语言结构)
- [命令](#-命令)
- [标准库](#-标准库)
- [示例](#-示例)
- [仓库结构](#-仓库结构)
- [运行测试](#-运行测试)
- [使用规则 · License](#-使用规则--license)
- [FAQ](#-faq)

---

## 💡 为什么有趣

大多数 esoteric language 只是个玩笑。YaoLang 不是 —— 它的 64 条指令是**完整可用**的
8 × 8 组合矩阵，而且它的编码方式让「程序」和「卦象」可以一一对应地读写：

| 层 | 含义 |
|---|---|
| 上卦（前 3 位） | **操作** —— 做什么 |
| 下卦（后 3 位） | **修饰** —— 怎么做 |
| 6 位 | 一个卦 = 一条指令 |
| 卦象序列 | 一段程序 |

- `111111` = 乾为天 = `CREATE_ALL`
- `001001` = 艮为山 = `STORE_ONE`
- `101101` = 离为火 = `TRANSF_DIFF`

![64 hexagram map](docs/hexagram-map.png)

完整 64 条对照表 → [`docs/INSTRUCTIONS.md`](docs/INSTRUCTIONS.md)

---

## 🚀 Quick start

```bash
git clone https://github.com/YOUOOE/yao-lang.git
cd yao-lang

# 1) 看 64 条指令
python3 yao_cli.py list

# 2) 跑一段程序（中文卦名 / 英文指令名 都可以）
python3 yao_cli.py run "艮艮 离离 乾乾" --data hello
python3 yao_cli.py run "STORE_ONE TRANSF_DIFF CREATE_ALL" --data hello

# 3) 编译成独立 Python 文件
python3 yao_cli.py compile "INPUT_ALL TRANSF_DIFF CREATE_ALL" -o out.py
python3 out.py

# 4) 内置演示
python3 yao2.py
```

![terminal demo](docs/terminal.png)

**环境要求**：Python 3.9+，无第三方依赖。

也可在代码里直接用：

```python
from yao2 import YaoREPL

repl = YaoREPL()
out = repl.eval("艮艮 离离 乾乾", "hello")
print(out["results"][-1]["out"])      # → hello
```

---

## 🧩 语言结构

### 指令编码

每条指令由 6 个二进制位组成，高 3 位是操作，低 3 位是修饰：

| 操作 `op` | 含义 | 修饰 `mod` | 含义 |
|---|---|---|---|
| `CREATE` | 创建 / 输出 | `ALL` | 全量 |
| `COMM` | 通信 / 连接 | `LINK` | 连接 |
| `TRANSF` | 变换 | `DIFF` | 变化 |
| `ACT` | 行动 / 触发 | `NEW` | 新建 |
| `INPUT` | 接收输入 | `OLD` | 已有 |
| `TEST` | 测试 / 条件 | `DEEP` | 深度 |
| `STORE` | 存储 | `ONE` | 单个 |
| `LOAD` | 加载 | `ZERO` | 归零 |

### 三种写法

一段程序可以写成：

1. **卦名**：`艮艮 离离 乾乾`
2. **英文指令名**：`STORE_ONE TRANSF_DIFF CREATE_ALL`
3. **二进制**：`001001 101101 111111`

三种写法在虚拟机里等价。

### 执行模型

- 虚拟机有 6 个寄存器 `regs[0..5]`、一个记忆字典 `mem`、一个数据通道 `data`
- 每条指令读 `data`、产生新的 `data`，并记录 `trace`
- `YaoREPL.eval()` 返回每一步的 `inst / name / op / mod / out`

---

## ⌨️ 命令

| 命令 | 作用 |
|---|---|
| `python3 yao_cli.py list` | 列出 64 条指令 |
| `python3 yao_cli.py run "<程序>" --data <输入>` | 运行一段爻语言程序，输出每步结果 |
| `python3 yao_cli.py compile "<程序>" -o out.py` | 把程序编译成独立 Python 文件 |
| `python3 yao2.py` | 运行内置演示并打印 64 条指令 |
| `python3 tools/make_assets.py` | 重新生成仓库里的图片物料 |

---

## 📚 标准库

虚拟机内置一组以「分类.动作」命名的原语，可直接在程序里调用：

| 分类 | 原语 |
|---|---|
| 数学 | `数学.平均` `数学.最大值` `数学.最小值` `数学.绝对值` `数学.取整` `数学.乘方` |
| 文件 | `文件.读取` `文件.写入` `文件.列表` `文件.是否存在` `文件.大小` |
| 系统 | `系统.信息` `系统.环境变量` `系统.进程ID` |
| 记忆 | `记忆.存储` `记忆.检索` `记忆.统计` （落盘 `~/.yaolang/memory.jsonl`） |
| 网络 | `网络.获取` `网络.检查` |

> 网络与文件类原语会真实执行 —— 运行陌生程序前请先读代码。

---

## 🧪 示例

| 文件 | 说明 |
|---|---|
| [`examples/hello.yao`](examples/hello.yao) | 最简程序：拿输入 → 变换 → 输出 |
| [`examples/pipeline.yao`](examples/pipeline.yao) | 用英文指令名写的流水线 |

```bash
python3 yao_cli.py run "艮艮 离离 乾乾" --data hello
```

---

## 📁 仓库结构

```
yao-lang/
├── yao2.py              # 虚拟机：64 指令表 + YaoVM + YaoREPL + 标准库
├── yao_compiler.py      # 转译器：卦象序列 → 独立 Python 文件
├── yao_cli.py           # 命令行：list / run / compile
├── spec/
│   └── yao-spec-v3.md   # 语言规范 v3（中文）
├── examples/            # 示例程序
├── tests/               # unittest 冒烟测试
├── tools/make_assets.py # 文档图片生成脚本
├── docs/                # 图片 + 64 指令完整表
├── LICENSE              # YaoLang License v1.0
└── README.md
```

---

## ✅ 运行测试

```bash
python3 -m unittest discover tests -v
```

---

## 📜 使用规则 · License

**YaoLang（爻语言）是原创作品，原创设计者：YOUOOE。**
它不是 MIT —— 你可以自由使用，但**必须说清楚它从哪里来**。

### 你可以 ✅

- 学习、阅读、复制、修改这份代码
- 把它用在自己的项目里，**包括商业用途**
- 再发布、分发，或基于它做衍生作品

### 你必须 ✅

- 保留署名：**`YaoLang (爻语言) — original design by YOUOOE`**（源码与文档里都要有）
- 保留 `LICENSE` 文件原文
- 改过就要注明：说明你的版本是修改版、源自 YaoLang

### 你不可以 ❌

- 把爻语言的**指令集、卦象编码方式、语言设计**说成自己的原创
- 删掉或改掉作者署名
- 把 `YaoLang` / `爻语言` 这个名字用在与本项目无关的东西上

完整法律文本见 [`LICENSE`](LICENSE)。使用即表示同意以上条款。

---

## ❓ FAQ

**Q：这是玩笑项目吗？**
A：不是。64 条指令是完整的 8×8 组合矩阵，虚拟机能真实执行，编译器能产出独立可运行的 Python 文件。

**Q：我需要懂《易经》吗？**
A：不需要。你只要记住 8 种操作 × 8 种修饰，或者直接用 `python3 yao_cli.py list` 查表。

**Q：可以拿去做商业产品吗？**
A：可以，遵守上面的署名规则就行。

**Q：怎么贡献 / 反馈？**
A：直接开 Issue 或 PR。改之前请先读一遍 `spec/yao-spec-v3.md`。

**Q：状态如何？**
A：实验性研究语言。虚拟机覆盖完整 64 条指令；编译器覆盖核心指令集；接口可能变化。

---

<p align="center">
  <img src="docs/poster.png" width="480" alt="YaoLang poster">
</p>

<p align="center"><sub>YaoLang (爻语言) — original design by YOUOOE · © 2026</sub></p>
