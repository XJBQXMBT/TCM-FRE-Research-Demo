# TCM-FRE：可复现的合成文献推理原型

**[一期 v1 工程快照与验收结果](release-v1.md)**：15 项有具名实跑；另外 98 项有静态可提交样本。113 项都有冻结合成回放；新版入口没有目录项的全部已知样本都被拦住。

[独立评审包：同核 Lean 试点、七组复验与错评估反例](review/README.md)

[公开审计：Lean 定理与入口守卫的边界、最小反例、44 条拒收台账](audit/README.md)

这是一个研究演示：给定结构化合成观察，系统能指出下一项缺证、解释为何停止，并回指固定条文。Lean 校验写入规则的约束及反例，不自动证明古文解释唯一，不是临床诊断或荐方工具。

- [黑白单根推理树及定位](black-white-tree.zip)：下载后解压，打开 `view/tree-locator.svg`，从两条完整路径看追问与停止。
- [113 项进度矩阵](coverage.md)：目录覆盖、冻结合成回放、实际逐问分别统计。
- [冻结合成底座](frozen-xu113.zip) 和 [冷启动脚本](cold-launcher.zip)：不用原工作目录、现代白话解全文、病例或私库权限。
- [错证回执](scope-receipt.json) 和 [一期封版标准](release-gate.md)。

## 从空目录试跑

需要 Python 3.10+ 和 Lean 4.24.0。下载两个 ZIP，把 `cold-launcher.zip` 解压到一个空目录；`frozen-xu113.zip` 原样放在旁边。

```
python -B -X utf8 launch.py frozen-xu113.zip --lean /absolute/path/to/lean --smoke
```

在 Windows 上将 Lean 路径换成 `lean.exe` 的绝对路径。冷启动演示验证空证件先追问、达到文献条件具名、明确反向停止和旧路径；不是用最新入口逐问跑完 113 项。公开快照不带私有工作仓的提交历史。仅发布已筛选的研究材料，现代白话解 OCR、来源待核的原始资料和潜在私人成分不包含在内。
