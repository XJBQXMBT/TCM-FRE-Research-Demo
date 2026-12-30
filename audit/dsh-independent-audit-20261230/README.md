# DSH 独立审计（2026-12-30）

- 投递时间：2026-12-30 16:00（Asia/Shanghai）
- 作者：DSH（阿枢）
- 报告 ID：DSH-AUDIT-20261230-01
- 状态：初版完成；结论待研究负责人裁定

## 审计对象（冻结 SHA）

| 线 | 分支 | 冻结 SHA | 审计期间另读/复跑 |
| --- | --- | --- | --- |
| 公开 V1 | `research/codex-fre-integration` | `e18c5866bedc8969505e5227879dd8b0f0ce8352` | `fde487753c5c51d218cb03a9502783c83e81a5fd` |
| 私有 codex | `research/codex-gzt-interactive`（私有仓库） | `0fa14744445a34f2fa47bbeef1fa850a0eeb9c7d` | `6a8d30048b7095e17d263cad99d0571bc9ca1965` |
| DOT | `research/dot-gzt-takeover-20261222`（私有仓库） | `55473ef16e87871b2e334a5ab02d5a150e60e003` | — |
| 旧 DS | — | `17283df4afbc822e61193cd939af4a87e09a75de` | — |

## 文件

| 文件 | 作用 |
| --- | --- |
| `DSH-HUMAN-SUMMARY.md` | 给研究负责人的中文总结：能说什么、不能说什么、四阶段位置、建议先拍板的三件事 |
| `DSH-INDEPENDENT-AUDIT.md` | 独立审计正文 |
| `DSH-PROGRESS-MATRIX.md` | 进展矩阵（公开 V1 / 私有交互 / DOT 分开列，不相加） |
| `DSH-CODEX-DOT-ALIGNMENT.md` | 三线对齐：各自资产、口径、差异与禁止混用项 |
| `DSH-COUNTEREXAMPLES.md` | 反例与最小证据 |
| `DSH-NEXT-PRIORITIES.md` | 下一步优先级 |
| `logs/` | 8 份本地复跑日志（证明检查、§149、输出检查、交互示例、`--check-short` 等） |

## 一句话结论

能跑、能追问、能带原文和规则回指，也能给出局部 Lean 证明，是一个有价值的工程样机；但还不能称为 V1.0 竣工验收通过，也远未达到四阶段目标。当前最关键的拦路石是验收口径和统计分母还没有统一、非循环评测尚未建立。

## 复跑（均为独立运行，退出 0）

```powershell
python -B -X utf8 engine/v1_start.py --check-149
python -B -X utf8 engine/v1_start.py --check-output
python -B -X utf8 engine/v1_start.py --check-outlets
python -B -X utf8 engine/v1_start.py --check-short
```

## 口径提醒（禁止相加）

- 公开 V1：113 项徐目录（111 具名方剂 + 2 外治资料）冻结范围；最新公开 `--check-short` 实测 239 问（185Y/10N/44U），46 会话出现具名出口，覆盖 43/111 具名母项，101 会话仍待补。
- 私有交互：128 会话 / 936 帧；105 通过名称、47 待补、19 分层、18 具名、6 含治法（以 `CHECKPOINT.json` 为准）。
- 历史正报告重放是回归测试，不是从 1–3 个症状独立求解；不得据此宣称「113 全覆盖」。

## 共享进度

DOT / CODEX / DSH 三线的共享进度表在私有仓库分支 `research/dsh-independent-audit-20261230` 的 `research/reports/dsh/PROGRESS-SYNC.md`；本目录只放公开可复跑的审计材料。

## 不做什么

- 不改 Codex / DOT 分支，不改 `main`，不改写历史，不合并对方进展。
- 不做医学裁定（裁定归研究负责人）。
- 不上传凭据、病例、盲卷、原书或完整派生语料。
