# 统一表型与问答回放交接

公开库 research/codex-fre-integration 的已验证版本为 [5a81ec24a5fd87f6816a3203359462c047448e5c](https://github.com/XJBQXMBT/TCM-FRE-Research-Demo/commit/5a81ec24a5fd87f6816a3203359462c047448e5c)。核验 [Ubuntu 24.04 运行日志](https://github.com/XJBQXMBT/TCM-FRE-Research-Demo/actions/runs/52904854988/job/163788101284)。Python 3.12.3、Lean 4.24.0，22 条命令各退出 0，含 12 项局部证明检查。此记录仅指上述提交。

## 接手步骤

在公开库该提交的独立检出目录执行。人工操作见同目录 GUIDED.md。私库将 engine 换成 xu_graph。

```sh
python -B -X utf8 engine/v1_start.py --check-clock
python -B -X utf8 engine/v1_start.py --check-transfer
python -B -X utf8 engine/v1_start.py --guided 项背强 久利
```

## 如何判读结果

- 128 个合成会话含 114 组时钟。脚本按已有答案顺序录表，调用统一问答入口。仅复用本轮 Lean 重算、输入完全相同的帧。46 个不同声明式输入包批量签发后逐份核验。求解器不接收目标方。
- 旧对照为 73 结束、54 有待问、1 读法分歧。新入口仅在内核能提出单一澄清问题时允许补证。第149条在同次下法与复核明确不硬后继续。未记、错下法、错复核不放行。真实冲突仍停止。
- 74 个会话无待答，54 个会话因未记停止。后者 44 次简答、94 次表单未记，按会话累计 138 个键、147 个限定组、156 条来源关联。不要为提高完成数默认填否定。
- 共 134 行文献定位与冻结回放相符，其中 56 行来自仍有待答的会话。113 个母项含 111 具名和 2 外治。不能将 74/128 当成方剂覆盖率或正确率。
- 以上未验证自由文本抽取、无提示自动选问最优性、真实患者或疗效。未授权词义保留独立键。下一步核对待补范围的跨事件复用边界及已审映射依据，保留同名异域的独立事实。
