# 从表现进入文献回放

在已按仓库说明完成环境配置的根目录运行。需 Python 3.10+、Lean 4.24.0。公开库用 engine，私库把下列 engine 换成 xu_graph。只用合成记录，不输入个人信息。

```sh
python -B -X utf8 engine/v1_start.py --guided 项背强 久利
```

两个词只用来召回问题。第一问是本次评估是否有独立太阳病语境记录，回答「未记」。下面两次选 1，核对屏幕上的问题键后逐项输入。「留空」表示直接回车。

|输入顺序|earlier_diarrhea_same_course|currently_persistent_longstanding_diarrhea|
|---|---|---|
|状态|Y|Y|
|记录编号|first|second|
|评估|留空|@|
|事实时点|90|100|
|可用时点|90|100|
|引用|event-a|event-a|
|限定|留空|longstanding_and_currently_present|
|确认|OK|OK|

两个整数是本次合成时间轴上的位置。较早记录和当前持续记录引用同一事件。输入 / 可取消。遇到问题键不同请停止，不要照抄序号。

结果中 audit 有三步，第一步没有生成记录。stop 为 unrecorded，未决语境仍然保留。literature 只有 XU113-108，历史适配路径指向第338条乌梅丸，定位在 Song-frozen 第339行 C3。formal 为 false，receipts 为空。文献定位不能当成处方、临床验证或正式签发。

把第二条引用改成 event-b 时，不应沿用上一次的文献结果。当前持续仍需查明。同一会话不会用一个未记答案否定其他支路。用下列命令复核合成对照，自动测试无需手输。

```sh
python -B -X utf8 engine/v1_start.py --check-guided
```

## 已有合成记录

简答仅用于本次即时观察。已有记录需要保留编号或可用时点时，在简答提示输入 /form，从当前待补事实中选择，逐项录入。录入后恢复自动追问。仅人工控制台有此功能，输入方不能选择规则或证明结果。当前默认时点与截止均为 100，不能借此变更评估时钟。超出截止的记录不写入。不要把迟到记录改填为即时简答。

若时钟不同，启动时由核查方指定，例如 `python -B -X utf8 engine/v1_start.py --guided --frame 3157 3184 项背强`。两数依次为评估和可用截止。用 /form 输入事实时点 3157，可用时点 3184 能保留，3185 拒收。此选项不改变合成病例、病程或评估标识。运行 --check-clock 核对边界。
