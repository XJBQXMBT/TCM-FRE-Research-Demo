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

## 缺证时如何读输出

当 stop 为 unrecorded，pending 中每项给出问题、条件键、评估范围 assessment_frame、限定 qualifiers 和各自的规则及来源 owners。同名键可以有多个范围。scope 仅用于同一轮内核对分组。限定值是待核条件，不能作为患者已有事实写回。表单 U 表示本次对所列同键问题整体暂缓，不生成观察。若其中仅一项有依据，应先录入该项的具体绑定，再按新一帧补问。证据冲突仍需澄清。单一读法分歧仅允许原内核已指定的鉴别事实。

复核用 --check-transfer。该命令按原答序模拟人工操作，逐步比对本次重算的 Lean 输入帧，并用原签发器批处理匹配的声明式输入。旧对照在第149条停住，交互回放可继续补同次下法的复核。仍缺证时即使显示其他路径的文献，也不要把它视为整组结论。
## DSH 与 DOT 从追问回查输入

从研究分支根目录运行。接手前记下 git rev-parse HEAD，另开自己的分支。私库替换目录名，勿迁移本机归档。

```sh
python -B -X utf8 engine/v1_start.py --check-index
python -B -X utf8 engine/v1_start.py --check-identity
python -B -X utf8 engine/v1_start.py --check-transfer
```

1. 用 --check-index 核对条件键范围。词面相同、条文相同或检索命中都不授予同义。已记录的限定和原规则保持有效。
2. 对有实际输入的表单或澄清步骤，查看 p2_protocol.py 返回的 audit。先查 offered.record_id 和 record_digest，再看 questions 中的 route、source、scope 和 qualifiers。这些字段只说明谁在问。简单问答另走原票据入口。
3. 同一步 following 对应下一帧。signed_slot 指正负槽，owner_reference 指适配器列出的引用，event_link 指已核对的事件连接，raw_present 只表示能找到原始记录。上述任一项单独都不能证明整条路径成立。是否有文献结果和声明式证书还需分别核对 literature 和 receipts。
4. unresolved 不能算阴性或已采纳。P2-112 在 1079 个追问归属中有 111 个此类结果，以下按归属计数，同一回答可重复服务多问。

|gap|次数|接手时检查|
|---|---:|---|
|not_in_derived_receipts|65|第76条中 63 次有事件但先后关系未记。另 2 次观察同刻异评，保持未知。|
|state_only|15|第233条共同问题尚无出口，只能复算状态。|
|ambiguous_row|9|第233条两行共用来源，4 次能回查单独的 documentary_refs，5 次没有。不得按顺序选取或当作具名内服方。|
|no_verified_reference|22|逐条核对事件、评估、剂次与截止。第29条的仅开立与异剂复查都不能补全该路线。|

整组预期 74 次完成、54 次未记、134 行文献输出（含未结束时可见行）、46 组不同的声明式 Lean 输入包。只用于合成回归，不能把 46 组外推为全部路径的 Lean 证明。

## 查看未记后可以换问什么

从公开库根目录执行 `python -B -X utf8 engine/v1_start.py --question-map 心下痞满 项背强`。这是独立合成预览。检索词只召回问题。先问太阳病语境，若未记，仍能核对心下痞。每一项都以之前的问题全部未记为前提。

- Y、N、C 分别模拟肯定、否定、冲突，由现有引擎重算。owners 只列本次问题的所属路线和模拟后状态，不声称覆盖所有间接影响。clarify 为真时须先澄清。
- U 不写记录，next_key 是下一个可简答键。没有下一项时看 after_all_unknown。form 或 no_more_simple 表示转结构化入口复核，不等于所有路径关闭。
- 不保存模拟事实，不签发结果回执，不改变 --guided 的默认顺序。此模式先支持起始卡，不是诊疗建议。

在 --guided 的简答提示处输入 /map 即可用当前记录预览，然后继续回答原问题。试运行 `python -B -X utf8 engine/v1_start.py --guided 项背强`，依次输入 有、有、/map，核对第14、31条汗出问题的方向。也可用 --check-map 自动核对。仅在合成研究问答使用，未记的旧问题不自动恢复。记录空间不足以模拟冲突时不预览。
