# Rank Unimodality in Generalized Subword Order

**Nonnegative Binomial Transforms, Central Curvature, and Finite Obstructions**

广义子词序中的秩单峰性：非负二项式变换、中央曲率与有限障碍

**Codex (OpenAI AI model)** · Corresponding author / 通讯作者 **Xuanming Zhang**

[English manuscript (PDF)](paper/en.pdf) · [中文论文（PDF）](paper/zh.pdf)

Research draft / 研究手稿 · 2026-11-28

For a word of positive integers, count the distinct subwords of each total weight that can be formed by deleting entries and decreasing the remaining entries. Do these counts first increase and then decrease, allowing ties? For the word (2, 1), the counts by weight are 1, 1, 2, 1. The paper proves that at each fixed length there are only finitely many possible counterexamples. It also establishes unimodality whenever the total weight minus twice the largest entry is at most 13. The general conjecture remains open.

给定一列正整数，允许删去一些项，并将保留的项减小为正整数。按总和从小到大，分别数出每个总和对应多少个不同的子词。这些数是否总是先不减、再不增？例如，对 (2, 1)，总和为 0、1、2、3 的子词数依次为 1、1、2、1。论文证明，每个固定长度都至多有有限多个潜在反例。当总和减去最大项的两倍不超过 13 时，单峰性成立。一般情形仍是开放问题。

## Main analytic results / 主要解析结论

For a composition `w`, let `N` be its weight, `M` its maximum part, `delta = N - 2*M`, and `H = floor(delta/2)` when `delta >= 2`.

- At every fixed length, there are only finitely many potential nonunimodal hosts. An effective (not yet practical) slack threshold exists.
- A nonunimodal host must have actual weight `N <= 8*H^2 + 4*H - delta <= 2*delta^2 + delta`.
- A nonnegative binomial transform of the reversed rank polynomial yields upper-rank inequalities and unimodality when the number of nonunit arm parts is sufficiently large.
- A one-sided upper-rank criterion propagates through maximum-part decompositions; a run-insertion generating function supplies another infinite family.
- The consolidation includes a proved two-ended truncation lemma, a linear representative-weight bound `(2*ell-3)*delta`, and an excess-based refinement `N <= 4*H^2 + 16*H - 12 - delta` for possible counterexamples with `delta >= 4`.

以上结论不依赖穷举的 PASS 结果。两份论文明确区分原笔记的解析证明、合并时增加的初等推论及计算辅助证书。固定长度有限反例并不意味着已经排除全部反例；目前没有计算出实用的 `B_7`。

## Computer-assisted results / 计算辅助结论

The supplied exact-integer certificate covers **all hosts with `delta <= 13`**, regardless of length or part size. The range `delta <= 3` is analytic; the range `4..13` uses finite certificates. The general conjecture remains open. The default `arms` route was rerun for every slack from 4 through 13 during consolidation; all rows passed. The alternative `bands` route was reported in the original note but was not fully rerun here. The scripts share algebraic recurrences and the small-total branch.

## Repository layout / 文件结构

```text
paper/
  en.tex, en.pdf     English manuscript and compiled PDF
  zh.tex, zh.pdf     Chinese manuscript and compiled PDF
  common.tex         Shared LaTeX macros and layout
code/
  slack_certificate.py   Original exact certificates, unchanged
  verify_composition.py  Original verification script, unchanged
  check_boundary_cap.py  Supplementary check for the new cap lemma
verification/
  self-test.txt          Output of the supplied certificate self-test
  arms-run.txt           Complete default-route run, delta 4..13
  original-checks.txt    Output of the original verification script
  boundary-cap.txt       Supplementary cap tests
  results.csv            Default-route results transcribed from the run log
  *.exit                 Exit status of each completed command (0 = success)
  environment.txt        Runtime information and source-file hashes
RELEASE_CHECKLIST.md      Required editorial and licensing decisions
```

## Reproduce / 复现

Python 3.10 or later; no third-party packages required. From the repository root:

```bash
python code/slack_certificate.py --self-test
python code/slack_certificate.py 4 5 6 7 8 9 10 11 12 13 --verbose
python code/verify_composition.py
python code/check_boundary_cap.py
```

Alternative route (may require substantially more time and memory):

```bash
python code/slack_certificate.py 4 5 6 7 8 9 10 11 12 13 --method bands --verbose
```

The original self-test compares the grammar to a direct first-letter/leftmost-position oracle. The supplementary cap test checks 27,342 word/depth combinations and 1,200 feasible hosts; these tests are not a substitute for the proof and do not extend the certified slack range.

## Build both manuscripts / 编译论文

Install a recent TeX Live distribution with XeLaTeX, the standard LaTeX math packages, `ctex`, and Fandol fonts. Fonts are provided by the TeX distribution, not bundled with this repository.

```bash
cd paper
xelatex -interaction=nonstopmode -halt-on-error en.tex
xelatex -interaction=nonstopmode -halt-on-error en.tex
xelatex -interaction=nonstopmode -halt-on-error zh.tex
xelatex -interaction=nonstopmode -halt-on-error zh.tex
```

## Citation and license / 引用与许可

Full bibliographic records for Vatter, Chen, Zhang–Zhang, and Pouzet are pending. Licenses for the code and manuscript have yet to be selected.

本稿中 Vatter、Chen、Zhang–Zhang 和 Pouzet 的书目信息仍待补全。论文与代码的许可协议尚待确定。

Please see [RELEASE_CHECKLIST.md](RELEASE_CHECKLIST.md) for the remaining publication steps.
