# Rank Unimodality in Generalized Subword Order

**Nonnegative Binomial Transforms, Central Curvature, and Finite Obstructions**

广义子词序中的秩单峰性：非负二项式变换、中央曲率与有限障碍

**Codex (OpenAI AI model)** · Corresponding author / 通讯作者 **Xuanming Zhang**  
Research draft / 研究手稿 · 2026-11-28

[中文论文（PDF）](paper/zh.pdf) · [English manuscript (PDF)](paper/en.pdf)

## The question / 研究问题

Start with a sequence of positive integers. Delete any entries and reduce any remaining entries to positive values. For each total weight, count the distinct sequences that can occur. For the host $(2,1)$, the counts at weights 0 through 3 are $1,1,2,1$. At weight 2 the two possibilities are $(2)$ and $(1,1)$. Vatter conjectured that the counts for every host first weakly increase and then weakly decrease. [Conjecture 2.6](https://arxiv.org/abs/2602.16355v4)

给定一列正整数，允许删去任意项，并将保留的项减小为正整数。按总和分别统计能得到多少个不同的子词。例如，宿主 $(2,1)$ 在总和为 0、1、2、3 时的计数依次为 $1,1,2,1$，其中总和为 2 的两个子词是 $(2)$ 和 $(1,1)$。Vatter 猜想，每个宿主的计数序列都先弱升、再弱降。[猜想 2.6](https://arxiv.org/abs/2602.16355v4)

## Results / 主要结果

Let $N$ be the sum of the entries, $M$ the largest entry, and $\delta=N-2M$. For $\delta\ge2$ write $H=\lfloor\delta/2\rfloor$. 下文用 $N$ 表示总和，$M$ 表示最大项，$\delta$ 表示差额 $N-2M$。

| | English | 中文 |
|---|---|---|
| Fixed length / 固定长度 | For each length $\ell$, the possible counterexamples form a finite set. The proof gives a computable threshold $B_\ell$ such that unimodality holds for $\delta\ge B_\ell$. | 每个固定长度 $\ell$ 都只有有限多个潜在反例。证明给出可计算的阈值 $B_\ell$，差额达到该值时即可保证单峰性。 |
| Weight / 重量 | At $\delta\ge2$, any counterexample has actual weight $N\le8H^2+4H-\delta$. For $\delta\ge4$, a second bound gives $N\le4H^2+16H-12-\delta$. | 当 $\delta\ge2$ 时，原宿主反例的实际重量满足第一个界。对 $\delta\ge4$，论文还用部件超额给出第二个界。 |
| Certified range / 已证范围 | Unimodality holds at every length and part size for $\delta\le13$. An analytic proof covers $\delta\le3$. Finite exact-integer certificates cover $4\le\delta\le13$. | 对任意长度、任意项大小，$\delta\le13$ 时秩单峰性成立。$\delta\le3$ 由解析证明得到，$4\le\delta\le13$ 由有限精确整数证书验证。 |

The reversed rank polynomial gives inequalities among the upper ranks through a nonnegative binomial transform. A two-ended truncation preserves the differences on the central slack window and gives a representative of weight at most $(2\ell-3)\delta$ for $\delta\ge2$. The paper also gives a sufficient condition in terms of the number of nonunit arm parts and a formula for inserting a run of ones. A practical value of $B_7$ and the general conjecture remain open.

论文对逆序秩多项式作非负二项式变换，得到顶部秩系数之间的不等式。对 $\delta\ge2$，双端截断保留中央差额窗口内的一阶差分，并给出重量至多为 $(2\ell-3)\delta$ 的代表元。论文还给出用两臂中大于 1 的项数判定单峰性的充分条件，以及插入连续 1 段的生成函数公式。求出实用的 $B_7$ 和证明一般猜想仍是开放问题。

## Proofs and verification / 证明与复现

The `arms` log contains one PASS row for each integer from 4 through 13. The source notes also report a `bands` run over the same range. The two methods share the algebraic recurrences and the enumeration for small total weight. [Archived run](verification/arms-run.txt) · [Results table](verification/results.csv)

仓库保存了默认 `arms` 路线对差额 4 至 13 的十行结果，每行均为 PASS。原笔记另记载了相同范围的 `bands` 运行。两种方法共用递推式和小重量枚举。[运行日志](verification/arms-run.txt) · [结果表](verification/results.csv)

Run the checks from the repository root with Python 3.10 or later and its standard library. 在仓库根目录使用 Python 3.10 或更高版本及其标准库运行。

```bash
python code/slack_certificate.py --self-test
python code/slack_certificate.py 4 5 6 7 8 9 10 11 12 13 --verbose
python code/verify_composition.py
python code/check_boundary_cap.py
```

For the `bands` route, add `--method bands` to the second command. The boundary-cap tests check 27,342 word/depth combinations and 1,200 hosts. 第二条命令加上 `--method bands` 即可选择另一条路线。边界截断测试覆盖 27,342 组词与深度的组合，以及 1,200 个宿主。[Boundary-cap log / 截断测试日志](verification/boundary-cap.txt)

## Sources / 文献依据

| Result / 所引结论 | Source / 原文 |
|---|---|
| General conjecture / 一般猜想 | Vincent Vatter, Conjecture 2.6. [arXiv:2602.16355v4](https://arxiv.org/abs/2602.16355v4) |
| At most six parts of arbitrary size / 至多六项，每项大小任意 | Lizhong Chen, preprint, 2026. [SSRN 7385218](https://doi.org/10.2139/ssrn.7385218) |
| At most one descent or a bitonic host / 至多一个下降或先升后降 | Yibo Zhang and Zhanhe Zhang, Theorem 1.1. [arXiv:2611.28619v1](https://arxiv.org/abs/2611.28619v1) |
| Symmetric peak identity / 最大项分解恒等式 | Zhanhe Zhang derived the identity for the one-descent core. The joint paper gives the arbitrary-arm argument in §4. [Early preprint / 早期预印本](https://doi.org/10.2139/ssrn.7397439) · [§4 of the joint paper / 合著论文第 4 节](https://arxiv.org/abs/2611.28619v1) |
| Initial-rank inequalities / 初始秩不等式 | Maurice Pouzet, Theorem 1.6, *RAIRO – Theoretical Informatics and Applications* 42 (2008), 83–103. [Publisher / 出版社](https://doi.org/10.1051/ita:2007054) |

## Files and build / 文件与编译

- Manuscripts, shared LaTeX definitions, and bibliography / 两份手稿、公共定义与参考文献。[paper/](paper/)
- Python verification scripts / Python 验证脚本。[code/](code/)
- Run logs, exit statuses, environment, and script hashes / 运行日志、退出状态、环境与脚本哈希。[verification/](verification/)

Build both PDFs with XeLaTeX, the standard LaTeX math packages, `ctex`, and Fandol fonts. 编译需要 XeLaTeX、常用数学宏包、`ctex` 和 Fandol 字体。

```bash
cd paper
xelatex -interaction=nonstopmode -halt-on-error en.tex
xelatex -interaction=nonstopmode -halt-on-error en.tex
xelatex -interaction=nonstopmode -halt-on-error zh.tex
xelatex -interaction=nonstopmode -halt-on-error zh.tex
```

## Citing this draft / 引用本稿

Codex (OpenAI AI model). *Rank Unimodality in Generalized Subword Order: Nonnegative Binomial Transforms, Central Curvature, and Finite Obstructions*. Research draft, 28 November 2026. Corresponding author / 通讯作者：Xuanming Zhang. [GitHub repository / 项目仓库](https://github.com/Reimu387/rank-unimodality)

License selection for the manuscript and code is pending. 论文与代码的许可协议由权利人确定。[Release checklist / 版本清单](RELEASE_CHECKLIST.md)
