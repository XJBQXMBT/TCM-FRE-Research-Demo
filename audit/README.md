# 审计边界：Lean 定理、运行代码、实验回执

这页对应一期合成工程原型。下列 Lean 文件从已发布的冻结 ZIP 直接展开，字节与原包一致。不能把测试过的 Python 入口约束写成已形式化证明；也不能把三路冷验当作 113 项新版逐问实跑。

| 命题或约束 | 可审查位置 | 能说明什么／不能说明什么 |
|---|---|---|
| 对缺证取否定，结果仍为未知 | [FTIRCore.lean §55–56](lean/FTIRCore.lean#L55-L56)，`missingNotNegative`、`noRuleFactFromMissing` | Lean 定理。结论针对形式逻辑中的 `U`，不验证文本抽取是否应该把某条输入编码成 `U`。 |
| 检查槽下标及合法求值 | [MC01Evidence.lean §57–71](lean/MC01Evidence.lean#L57-L71)，`badIndexRejected`、`validEvaluationPreserved` | Lean 定理。给定前提下保留原求值，或拒绝非法槽位，不是临床推理正确性定理。 |
| 原生槽投影的四态呈现 | [MC01Evidence.lean §32–41](lean/MC01Evidence.lean#L32-L41)；[KernelPilot.lean §208–218](lean/KernelPilot.lean#L208-L218) | Lean 中执行的定义和分支：正负都空为 U；正负并存先报告冲突 C。C 是冲突分支，不是 `FTIR.Truth` 的第四个构造子。 |
| 未知、否定不发方名；处置不当方名 | [KernelPilot.lean §230–236](lean/KernelPilot.lean#L230-L236)，`noCandidateUnderUnknown`、`noCandidateUnderNegative`、`methodNotFormula` | Lean 定理，限定于 `candidate?` 的输入和输出。不等于整个界面、全部推理路径或医学结论已获证明。 |
| 原生包字段筛选与规则合取 | [KernelPilot.lean 的 `fitsScope`](lean/KernelPilot.lean#L126)；[MC01Rule.lean §43–46](lean/MC01Rule.lean#L43-L46) | Lean 程序按声明的角色、作用域、时间及可见截止筛选包，求前提和条件的合取。它不知道外部证件真假、会话句柄是否被正确使用。 |
| 问号新鲜度、同键异域、特定同评共问 | [交互入口](../interactive/scoped_walk.py)、[§104/379 共问](../interactive/share104.py) | Python 运行时守卫和回归测试，不是 Lean 定理。特别是“复查时点必须精确相等、实见且不靠事件引用”，不能仅从原生过滤里的 `≤` 推出。 |
| 停因文字、原文选择、临床应用 | [停因映射](../interactive/reasons.py)、[一期范围](../release-v1.md) | 解释文字由程序把有限种原生回执映射出来。古文读法、证件可信度、所有停止解释的完备性和临床效用均未被证明。 |

## 公开复验
- [独立双源 Lean 试点](../review/README.md) 使用 Lean 4.24.0 冷编译同一规则内核，并核对同名出口不混证。
- [§104/379 反例脚本](probe104.py) 自带最小合成前缀，不读私有会话。运行 `python -B -X utf8 audit/probe104.py frozen-xu113.zip --lean /absolute/path/to/lean`。从固定的四条已提供证据直接到达一个真实原生问答帧；随后用交互入口实际的 `admit` 函数检验错引用、非直见与超截点都拒绝，不提交时两路均为 U。它不模拟三个独立 CLI 进程，也不声称实测了 CLI 的退出码。
- [44 条准入拒绝台账](admission-44.json) 只记录冻结合成轨迹中每组的首次拦截原因，不含原答件。它说明**在哪里被拦**，不自动认定每条是预设负例还是误拒，也不是失败率或临床错误率。
- 三组冷启动是**同一条命令里的三个样例**，回执在 [scope-receipt.json](../scope-receipt.json) 的 `cold.cases`。
