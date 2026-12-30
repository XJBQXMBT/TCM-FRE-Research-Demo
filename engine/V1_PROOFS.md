# M7 证明范围
仅列局部证据，不表示整项通过。
Lean (version 4.24.0, x86_64-w64-windows-gnu, commit 797c613eb9b6d4ec95db23e3e00af9ac6657f24b, Release)

|义务|局部定理|限制|依赖|
|---|---|---|---|
|健全|V1Candidate.exactCode|仅候选字段，不含前端|'V1Candidate.exactCode' does not depend on any axioms|
|限定完备|ScopeProof.packetPosition|成功包逐位输出，不保证召回|'ScopeProof.packetPosition' depends on axioms: [propext, Classical.choice, Quot.sound]|
|未知|ScopeProof.nonPositive|求值成功且非肯定|'ScopeProof.nonPositive' depends on axioms: [propext, Classical.choice, Quot.sound]|
|冲突|ScopeProof.packetConflict|内核槽冲突|'ScopeProof.packetConflict' depends on axioms: [propext, Classical.choice, Quot.sound]|
|排除|FTIR.closed_stays_closed|限未知补全|'FTIR.closed_stays_closed' depends on axioms: [propext]|
|范围|ScopeProof.late|晚于截止|'ScopeProof.late' depends on axioms: [propext]|
|来源|ScopeProof.positionWitness|包内位置和证据，未认证外部来源|'ScopeProof.positionWitness' depends on axioms: [propext, Classical.choice, Quot.sound]|
|补证健全|FTIR.confirmed_fill|确认器加一致扩展，非生成器证明|'FTIR.confirmed_fill' does not depend on any axioms|
|补证最小|FTIR.required_slots|固定表达式同值子补全，非最小基数|'FTIR.required_slots' depends on axioms: [propext]|
|追问相关|V1Questions.relevant|限内核单槽|'V1Questions.relevant' depends on axioms: [propext, Quot.sound]|
|终止|V1Queue.replayBound|有限帧展示有界，动态守卫另见下文|'V1Queue.replayBound' depends on axioms: [propext, Quot.sound]|
|证书对应|V1Receipt.bound|Lean回执，未证Python渲染|'V1Receipt.bound' depends on axioms: [propext, Classical.choice, Quot.sound]|

动态终止补充（同一义务）
满足 V1Live.step 的有效轮次不可能无限延续。未涵盖等待、模板、无效重试或 Python 等价性。
'V1Live.finiteProgress' depends on axioms: [propext, Quot.sound]

回执限定完备补充（同一义务）
包执行成功且索引有效，当且仅当该位置有唯一回执。未证明外部事实真实性、召回或前端等价。
'V1Receipt.issueIff' depends on axioms: [propext, Classical.choice, Quot.sound]

单规则实际 JSON 对象（不含字节序列化、Python 解码与展示）
'V1Receipt.wireBound' depends on axioms: [propext, Classical.choice, Quot.sound]

单规则 JSON 具名候选须有明确肯定与许可或处方模态
'V1Receipt.wireCandidate' depends on axioms: [propext, Classical.choice, Quot.sound]
