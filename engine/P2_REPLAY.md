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

## 二期公开复核基线 P2-117

[公开提交 0d642e5](https://github.com/XJBQXMBT/TCM-FRE-Research-Demo/commit/0d642e5a29c1003bb97b1f30ddcbd16d0ec54e8c) 与 [Ubuntu 作业](https://github.com/XJBQXMBT/TCM-FRE-Research-Demo/actions/runs/53075778263/job/164353702264) 已核对，22 项命令退出 0。原有 304 步简答覆盖 124 键。按诊未记后继续追问的独立对照补到 125 键。两者合计只比较出现过的简答键，不把 478 键全部当成二元问句。详见 [接手说明](GUIDED.md)。

复用范围限受控答词和已核对的同范围观察。未获授权的医学同义关系保持隔离。详见 [复用边界](P2_SCOPE.md) 和 [待问分账](P2_PENDING.md)。词位、程度、部位或事件缺独立依据时不得从键名推断。下一步检查逐键范围与来源家族绑定，防止总数不变的错换。
