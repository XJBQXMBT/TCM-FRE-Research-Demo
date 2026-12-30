# 统一入口研究快照

本分支新增 engine，原有演示与覆盖统计保持原口径。参见[四阶段计划](../FRE_ROADMAP.md)。使用 Python 3.10+、Lean 4.24.0 Release，lean 放入 PATH 或指定 TCM_LEAN 绝对路径。从本仓库根运行，不需要私库或桌面数据。

```sh
python -B -X utf8 engine/v1_start.py --proofs
python -B -X utf8 engine/v1_start.py --check-output
python -B -X utf8 engine/v1_start.py 头痛
```

交互输入 J 看假设，Q 退出。仅使用合成事实。启动时校验仓库已有 frozen-xu113.zip，再临时解包。上游基线 1c35d927b554b13b05addcdb357a42e0dfd7bd2d，启动器改读本仓冻结包，去除开发机路径。历史轨迹浏览和内部全量验收数据不包含在本快照中。

Windows 同机实跑前两条退出 0，12/12 局部证明，§100 许可、§13 指向、Y/N 预览及两项限定通过。非异机验收。研究候选不是临床处方。第149条已允许单一分歧时继续提交鉴别事实，旧统计仍待统一复核。
