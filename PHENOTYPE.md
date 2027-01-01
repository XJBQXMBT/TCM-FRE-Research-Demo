# 统一临床表型空间（研究接口）

源自 v1_registry.py 的 scope_policy 与条件键。运行时从冻结 43、55、15 三路重新检索并检查键集。仅合成输入，局部键不自动跨条传播。以下命令按对应仓库选择。
## P2-001
两端校验退出0。478个键与冻结三路并集相等，455个单家族、23个跨家族同键。219个局部保留，108当前、84时段、40绑定、16跨期、7事件、3辅助、1关系。重名不产生跨范围授权。
私库复现 python -B -X utf8 xu_graph/v1_start.py --check-phenotypes
公开复现 python -B -X utf8 engine/v1_start.py --check-phenotypes
## P2-002
两端真实入口退出0。项背强起，§14、31同问太阳病、项背强和汗出。汗出 Y 得 U/N，N 得 N/U，未记 U/U，冲突 C/C。12项改变范围、过期或越权输入均拒收。仅同次当前声明式问题可用，摘要用于核对上下文，不认证来源。
私库复现 python -B -X utf8 xu_graph/v1_start.py --check-space
公开复现 python -B -X utf8 engine/v1_start.py --check-space

### DSH 与 DOT 接管入口

公开库使用 Python 3.10+ 与 Lean 4.24.0，运行 python -B -X utf8 engine/v1_start.py --phenotype 项背强 。每行问题只含 question 与 token。可信合成答题端回传 {"token":"复制本轮摘要","answer":"有"}，也支持无、未记、冲突。最终结果仅交评估端，含审计轨迹与声明式回执。历史事件仍需原入口。模型仅调用 candidate 提交带版本、来源与原文位置的 pending 提议，禁止将模型连到可信答题端。进程边界由调用方隔离，摘要不用于身份认证。不得传入金标或真实病历。
## P2-003
公开 --check-protocol 合成四问均有，取得第14条回执。私库 --phenotype 项背强 实际管道只在汗出答无，取得第31条回执。均退出0。未调用外部模型。
私库复现 python -B -X utf8 xu_graph/v1_start.py --check-protocol
公开复现 python -B -X utf8 engine/v1_start.py --check-protocol
## P2-004
公开包 --check-protocol 退出0，两条路线前三问完全相同，仅改变第三项汗出答复，分别取得第14与31条回执。公开工作流增加表型登记、作用域和协议三项。
私库复现 python -B -X utf8 xu_graph/v1_start.py --check-protocol
公开复现 python -B -X utf8 engine/v1_start.py --check-protocol
## P2-005
448个会话2845帧，475/478键出现，3个辅助键保留。23个跨家族同键均见多适配器语境。797个同帧同键组中353组涉及11键可同问，四态构造记录一致，444组隔离。411为理论重复槽，非实测问数节省。无冲突分歧且有简答的1267帧按空已问集合探测首问，1208可接、59因同名异绑定阻断。只查帧结构，非完整会话。
私库复现 python -B -X utf8 xu_graph/p2_boundary.py <本机xu113-graph路径>
仅私库本地历史帧，公开仅汇总
## P2-006
同名异绑定仅隔离对应键。私有历史帧首问1208保持，59个原阻塞帧中2个可安全改问，57个保留结构化入口。公开 --check-space 四态、12项反例及异剂同名隔离和独立改问均通过。
私库复现 python -B -X utf8 xu_graph/v1_start.py --check-space
公开复现 python -B -X utf8 engine/v1_start.py --check-space
## P2-007
P2-004 Ubuntu 52752963705 共11命令成功。p2_cross_test.py 加本地目录验证57/57帧六键，按原适配器核对正反投影，171项错时、错引、错评估均未投影。公开 --check-current 热多寒少五问后仍需结构化证据，未补造发作史。只按原键共享当次记录，不合并病史，不把帧数当作方剂数。
私库复现 python -B -X utf8 xu_graph/v1_start.py --check-current
公开复现 python -B -X utf8 engine/v1_start.py --check-current
## P2-008
核对固定UMO对象、DS候选登记及DOT仪表。只读来源接口21处定位，22条链接、17个候选，1处双候选并列，0授权写入。63次篡改来源、原文、审核字段均拒收。未核得全局临床同义授权，不发布原文或词表。
私库复现 python -B -X utf8 xu_graph/p2_umo.py <本机xu113-graph路径>
仅私库执行，公开仅汇总

### 模型与评估端边界

模型对接从 p2_source.request 和 review 开始，替代直接调用底层 candidate。可信控制器为当前问题创建 Source，只取无金标、无目标方名的独立合成片段。只把 request 返回的三个字段发往模型。span 使用 Unicode 代码点、左闭右开。review 只生成 pending，禁止自动转成 respond。控制器必须独立保存输入，禁止将测试答案、评分信息、审计回执拼入模型文本。当前未实现去标识、自动去答案或网络身份验证，不接真实患者。
## P2-009
两端 --check-source 退出0。核查端指定文本、来源编号与版本、模型版本，提议只能返回 token、span、state。1条待审，18项越权、错绑、越界和直接写入反例拒收。只约束来源位置，不证明语义或外部真实性。
私库复现 python -B -X utf8 xu_graph/v1_start.py --check-source
公开复现 python -B -X utf8 engine/v1_start.py --check-source
## P2-010
本地448会话2845帧，每帧空已问集合。1267帧125键可答，13种受控答案共16471次与原构造一致。1568帧无简答或需结构化，10帧冲突或分歧。478键中475有问题，727种出处与限定组合。131键有直接引文，256有phase，独立site与degree均0，不表示临床无部位或程度。未输出原文。
私库复现 python -B -X utf8 xu_graph/p2_words.py <本机xu113-graph路径> 及同参数 p2_facets.py
仅私库执行，公开仅汇总
## P2-011
在有直接引文的131键中，本机候选定位部位21键、程度2键、相对量1键，类别可重叠。保留原位置、路线、作用域，0写入。少阴、少气、小结胸、无大热均未拆成程度事实。原文不上传。
私库复现 python -B -X utf8 xu_graph/p2_literal.py <本机xu113-graph路径>
仅私库执行，公开仅汇总
## P2-012
双端 --check-aux 11/11。§29同剂仅足温仍U，手仍冷得N，另一剂手仍冷回U。§131仅项强或早次评估不能替代当次柔痉状，均U。三辅助键保留，未改触发条件。
私库复现 python -B -X utf8 xu_graph/v1_start.py --check-aux
公开复现 python -B -X utf8 engine/v1_start.py --check-aux
## P2-013
从声明式与7组时序适配器恢复414个条件位置，覆盖310/478键至少一处。逐项与冻结本C3正文核对版本、行号、切片，828项版本替换或越界均拒收。非全部路线已核。原书和切片不外传。
私库复现 python -B -X utf8 xu_graph/p2_anchor.py <本机xu113-graph路径>
仅私库执行，公开仅汇总
## P2-014
本地新增82个适配器位置，至少一处条件定位从310升至375/478键。按冻结编号和区间定位，未独立认证原义。初查遇到 relative_course_stage 为内部派生槽，不计入观察键。剩余93键属原15路、10键属时序单家族。
私库复现 python -B -X utf8 xu_graph/p2_more.py <本机xu113-graph路径>
仅私库执行，公开仅汇总
## P2-015
复核 §29、104、141、302、311。条件至少一处可定位399/478，另5键仅有解释性位置，74键待逐项定位。未将解释性证据混入直接定位。P2-012 独立 Ubuntu 运行52755094891，14/14命令退出0，原出口摘要不变。
私库复现 python -B -X utf8 xu_graph/p2_prior.py <本机xu113-graph路径>
仅私库执行，公开仅汇总
逐键缺口及分工见 [P2_GAPS.md](P2_GAPS.md)。
## P2-016
逐键清单生成79行，全部与公开登记键核对，未含原文、病例或金标。
私库复现 python -B -X utf8 xu_graph/p2_gaps.py <本机xu113-graph路径>
仅私库执行，公开仅汇总
## P2-017
原79项中增加41项待审位置，原399项保持。5项仅解释，33项继续核对。初查§131重复短语及无问句辅助键，改用末段明确位置与原映射。错列、偏移、错条123项拒收。非医学批准。
私库复现 python -B -X utf8 xu_graph/p2_positions.py <本机xu113-graph路径>
仅私库执行，公开仅汇总
## P2-018
六键回指第12条前评草稿，新增4个跨条位置，另2个保留多来源。6项正确投影、18项换评估或时间均不投影。初次错时构造晚于可见时点触发输入校验，改用合法早一步隔离。
私库复现 python -B -X utf8 xu_graph/p2_history_source.py <本机xu113-graph路径>
仅私库执行，公开仅汇总
## P2-019
§76/104/147/165 双端退出0。4组完整回放取得具名出口，9项删除与8项换引用均为 U 且无候选。14个需独立记录键分账，不视为逐项已验证。
私库复现 python -B -X utf8 xu_graph/v1_start.py --check-edges
公开复现 python -B -X utf8 engine/v1_start.py --check-edges
## P2-020
初测40项两处预期不符。§25 selectGroup 可由唯一组号推得，§315 typed315 按前治记录ID核对。保留两项Y对照，新增异组与替换实际ID均U。公开包42/42与冻结语义一致，未改规则。
私库复现 python -B -X utf8 xu_graph/v1_start.py --check-identity
公开复现 python -B -X utf8 engine/v1_start.py --check-identity
## P2-021
重新生成79/79行，与两库清单逐行一致。初验发现 self_sweat 同时在§233直接位置与§34前评中出现。按键只计一次，保留两条路线。位置核验123项拒收保持。
私库复现 python -B -X utf8 xu_graph/p2_gaps.py <本机xu113-graph路径>
仅私库执行，公开仅汇总

### 当次观察的模型调用

当前合成问答使用 p2_source.ask_current 与 review_current，控制器提供 Observation 和真实问题帧。request 与 review 仅为低层文本定位，不用于跨病例接纳。带事件或剂次的事实仍走原结构化入口。模型响应不含可信身份，不允许转发到答题管道。此版本核对的是限定是否变化，尚不判断文本是否表达了该限定。
## P2-022
公开 --check-source 及 --check-space 均退出0。截止时可见仅产生 pending，换病例、病程、评估、时点、截止后可见、事件、剂次、部位或程度共9项均拒收，直接写入也拒收。未接模型。
私库复现 python -B -X utf8 xu_graph/v1_start.py --check-space
公开复现 python -B -X utf8 engine/v1_start.py --check-space
## P2-023
双端 --check-source 退出0。113目录名逐个注入来源与问题，226项拒收；另5项含路径、标签和零宽字符均拦截。历史179种 CURRENT 问句未误拦。仅短合成片段，不能检出所有别名、答案或隐私，不能替代盲卷隔离。
私库复现 python -B -X utf8 xu_graph/v1_start.py --check-source
公开复现 python -B -X utf8 engine/v1_start.py --check-source
## P2-024
历史2845帧中1267个可简答帧涉及125键，逐帧传入独立合成未记片段，1267项保持U待审且无写入，跨病程替换1267项拒绝。1578帧未作为简答。P2-020 Linux 52763754893 成功，128会话134出口摘要保持。
私库复现 python -B -X utf8 xu_graph/p2_payload_audit.py <本机xu113-graph路径>
仅私库执行，公开仅汇总

### 逐键接管
公开库运行 python -B -X utf8 engine/v1_start.py --inspect-key self_sweat 。私库将 engine 换成 xu_graph。gap_routes 仅列需要核查的路线，空列表不表示没有来源。baseline 表示已有至少一处条件定位，不保证每条路线有直接引文。clinical_alias_authorized 仅指本接口无权发布全局别名。改变清单后必须先复核来源，再更新索引版本与测试。
## P2-025
独立Linux 52764429457 已通过。两端 --check-index 验证478键、79项缺口、4种篡改拒收及排序不变。--inspect-key self_sweat 显示034和233两路，不授权跨条临床等价。
私库复现 python -B -X utf8 xu_graph/v1_start.py --check-index
公开复现 python -B -X utf8 engine/v1_start.py --check-index
## P2-026
两库索引通过。route_roles 仅列缺口及六项前评，self_sweat 在034为前评、233位置待审。首次按前评子串筛选误含身份锚，精确角色与 history() 六项一致。无医学授权。
私库复现 python -B -X utf8 xu_graph/v1_start.py --check-index
公开复现 python -B -X utf8 engine/v1_start.py --check-index
## P2-027
本机源端核验六项前评进入正确门，18个评估或时间替换被挡，3种身份混入、跨路误标、漏标均检出。公开库仅同步结果。
私库复现 python -B -X utf8 xu_graph/p2_history_source.py <本机xu113-graph路径>
仅私库执行，公开仅汇总
## P2-028
79个跨路键涉及447个键与路径对，51键76对同帧可见，43键61对出现签名差异。初始卡与空已问集逐帧探测选中13键19对，含6对异签名，均保留双方出处。非完整时序重放或医学同义授权。
私库复现 python -B -X utf8 xu_graph/p2_overlap.py <本机xu113-graph路径>
仅私库执行，公开仅汇总
## P2-029
共问前对Y和N预演两侧真实证据包。私库 p2_cross_test.py 57帧6键通过，171次错时点、错事件、错评估两侧均挡。两库五问回放通过。仅合成输入。
私库复现 python -B -X utf8 xu_graph/v1_start.py --check-current
公开复现 python -B -X utf8 engine/v1_start.py --check-current
## P2-030
私库57帧共问新增换主体、换病程、截止后可见171例，两侧均拒绝，连同上一批合计342例。未认证外部证据。
私库复现 python -B -X utf8 xu_graph/p2_cross_test.py <本机xu113-graph路径>
仅私库执行，公开仅汇总
## P2-031
修前私库 p2_cross_test.py 在 taiyang_context 同号核验退出1。两侧先验证唯一记录与见证相等，修后57帧新增114例同号异病程见证及同号反向重复均挡，累计456例；公开包五问回放退出0。未证明正式规则发生过误判。
私库复现 python -B -X utf8 xu_graph/v1_start.py --check-current
公开复现 python -B -X utf8 engine/v1_start.py --check-current
## P2-032
公开包 --check-current 五问及缺记录、异病程、完全重复、正反同号两种排列通过，5种输入两侧均拒绝。无私有档案依赖。
私库复现 python -B -X utf8 xu_graph/v1_start.py --check-current
公开复现 python -B -X utf8 engine/v1_start.py --check-current
## P2-033
公开 P2-032 CI 52807165150 通过。UMO 17候选22锚0确认。模型响应原列表改动可错移候选出处，--check-source 修前退出1，复制位置后双库退出0，保持待审。
私库复现 python -B -X utf8 xu_graph/v1_start.py --check-source
公开复现 python -B -X utf8 engine/v1_start.py --check-source
## P2-034
两库真实问答帧上四态候选重放通过，56种展示替换被拒。含部位、程度、病程、剂次、错引、强改审核。只核对外部给定的归档响应，不证明陈述真实或授权写入。
私库复现 python -B -X utf8 xu_graph/v1_start.py --check-space
公开复现 python -B -X utf8 engine/v1_start.py --check-space
## P2-035
本机2845帧中1267可问帧125键均可重放待审未记候选，错病程及捏造程度各1267次拒绝。其余1578帧未走简单输入。不含模型评估。
私库复现 python -B -X utf8 xu_graph/p2_payload_audit.py <本机xu113-graph路径>
仅私库执行，公开仅汇总
## P2-036
两库 --check-current 退出0。session(seeds,None,proposal_only=(obs,model,generate)) 由引擎选首问，合成回调只见问题、片段和令牌，重放后停在 pending，无事实写入或回执。禁止混用答题通道。
私库复现 python -B -X utf8 xu_graph/v1_start.py --check-current
公开复现 python -B -X utf8 engine/v1_start.py --check-current
## P2-037
P2-036 Linux CI 52815743801 已过，128会话134出口摘要未变。两库 --check-current 退出0。proposal_only 可配 trusted_prefix 元组逐步重放核查方答案。第二问只保留首答，4种越权或过期输入拒绝。令牌不认证身份。
私库复现 python -B -X utf8 xu_graph/v1_start.py --check-current
公开复现 python -B -X utf8 engine/v1_start.py --check-current
## P2-038
两库 --check-protocol 退出0。第14及31条保留前三问及不同出口。候选模式重放完整路径、冲突路径均无回执、不调用模型，均拒绝多余答案。120记录上限共用拒收逻辑，未实测该上限。
私库复现 python -B -X utf8 xu_graph/v1_start.py --check-protocol
公开复现 python -B -X utf8 engine/v1_start.py --check-protocol
## P2-039
双库 --check-space 通过。记录构造器118、119、120条各测四态，118条冲突同时写Y和N，119条拒绝冲突且原卡不变，未记不写。填充未交给Lean，不是120轮实测。
私库复现 python -B -X utf8 xu_graph/v1_start.py --check-space
公开复现 python -B -X utf8 engine/v1_start.py --check-space
## P2-040
Lean 4.24 严格编译首轮多余 omega 和 Bool 分支错误已修。atomic 无公理，both、noPartial、unrecorded 仅 propext。双库 --check-space 中0至120条四态484/484匹配实际 reply 的追加或拒绝，不是全Python证明。
私库复现 python -B -X utf8 xu_graph/v1_start.py --check-space
公开复现 python -B -X utf8 engine/v1_start.py --check-space
## P2-041
P2-040 CI 52827180857 通过。UMO 21处对照399键，12处完全同位涉及9键，其中一处有两个候选，9处无交集。63个范围对照通过，0授权。仅比出处，不合并条件。
私库复现 python -B -X utf8 xu_graph/p2_alignment.py <本机xu113-graph路径>
仅私库执行，公开仅汇总
## P2-042
9处属§1、15、214、221、224、245、324，未见于现有条件、待审锚、前评、解释和问答来源。非断言全库无相关实验。首次遗漏字符串和嵌套定位，修复并验证§34、104、233。
私库复现 python -B -X utf8 xu_graph/p2_unaligned.py <本机xu113-graph路径>
仅私库执行，公开仅汇总
## P2-043
两库 --check-space 退出0。第14、31条三表现与一个语境28组同一观察双投影。其余三条件齐全时汗出 Y/N/U/C 对应 YN、NY、UU、CC。无同义授权。
私库复现 python -B -X utf8 xu_graph/v1_start.py --check-space
公开复现 python -B -X utf8 engine/v1_start.py --check-space
## P2-044
私库 p2_polarity.py 与公开 --check-space 退出0。第14与31条四键四态256组全过，CC175 NN57 UU8 UN7 NU7 YN1 NY1 YY0。有限枚举，非临床频率。
私库复现 python -B -X utf8 xu_graph/v1_start.py --check-space
公开复现 python -B -X utf8 engine/v1_start.py --check-space
## P2-045
两库 --proofs 严格编译，原12/12不变。P2Polarity.required、exclusive 无公理。相同真值的正反必要文字在任意合取上下文不可双Y，异值和析取反例已编译。定理不认证输入同源或医学同义。
私库复现 python -B -X utf8 xu_graph/v1_start.py --proofs
公开复现 python -B -X utf8 engine/v1_start.py --proofs
## P2-046
双库 --proofs 退出0。sameProjection 证明同域且正反编号各自置换相等则 resolve 状态相等；receiptExclusive 在成功槽值绑定下推出相反必要文字不可双Y。依赖 propext、Classical.choice、Quot.sound。未认证编号来源。
私库复现 python -B -X utf8 xu_graph/v1_start.py --proofs
公开复现 python -B -X utf8 engine/v1_start.py --proofs
## P2-047
首次双侧互比未检出共享引用上的病程修改，退出1。改为执行前独立快照。两库 --check-space 退出0，1024槽对逐一匹配，漏槽、重复、换极性、单侧和双侧换病程均拒收。仅增强验收，不改冻结引擎。
私库复现 python -B -X utf8 xu_graph/v1_start.py --check-space
公开复现 python -B -X utf8 engine/v1_start.py --check-space
## P2-048
P2-047 CI 52836868658 成功。双库936帧快照核对43条声明式规则749行3230槽700次观察引用。逐规则漏槽、错病程、伪ID、重复引用172例拒绝。128会话134出口摘要不变。
私库复现 python -B -X utf8 xu_graph/v1_start.py --check-outlets
公开复现 python -B -X utf8 engine/v1_start.py --check-outlets
## P2-049
双库 --check-outlets 通过。初版未兼容§393条号和派生事件，修后69个非声明式路线ID中53个含原记录3802次均匹配，371个字段篡改拒收。16个无该格式，1284次事件仅计数，不能折算母项。
私库复现 python -B -X utf8 xu_graph/v1_start.py --check-outlets
公开复现 python -B -X utf8 engine/v1_start.py --check-outlets
## P2-050
两库936帧通过。§29两路1284次派生记录按输入唯一ID、事件、评估、时间、角色等11字段回核，22个替换被拒。与前批53路重叠，不新增方数。
私库复现 python -B -X utf8 xu_graph/v1_start.py --check-outlets
公开复现 python -B -X utf8 engine/v1_start.py --check-outlets
## P2-051
双库936帧退出0。初版混入其他列表型来源，改按5类时序适配器核验12路271行5629次编号均属当帧。逐帧编号多重集摘要可检测漏行及同帧替换，仅回归，不认证关系语义。
私库复现 python -B -X utf8 xu_graph/v1_start.py --check-outlets
公开复现 python -B -X utf8 engine/v1_start.py --check-outlets
## P2-052
双库936帧退出0。§34、104、315当帧编号各84、60、55次；§233外治36帧九状态独立重算一致，错列、病程、评估、可见时间、引用均挡。未证明编号选择的充分性。
私库复现 python -B -X utf8 xu_graph/v1_start.py --check-outlets
公开复现 python -B -X utf8 engine/v1_start.py --check-outlets
## P2-053
两库 --check-outlets 按134行实际出口重建比对 P2_LEVELS.md，113母项中槽位快照43、原记录字段53、仅编号15、外治状态2。摘要不变。不同核验层次不能等同医学审定。
私库复现 python -B -X utf8 xu_graph/v1_start.py --check-outlets
公开复现 python -B -X utf8 engine/v1_start.py --check-outlets
## P2-054
P2-053 CI 52848924033 通过。双库936帧中15项5828次引用核对患者、病程、发生及可见时间、极性域；90个反例拒绝，15个截止等号通过。未证明同帧选证正确。
私库复现 python -B -X utf8 xu_graph/v1_start.py --check-outlets
公开复现 python -B -X utf8 engine/v1_start.py --check-outlets
## P2-055
双库936帧通过。§34初版误拒前评未齐的6个中间帧，改从处置引用找锚；具名终点仍须前评。核对前评先于处置、现评绑定、正反引用归属及同帧换证。未裁定医学语义。
私库复现 python -B -X utf8 xu_graph/v1_start.py --check-outlets
公开复现 python -B -X utf8 engine/v1_start.py --check-outlets
## P2-056
双库936帧通过，§104按显式先后引用核左右端点，不按时间戳猜先后；§315核对处置、复评和脉象记录链。两条具名样本11个同帧替换均拒。限定冻结样本。
私库复现 python -B -X utf8 xu_graph/v1_start.py --check-outlets
公开复现 python -B -X utf8 engine/v1_start.py --check-outlets
## P2-057
双库936帧通过，12路2264次多记录分组均核对端点及错绑反例，含同次实察、同部位、相对先后、重复事件对。私有448会话额外核过分组。不能证明所有应引记录均已引用。
私库复现 python -B -X utf8 xu_graph/v1_start.py --check-outlets
公开复现 python -B -X utf8 engine/v1_start.py --check-outlets
## P2-058
私库 p2_archive_roles.py 从本机档案独立取摘要。双库 --check-outlets 退出0，12路18行终点角色与原始分组一致，18种整组交换均拒绝。仅证明与历史一致。
私库复现 python -B -X utf8 xu_graph/v1_start.py --check-outlets
公开复现 python -B -X utf8 engine/v1_start.py --check-outlets
## P2-059
双库936帧退出0。首次按行数推断差异失败。私库原档259行含6个完全重复，去重253位置全部同组；现有271位置另18个在 prior15.34 的两路历史仅有U，逐项核U，不算角色一致。
私库复现 python -B -X utf8 xu_graph/v1_start.py --check-outlets
公开复现 python -B -X utf8 engine/v1_start.py --check-outlets
## P2-060
P2-059 CI 52858044250 成功。私库 p2_archive_frames.py 生成独立档案摘要。初版唯一路线假设被§233双出口推翻。双库936帧2402行完整下一问、状态、候选和外治结果按多重集一致，7种变动被识别。非问诊策略排序证明。
私库复现 python -B -X utf8 xu_graph/v1_start.py --check-outlets
公开复现 python -B -X utf8 engine/v1_start.py --check-outlets
## P2-061
两库 --check-cues 退出0，三路248词、132种检索选择器集合，36词跨家族。128组冻结输入均可定位。--inspect-cue 咽痛 显示三家族4个选择器，写入0事实。检索集合相同不代表同义。
私库复现 python -B -X utf8 xu_graph/v1_start.py --check-cues
公开复现 python -B -X utf8 engine/v1_start.py --check-cues
## P2-062
双库逐词实跑248个检索词，388行均U，132种召回组合，无肯定。--phenotype 未记录是否有汗 修前返回complete，修后unrecognized_cue。混合输入先返回未识别位置，不静默忽略；仅去首尾空白，不授权医学映射。
私库复现 python -B -X utf8 xu_graph/v1_start.py --check-cue-replay
公开复现 python -B -X utf8 engine/v1_start.py --check-cue-replay
## P2-063
修正P2-062检查顺序：此前实际会话比查询更早拒绝空白；现两库带首尾空白的项背强到达真实首问，未知与混合输入显式停下。公开 CI 新增 --check-cues 与 --check-cue-replay，远端结果待核。
私库复现 python -B -X utf8 xu_graph/v1_start.py --check-cue-replay
公开复现 python -B -X utf8 engine/v1_start.py --check-cue-replay
## P2-064
P2-063 CI 52865236517 成功。双库248单词加976组组合实跑，364种不同词集。各路线问题及状态与单词并集一致，顺序与重复未改变首问或停止结果。非全组合穷举，未授权词面等价。
私库复现 python -B -X utf8 xu_graph/v1_start.py --check-cue-replay
公开复现 python -B -X utf8 engine/v1_start.py --check-cue-replay
## P2-065
双库248词首帧实际可直接四态问答82，需结构化166，166均有可生成模板的选项。仅证明首问存在，未证明自由输入终点。
私库复现 python -B -X utf8 xu_graph/v1_start.py --check-cue-replay
公开复现 python -B -X utf8 engine/v1_start.py --check-cue-replay
## P2-066
两库 --guided 久利 两条合成输入绑定同一事件，返回§338乌梅丸文献出口。首版只返回声明式回执，已改为额外核对并显示 literature，formal=false，不冒充正式证书。与模型模式隔离。
私库复现 python -B -X utf8 xu_graph/v1_start.py --guided 久利
公开复现 python -B -X utf8 engine/v1_start.py --guided 久利
## P2-067
双库 --check-outlets 重放936帧，统一展示函数134行与冻结母项、会话、路线及角色完全相符，含两外治。是末帧展示验证，不是128次自动选问走通。
私库复现 python -B -X utf8 xu_graph/v1_start.py --check-outlets
公开复现 python -B -X utf8 engine/v1_start.py --check-outlets
## P2-068
两库 --check-guided 退出0。§338同事件Y，另一事件两条记录均录入后实际核对U并追问当前持续情况；取消、未记、EOF、禁止混用模型通过。公开 CI 新增本命令。
私库复现 python -B -X utf8 xu_graph/v1_start.py --check-guided
公开复现 python -B -X utf8 engine/v1_start.py --check-guided
## P2-069
两库 --check-guided 退出0。项背强简答U、久利表单U均停止于未记，无记录或回执，不跨模式重复问同一限定组。表单按当前限定跳过已延后项。
私库复现 python -B -X utf8 xu_graph/v1_start.py --check-guided
公开复现 python -B -X utf8 engine/v1_start.py --check-guided
## P2-070
两库 --check-guided 退出0。项背强与久利同入，太阳病语境未记未写；仍追问独立病程，两项合成记录同事件时只展示§338，未记分支未签发回执。
私库复现 python -B -X utf8 xu_graph/v1_start.py --check-guided
公开复现 python -B -X utf8 engine/v1_start.py --check-guided
## P2-071
公开库实际命令行输入退出0，见 engine/GUIDED.md（私库 xu_graph/GUIDED.md）。未记后两条同事件记录仅定位§338，formal=false。
私库复现 python -B -X utf8 xu_graph/v1_start.py --guided 项背强 久利
公开复现 python -B -X utf8 engine/v1_start.py --guided 项背强 久利
## P2-072
两库退出0。248个单词入口含82简答与166可用表单，976组组合探针覆盖364种集合，重排核对结构化问题与对应规则，意外异常不再算作相同停止。
私库复现 python -B -X utf8 xu_graph/v1_start.py --check-cue-replay
公开复现 python -B -X utf8 engine/v1_start.py --check-cue-replay
## P2-073
两库退出0。首次探针遇冲突停止，保留保护并单列。808个冻结步骤中503表单、179简答编号变化其中167可用时点不同、125问序不同、1需澄清。128会话首差异分别为43记录、17顺序、1澄清，67局部对齐。全部初始卡与默认卡不同，不计端到端通过。
私库复现 python -B -X utf8 xu_graph/v1_start.py --check-outlets
公开复现 python -B -X utf8 engine/v1_start.py --check-outlets
## P2-074
两库问答回归退出0。简答可用 /form 录入合成原记录，保留编号与可用时点100，101拒收无写入，错限定值手动拒收。保持冲突与模型隔离，未改变默认评估时钟。
私库复现 python -B -X utf8 xu_graph/v1_start.py --check-guided
公开复现 python -B -X utf8 engine/v1_start.py --check-guided
## P2-075
两库退出0。128个合成初始卡的114组时钟可构造。人工问答3157评估，3184可用保留、3185拒收，模型不可指定时钟。尚非128全程验收。
私库复现 python -B -X utf8 xu_graph/v1_start.py --check-clock
公开复现 python -B -X utf8 engine/v1_start.py --check-clock
## P2-076
两库退出0。离线按既有答案次序录入807步，503结构化、304人工切表，127会话文献定位与原终帧相符。73无待答，77条终点覆盖71母项，75具名行与2外治行。54仍有待问、56行未作终点。prior15.14第4步后澄清。非自由问答或临床验证。
私库复现 python -B -X utf8 xu_graph/v1_start.py --check-transfer
公开复现 python -B -X utf8 engine/v1_start.py --check-transfer
## P2-077
两库退出0。128个合成问答按原答序走人工表单，73结束、54答未记停止（简答44次、表单94次）、1澄清无回执。133行文献展示含未记组，非133项结论。精确匹配当轮重算帧，46个不同声明式输入由原Lean签发器批处理并逐份核验。未优化逐次编译对照仍在运行。
私库复现 python -B -X utf8 xu_graph/v1_start.py --check-transfer
公开复现 python -B -X utf8 engine/v1_start.py --check-transfer
## P2-078
两库退出0。保留旧严格停止对照，prior15.14仅同次下法复核有效，未记、错下法、错复核停止且无回执。真实冲突仍停。74结束、54未记、134行定位，46份不同声明式包。P2-077逐次编译对照已退出0。
私库复现 python -B -X utf8 xu_graph/v1_start.py --check-transfer
公开复现 python -B -X utf8 engine/v1_start.py --check-transfer
## P2-079
两库退出0。54未记会话内累计138键、147限定组、156来源，逐组核对待问范围和来源。公开CLI项背强未记保留第14和31条出处。未记仍不产生否定记录。
私库复现 python -B -X utf8 xu_graph/v1_start.py --check-transfer
公开复现 python -B -X utf8 engine/v1_start.py --check-transfer
## P2-080
两库退出0。147组逐项核对评估帧、阶段、评估、事件绑定及限定值字段的存在与内容。表单未记整体暂缓同键，不推导否定。操作说明见GUIDED.md。
私库复现 python -B -X utf8 xu_graph/v1_start.py --check-transfer
公开复现 python -B -X utf8 engine/v1_start.py --check-transfer
## P2-081
公开库CI从20项增至22项，命令去重与入口静态核对通过。两项Windows本地已有实跑，Ubuntu新增项待核，未提前计入验收。
私库复现 python -B -X utf8 xu_graph/v1_start.py --check-transfer
公开复现 python -B -X utf8 engine/v1_start.py --check-transfer
## P2-082
公开5a81ec24a5fd87f6816a3203359462c047448e5c，Ubuntu 24.04，Lean4.24.0 Python3.12.3，运行52904854988日志22项逐条退出0。见P2_REPLAY.md。Windows与Linux停止分布及待补范围相符。
私库复现 python -B -X utf8 xu_graph/v1_start.py --check-transfer
公开复现 python -B -X utf8 engine/v1_start.py --check-transfer
## P2-083
两库退出0。未记组有6会话9个额外限定，既往下法1、处置前语境2、发汗处置3。逐项确认未获共答，简答未记不写记录，保留限定与各路线出处。74/54停止分布不变。
私库复现 python -B -X utf8 xu_graph/v1_start.py --check-transfer
公开复现 python -B -X utf8 engine/v1_start.py --check-transfer
## P2-084
两库退出0。修前仅零宽空格也进待审，修后拒收。首测NUL整段被原入口拦截，保留该限制。6种合法混排保持原跨度及摘要。DOT与DS远端头已核，固定UMO仍仅候选，不扩权。
私库复现 python -B -X utf8 xu_graph/v1_start.py --check-source
公开复现 python -B -X utf8 engine/v1_start.py --check-source
## P2-085
修前仅零宽字符可充程度，列表答复异常为TypeError。两库修后退出0，42个身份及限定反例、10个非字符串状态均明确拒收，保留有效部位和程度。
私库复现 python -B -X utf8 xu_graph/v1_start.py --check-source
公开复现 python -B -X utf8 engine/v1_start.py --check-source
## P2-086
两库合成对照通过。精确匹配不授予同义复用，审核字段缺失或改变需重新核实身份和范围。未取得可新增的全局同义授权。
私库复现 python -B -X utf8 xu_graph/p2_review_gate.py
公开复现 python -B -X utf8 engine/p2_review_gate.py
## P2-087
两库 --check-index 与回放退出0。156个来源逐项核对，37有精确路线说明，119未注明，均不授权临床同义。034与34不混，键级已定位不冒充逐处审核。74/54与134行一致。
私库复现 python -B -X utf8 xu_graph/v1_start.py --check-transfer
公开复现 python -B -X utf8 engine/v1_start.py --check-transfer
## P2-088
原37/119分组见两库回放。本次私库细查119中原生23、声明53、仅路线和条号9、仅同条32、未匹配2。公开只同步汇总，未重跑私有细查。
私库复现 python -B -X utf8 xu_graph/v1_start.py --check-transfer
公开复现 python -B -X utf8 engine/v1_start.py --check-transfer
## P2-089
第104条两处核实为结论与前件区间分立，错换位置或路线均拒绝。另9处版本摘要和行列对应，索引无完整结论区间。公开仅汇总，保留32次同条不同路线待核。
私库复现 python -B -X utf8 xu_graph/v1_start.py --check-transfer
公开复现 python -B -X utf8 engine/v1_start.py --check-transfer
## P2-090
32次同条记录按适配器核实16时序、10第76条、4第29条、2旧元数据。64个改路线或错行反例通过，未变更医学规则。公开只同步汇总。
私库复现 python -B -X utf8 xu_graph/v1_start.py --check-transfer
公开复现 python -B -X utf8 engine/v1_start.py --check-transfer
## P2-091
两库合成测试退出0，重排保持，五类替换拒绝。限制为检测已固定清单变化，不认证医学含义或审批。
私库复现 python -B -X utf8 xu_graph/p2_span_gate.py
公开复现 python -B -X utf8 engine/p2_span_gate.py
## P2-092
两库 --check-index 退出0，固定清单合成替换、候选审批漂移、478键分账同一命令执行。公开不含私有定位。
私库复现 python -B -X utf8 xu_graph/v1_start.py --check-index
公开复现 python -B -X utf8 engine/v1_start.py --check-index
## P2-093
Ubuntu运行52915096041，公开3a4dda5a04d63fa0df911188a8f31c743e3daad0。日志22项逐条退出0，含两个新增合成对照，74结束54未记、134行一致。私库198替换对照不计为公开复现。未核得全局同义审批，未进入三期。
私库复现 python -B -X utf8 xu_graph/v1_start.py --check-index
公开复现 python -B -X utf8 engine/v1_start.py --check-index
## P2-094
修前热多寒少帧换病日组仍可共答，修后双库 --check-current 退出0，病日组、次数与事件列表替换均拒绝。仅保护既有两组适配器，不授予同义。
私库复现 python -B -X utf8 xu_graph/v1_start.py --check-current
公开复现 python -B -X utf8 engine/v1_start.py --check-current
## P2-095
咽中痛两次起病实测，修前替换为另一次已有事件可共答。修后原帧通过，错事件、错轨迹、缺行、换序、错证据ID五例拒绝，历史57帧保持。两库 --check-current 退出0。
私库复现 python -B -X utf8 xu_graph/v1_start.py --check-current
公开复现 python -B -X utf8 engine/v1_start.py --check-current
## P2-096
双库 --check-current 退出0，真实共答帧的双侧换行和错位拒绝。私库修前114错行与57错位均通过共答，修后171全部拒绝。仅核对已登记来源位置及声明式条件见证。
私库复现 python -B -X utf8 xu_graph/v1_start.py --check-current
公开复现 python -B -X utf8 engine/v1_start.py --check-current
## P2-097
双库 --check-space 退出0。修前换来源或同时改问句和值会得到新票据。修后五类替换均拒绝，原12例、四态、第14与31条鉴别保持，历史跨适配器57帧通过。
私库复现 python -B -X utf8 xu_graph/v1_start.py --check-space
公开复现 python -B -X utf8 engine/v1_start.py --check-space
## P2-098
双库 --check-current 退出0。第23条问句和提问原因、第311条问句均独立对照。私库历史57帧保留，57个错换问句被拒绝。DSH、DOT 从公开库本提交另开分支，先运行下方公开命令，再用 --check-transfer 验证74结束、54未记、134行。
私库复现 python -B -X utf8 xu_graph/v1_start.py --check-current
公开复现 python -B -X utf8 engine/v1_start.py --check-current
## P2-099
P2-098 Ubuntu运行52920859791读回22/22退出0。修前浮点时点可冒充整数记录，修后双库 --check-current 退出0，6种类型替换均拒绝且字段重排保留。私库57个历史共享帧保持。
私库复现 python -B -X utf8 xu_graph/v1_start.py --check-current
公开复现 python -B -X utf8 engine/v1_start.py --check-current
## P2-100
私有448会话逐步累积，679个同键帧中4帧首问相对初始卡探针改变。797组分为353共问、57双投影、387隔离。公开仅汇总及独立验证入口。
私库复现 python -B -X utf8 xu_graph/v1_start.py --check-current
公开复现 python -B -X utf8 engine/v1_start.py --check-current
## P2-101
410个可共答组观察复用实测。878次路线参与，正负各878，冲突1756次记录投影一致，未记410组均无写入。仅适配器检查，非逐例Lean证明。公开同步分账说明。
私库复现 python -B -X utf8 xu_graph/v1_start.py --check-current
公开复现 python -B -X utf8 engine/v1_start.py --check-current
## P2-102
P2-099 Ubuntu运行52926293233的22项均通过。两库新回放退出0，808次记录关联1079次提问，其中208次多来源。2424个删来源、改编号或改摘要反例拒绝。offered仅表示提出问题，不证明路线采用。
私库复现 python -B -X utf8 xu_graph/v1_start.py --check-transfer
公开复现 python -B -X utf8 engine/v1_start.py --check-transfer
## P2-103
双库退出0。1079个提问来源在后继帧分为218有符号槽、221归属引用、161事件链、368原记录可见、111尚未解析。原记录可见不代表已采用。74/54和134行保持。
私库复现 python -B -X utf8 xu_graph/v1_start.py --check-transfer
公开复现 python -B -X utf8 engine/v1_start.py --check-transfer
## P2-104
双库退出0。111个未解析分为第76条65未见派生回执引用、第233条15仅状态与9同源多行、其余22暂无可核引用。多行不选首条，均不推断肯定或否定。
私库复现 python -B -X utf8 xu_graph/v1_start.py --check-transfer
公开复现 python -B -X utf8 engine/v1_start.py --check-transfer
## P2-105
两库 --check-identity 退出0。初测待问行无anchors，改按状态与问句或出口精确对齐，已出文献才核锚点。第233条9次同源多行中4有明确文献引用、5无；重排不变，错端点与错回执拒绝。仅外治资料。整组回放待CI。
私库复现 python -B -X utf8 xu_graph/v1_start.py --check-identity
公开复现 python -B -X utf8 engine/v1_start.py --check-identity
## P2-106
P2-105 Ubuntu 52958352051 的22项命令全过，整组74完成、54未记、134行。新增反例先按共享列表去重并断言变更，旧版两项待问 honey_text 与 pig_material 的合法编号互换漏过，公开对照退出1。限定专属问题所属出口后，两库退出0，42次回放无偏差、9次双行交换均拒绝。仅核外治资料，不裁定用方。
公开复现 python -B -X utf8 engine/v1_start.py --check-identity
下一步 对第233条待问行检查正反问题与选择器是否绑定，保留未记和冲突。
## P2-107
两库各42次无偏差，9次多行仍为4有引用、5无。复用状态核查的3个定位，逐项删除待问出处、冒称已施治或具名方，36/36拒绝。仅第233条多行，未认证原文内容。
公开复现 python -B -X utf8 engine/v1_start.py --check-identity
下一步 独立核查单行待问与多行核查的边界，检查能否复用同一定位核对。
## P2-108
两库各15次共同待问均无出口、尚无逐条回执，只复算状态。六类90次篡改全部拒绝。42次原回放及36次多行反例仍过。整组入口待CI。
公开复现 python -B -X utf8 engine/v1_start.py --check-identity
下一步 在追问出口验证单行是否可通过伪造分支绕过共同问题检查。
## P2-109
入口 following 修复前15次伪造分流均漏过核查，仅影响审计。改为按输入复算共同状态，在仅含肯定和未记且仍缺证时先核单行。两库各15次正例、45次伪造分流或状态及重复行均符合预期，之前各组通过。未改正式规则。
公开复现 python -B -X utf8 engine/v1_start.py --check-identity
下一步 读回公开整组CI并核查第76条派生记录与输入绑定的可验证边界。
## P2-110
两库各检出第76条全帧63个待补关系的事件、8个当次观察。初测反例固定N误含原为N，改逐条反转后355次错病程、迟到、错ID、错值或反向均不返回局部绑定。全帧与65次实际追问归属口径不同，不计派生采纳。
公开复现 python -B -X utf8 engine/v1_start.py --check-identity
下一步 在整组入口逐次核对65次追问的局部证据，验证事件没有提前变成先后关系。
## P2-111
初测错假设65次全有局部引用，复核发现2次同刻异评，另修测试变量遮蔽。双库完整回放退出0，63次事件无先后仍U，少气和呕各1次异评仍U且无引用。74完成54未记，134文献行，46组Lean包。P2-109 Ubuntu 53071806391 的22项命令已过。
公开复现 python -B -X utf8 engine/v1_start.py --check-transfer
下一步 核对剩余22次无引用的证据范围，先查临床观察与已登记事件能否独立分开。
## P2-112
两库完整回放退出0。其余22次未核引用均截止内可见且路线仍U，14次不同评估，6次同评异时，2次同评同时。第29条仅开立和另一剂复查未获接纳。分组不推断未用原因。74完成54未记134行，46组Lean包。
公开复现 python -B -X utf8 engine/v1_start.py --check-transfer
下一步 对照二期出口要求，补公开接管指南说明追问与回执的区别，并核实独立运行状态。
## P2-113
GUIDED.md 增加从提问到下一帧的核对步骤与111项分账。两库 --check-index 退出0，478键中399至少一处定位、41待审、29语境、5解释、4前评。授权新增0。P2-112双库本地全组通过，Ubuntu 53074060781 待核。
公开复现 python -B -X utf8 engine/v1_start.py --check-index
下一步 核对二期同义复用的授权上限和已有受控入口映射是否一致，未获批准继续隔离。
## P2-114
修前3种夹标记方名均漏过。仅对安全检查增加去组合标记视图，两库各拒绝678种方名载荷和3个路径标记，3次原文偏移保持。私库另跑p2_payload_audit.py，179问、1267待审及同数错程度和错病程保护通过。未授权同义写入，非全字符防漏证明。
公开复现 python -B -X utf8 engine/v1_start.py --check-source
下一步 核查模型候选的来源快照与逐条偏移绑定，核对公开CI后评估二期退出条件。
## P2-115
双库退出0，同一文本先前及当前两处汗出按各自偏移回放，6次错位置、版本或改写上下文拒绝。两处只保留待审，不判定哪处可用于当前评估。既有484项容量与1024对槽位核对通过。
公开复现 python -B -X utf8 engine/v1_start.py --check-space
下一步 核对二期退出清单与Ubuntu最新运行，独立区分同义授权和受控回答复用。
## P2-116
双库退出0。公开包304个简答前缀、124键、13种控制答词共3952次逐次与原构造核对，Y912 N1216 U1216 C608。未记零写入，74完成54未记、134行、46组Lean包保持。非临床同义授权。
公开复现 python -B -X utf8 engine/v1_start.py --check-transfer
下一步 核实私库125简答键与公开124键的集合差并留独立复核办法，检查公开CI。
## P2-117
双库退出0。原304步124键及3952次对照不变，wave2.5 按诊未记零写入后自动转问第155条当次恶寒，13种答词与原构造相同，旧票拒绝。并集与私库125键逐项一致，非全部478键可简答。74完成54未记134行、46组Lean包保持。
公开复现 python -B -X utf8 engine/v1_start.py --check-transfer
下一步 核实独立Ubuntu验证，核对二期范围与三期追问对照入口。
## P2-118
P2-117 Ubuntu 53075778263 已核22项退出0。新两库 --check-phenotypes 与 --check-index 退出0。478键范围与家族逐项固定，允许重排，拒绝两组等数互换、缺家族、重复策略名。非新增医学审批。
公开复现 python -B -X utf8 engine/v1_start.py --check-phenotypes
下一步 核对没有独立问句的三个结构键在入口的处理，形成二期可接手的验收边界。
## P2-119
双库退出0。第29/131条两次真实表单回放原条件可提交。3个辅助键在这两帧不供选择，6次正负替换拒收且原卡不变，另11次内核对照保持。辅助信息可影响特定路线，不视作新增独立问题。
公开复现 python -B -X utf8 engine/v1_start.py --check-aux
下一步 核查公开独立运行后汇总二期工程验收矩阵，保留同义授权和盲测边界。
## P2-120
双库退出0。936前缀808次录入均有前帧同键问题，询问和录入两集合逐键相同475项，剩3辅助。475项含398有定位、40待审、29语境、4解释、4前评。125简答键为其子集。74完成54未记，134行、46组Lean包不变。这里只核问题可达，不扩大医学授权。
公开复现 python -B -X utf8 engine/v1_start.py --check-transfer
下一步 将逐键问答、范围隔离和来源核对结果汇总成二期验收清单，检查独立环境日志。
## P2-121
见同目录入口旁 P2_ACCEPTANCE.md。双库检查11个命令参数和2个本地链接。运行数据沿用P2-120，未重复跑整组。P2-120公开Ubuntu运行53079897196待核。
公开复现 python -B -X utf8 engine/v1_start.py --check-transfer
下一步 确认P2-120独立验收，核清策略对照中可复用证据与不可调整的时序输入，再依路线推进。
## P2-122
双库退出0。304个可简答帧中125次与下一份表单键不同、167次同键但可用时点不同、12次除编号外一致。对照只比较不替换，原编号与可用时点全部保留。74完成54未记，134行和46组Lean包。
公开复现 python -B -X utf8 engine/v1_start.py --check-transfer
下一步 检查公开独立验收和冻结证据回放策略，避免丢失记录身份与时点。
## P2-123
两库退出0，独立重建128组808次记录与入口936帧准备阶段的完整回答摘要一致。3会话4组重复键合计9条，按键覆盖会丢5条。拒绝七种变更。仅核回放准备阶段，不向选问器暴露回答。新提交整组待CI。
公开复现 python -B -X utf8 engine/v1_start.py --check-phenotypes
下一步 读回P2-120和本轮独立验收，确定二期限定版交付与同一回答库比较门槛。
## P3-000
受控输入二期基线 P2-120 Ubuntu 作业164366891477 逐项22条退出0。复核两库478键与128会话快照。第三阶段仅研究对照，不修改默认顺序、不授予同义权限。
公开复现 python -B -X utf8 engine/v1_start.py --check-phenotypes
下一步 从统一入口实际未记分支枚举可接续的其他问题，按同一次评估隔离限定，检查不可继续的原因。
## P3-001
两库整组退出0，74完成54未记保持。936帧分别清空已问集合，533直接需表单、74完成、1澄清、328能简答，其中104首问未知可换问，最多5问。共569问131键，逐次未写入。与125个简答基线的帧范围不同，不代表节约问数。
公开复现 python -B -X utf8 engine/v1_start.py --check-transfer
下一步 逐问区分未知后可换问与需表单，核查替代问题的适用范围、受影响路线及同问正反变化。
## P3-002
修前合成已有live-2后冲突答复重复使用live-2。修后只调整新编号，既有ID和ref保留。双库各12个编号对照、484个Lean容量对照、1024对证据槽通过。未改推理规则。
公开复现 python -B -X utf8 engine/v1_start.py --check-space
下一步 对未记后替代问题逐项比较有无和冲突下的真实路线状态，不让模拟记录进入实际证据。
## P3-003
两库运行 --question-map 心下痞满 项背强，退出0，JSON逐字一致。太阳病语境未记可换问心下痞，两问冲突均需澄清。只做合成预览，不签发回执。
公开复现 python -B -X utf8 engine/v1_start.py --check-map
下一步 把预览接到真实合成前缀，检查问汗出时两路去向以及前缀不变性。
## P3-004
P3-003所列 --check-map 在本次才加入，上次实际为 --question-map。两库本地 --check-map 退出0。两条已有肯定后问汗出，第14/31条有为U/N、无为N/U、未知U/U、冲突C/C。另核未知可续问与冲突保护。未签发回执。
公开复现 python -B -X utf8 engine/v1_start.py --check-map
下一步 将隔离预览开放给已有合成问答上下文，保留已问和未记状态，补跨路径核验。
## P3-005
初测测试脚本缺json导入，已补。两库 --check-map 退出0。--guided 简答处 /map 可预览。两条已有观察不变，上一问未记不会再次提出，无额外事实或回执。
公开复现 python -B -X utf8 engine/v1_start.py --check-map
下一步 核对P3公开CI，在不暴露参考答案下显示每一问分支的中文去向与需补信息。
## P3-006
两库退出0。/map 从模拟后路线读取待核问题。汗出有关闭31，无关闭14，余下路线均待核恶风；冲突先澄清，未记不代否。核实旧卡不变。
公开复现 python -B -X utf8 engine/v1_start.py --check-map
下一步 把 --check-map 纳入公开独立验收，对全部可换问前缀核对影响路线与未知保护。
## P3-007
本地两库 --check-guided 全组退出0，包含原表单、错事件、迟到保护与 --check-map 实测。现有公开工作流通过 --check-guided 运行地图测试，未改权限。新远端运行待核。
公开复现 python -B -X utf8 engine/v1_start.py --check-guided
下一步 在104个首问未记仍可换问的合成前缀上批量验证替代问题实际影响。
## P3-008
两库退出0。104帧共241个后续问，723次实际重算。182次单路有仍缺证无关闭，54次双路同方向，5次单路有满足无关闭；冲突均C。未观察到双路方向分离，能补证不等于能鉴别。
公开复现 python -B -X utf8 engine/v1_start.py --check-alternatives
下一步 将首问也纳入对照，区分同向筛除与正反分离，冻结受影响路线而非按路线数打分。
## P3-009
双库569次提问1707次重算。原241个后续问预期保持。首问6次双向排除，73条4、14/31条2。初测所有首问均能区分正反失败，第215条第57号帧能食与否守卫为A或非A，双方满足而冲突C。保留该反例并固定全账，未改原式。
公开复现 python -B -X utf8 engine/v1_start.py --check-alternatives
下一步 核实第215条缺测、证据明确及上下文删除对照，展示中区分补证、同向筛选与反向排除。
## P3-010
双库 --proofs 严格编译退出0。P3Known.known_iff、missing 无公理依赖，guarded 仅 propext。三值内核中 A 或非A 仅明确正负时成立，未记仍U，与外层条件合取仍需外层为Y。冲突由外部守卫处理，未证明医学含义或所有Python路径。原12项通过。
公开复现 python -B -X utf8 engine/v1_start.py --proofs
下一步 针对冻结第215条实跑四态和三个必要前提删除，核对Lean已证表达式与执行规则一致。
## P3-011
双库退出0。核对215冻结后缀式含同一原子与其否定的析取。能食按有无未记冲突排序，前提全时YYUC，分别删阳明语境、谵语、潮热均UUUC。16个状态及候选字段符合预期；仅模型内解释，不改旧规则。
公开复现 python -B -X utf8 engine/v1_start.py --check-aux
下一步 给预览增加可复核的鉴别分类，区分反向关闭、同向筛选、单路补证、仅需明确与待澄清。
## P3-012
两库 --check-map 和 --check-alternatives 退出0。569次问答中448单路、114多路同向、6反向关闭、1仅须明确。预览从模拟分支分类，原冻结账逐项摘要不变。初次TLS握手失败后按命令切换受验证HTTPS后端。
公开复现 python -B -X utf8 engine/v1_start.py --check-alternatives
下一步 验证同一回答库内的可重排范围，评估固定策略与可鉴别优先策略的路线损失和问数。
## P3-013
双库退出0。328帧中104有备选，6次反向关闭均已在首位，稳定优先反向关闭改变0次；按所属路线数优先改变42组次序，其中28组第一问变化。未实现节约问数，不改默认入口。
公开复现 python -B -X utf8 engine/v1_start.py --check-alternatives
下一步 核实28次首问替换是否有范围一致的可用回答，在同一回答库逐步复算，不平移错剂次。
## P3-014
双库退出0。首问改变的28个帧只来自3会话，24帧双方均无同键记录，4帧仅原首问有可绑定回答。不同帧重复采样，不能算28个独立病例。未记不当否定。
公开复现 python -B -X utf8 engine/v1_start.py --check-policy
下一步 对这3组从头运行两种问序，冻结结构化部分，核对实际问数、未记和停止原因、漏失与新增结论。
## P3-015
两库退出0。128会话两策略全程对照，33新增帧实算，4会话次序变，双方各946个问题含138个未记，74完成54未记，剩余输入、文献漏失和误增均0。无问数优势。仅合成、结构化顺序固定；未核对每一中间路线。
公开复现 python -B -X utf8 engine/v1_start.py --check-policy
下一步 检查提前达到合格文献的时间和逐条证据去向，冻结无损对照并补误报反例，不改默认顺序。
## P3-016
首测缺来源模块导入，修后两库退出0。128组最终记录多重集及路线、状态、来源、候选和下一问保持。双方中间文献额外帧0、撤回0。127组首次和稳定出现步数相同，1组共享优先均晚1步，未见优势。仅离线核对，不提前发布。
公开复现 python -B -X utf8 engine/v1_start.py --check-policy
下一步 提取唯一延迟反例的可重放短前缀，验证最小原因并保留原默认顺序。
## P3-017
两库退出0。wave3.7 第172条四条记录同序，共享优先将未记的 independent_shaoyin_context 提前，文献首次和稳定出现从第6问变为第7问。唯一单问移除可还原原前缀。保留默认顺序。详见 P3_POLICY.md。
公开复现 python -B -X utf8 engine/v1_start.py --check-policy
下一步 核查未区分方对的证据层级，区分无共同情境、未观察到分叉和有充分不区分证明。
## P3-018
双库退出0。限定公开936前缀，111具名6105对中5756未同帧，342同帧未见正反，5单向2双向，另223涉及资料不作方对。未见不等于不可区分。与私库主动构造见证分开。
公开复现 python -B -X utf8 engine/v1_start.py --check-pairs
下一步 给同帧未分开组继续查可问的单步正反见证，提供逐对可复核入口及无见证原因。
## P3-019
双库退出0。限定原936帧同场候选，在当前可简答问题补一次明确回答后，342对原未分开中56对新增单向、3对新增双向，新增62个方向，283对仍未分开。冲突帧不计，同一问未必能翻转两方。
公开复现 python -B -X utf8 engine/v1_start.py --check-alternatives
下一步 交付逐对查询、覆盖清单与追溯入口，明确相同前缀与不同前缀的双向见证。
## P3-020
双库实跑 --pair XU113-001 XU113-027 正反输入结果相同。6105对限定前缀加单步5756未同帧、283未分、61单向、5双向。同一问同前缀完整翻转只有068/071。未证明不可区分。
公开复现 python -B -X utf8 engine/v1_start.py --check-alternatives
下一步 复核068/071实际翻转，核实其他4组需要不同语境或不同问的证据。
## P3-021
两库 --pair XU113-068 XU113-071 实跑退出0，含全量 alternatives。五对双向中仅五苓散与茯苓甘草汤四处同前缀一问翻转 UU 至 YN 或 NY。其余四对只见跨位置。
公开复现 python -B -X utf8 engine/v1_start.py --check-alternatives
下一步 细分283对同帧未分离的追问缺口。
## P3-022
两库 --check-alternatives 退出0，283对未分离中并列命中1，命中与待补80，待补与关闭147，仅见双待补等55。
公开复现 python -B -X utf8 engine/v1_start.py --check-alternatives
下一步 逐对检查可问的相关事实和实际改变状态的回答。
## P3-023
两库 --check-alternatives 退出0，283对中42对存在来源外影响、158对有直接改变、83对无相关简答。
公开复现 python -B -X utf8 engine/v1_start.py --check-alternatives
下一步 核查42对的实际受影响路线和证据绑定，区分提问来源及回答影响。
## P3-024
初版字典不可哈希，改按路线索引逐项核定位。两库 --check-map 和 --check-alternatives 均退出0，217次来源外状态变化全部核对。
公开复现 python -B -X utf8 engine/v1_start.py --check-alternatives
下一步 复核答有却关闭非提问路线的唯一实例及三个已关闭转冲突实例。
## P3-025
两库 --check-alternatives 退出0，核实§13汗出影响§35及三处恶风冲突改变已关闭路线，未新增接纳。
公开复现 python -B -X utf8 engine/v1_start.py --check-alternatives
下一步 对照原问题来源与所有变化路线判断鉴别标签是否需限定，保留默认策略。
## P3-026
双库 --check-map 和 --check-alternatives 退出0。569问中66问扩展影响范围后分类不同，55共同筛选、10混合、1反向。
公开复现 python -B -X utf8 engine/v1_start.py --check-alternatives
下一步 复核新增反向问在当前顺序中的位置，判断能否改善已测策略。
## P3-027
两库 --check-alternatives 退出0。7处反向关闭均已首问，328帧零重排。
公开复现 python -B -X utf8 engine/v1_start.py --check-alternatives
下一步 检查固定与共享策略最终可追溯回执是否逐字段一致，明确验收界限。
## P3-028
两库 --check-policy 退出0，固定与共享各46条声明式肯定回执一致，128次停止逐次一致，无新增漏失或多发。
公开复现 python -B -X utf8 engine/v1_start.py --check-policy
下一步 对照路线图收口第三阶段并核对阶段交接。
## P3-029
三期隔离对照完成，未证明优于固定策略，不替换入口。复用P3-026至028实测，双库交接校验修正公开路线图旧阶段标志后通过。
公开复现 python -B -X utf8 engine/v1_start.py --check-policy
下一步 四期仅提出可反驳假设，先核对已有§91、372、323分段定位与直接路径。
## P4-001
核对五段原有定位。两库Lean严格编译退出0，四定理无公理依赖。条号单独不足，§323不能从方名补出治法部位。
公开复现 lean -DwarningAsError=true engine/P4Segments.lean
下一步 用私库定位对照公开片段，验证错位和跨段替换不能通过。
## P4-002
双库核对五行Lean命题通过。仅私库核底稿5处，拒绝20次替换与5次偏移。
公开复现 python -B -X utf8 engine/p4_check.py
下一步 区分方歌前文、按语与正文，检查同方说明能否借给其他分段。
## P4-003
公开合成与内部本地复核退出0。内部110标题，104歌曰、6加减歌曰、110方前行、57按语起点，831次角色替换不成立。
公开复现 python -B -X utf8 engine/p4_roles.py
下一步 核查6个无登记歌段标题有无漏记，保留证据缺口。
## P4-004
初检误把目录作篇名，区分后私库六处均核，五处邻篇指针一处重见，零迁移。公开仅合成退出0。
公开复现 python -B -X utf8 engine/p4_roles.py
下一步 用Lean验证跨角色引用须保留原始归属，禁止由同方反推同证或同病机。
## P4-005
私库277处引用及1385次替换核对通过，公开仅4处合成。两定理依赖标准propext，一定理无公理。
公开复现 python -B -X utf8 engine/p4_roles.py
下一步 检查方前及按语提出的假设能否增加独立解释，禁止改直接出口。
## P4-006
私库5995标题对中5对新增词位差异，非问答。公开仅合成。P4-004公开CI查询运行中，私库未见push运行。
公开复现 python -B -X utf8 engine/p4_gain.py
下一步 核对实际消费证据与同态异首问，暂不读医案。
## P4-007
两库核对五关表结构通过，空表未读取病例，未开展盲评。
公开复现 核对 engine/P4_BLIND_SCREEN.md 五项
下一步 检查在跑的证据消费及选问比较。
## P4-008
双库退出0，各策略46回执186槽位关联。28处异首选仅3会话，24均缺、4仅固定可答，无法检验排序收益。
公开复现 python -B -X utf8 engine/v1_start.py --check-policy
下一步 增加独立同规则Python核对与证据替换拒绝，回读P4-004 CI。
## P4-009
P4-004公开CI 22项成功。新增双库逐字段对照71例均通过，Y6 N5 U55 C5。
公开复现 python -B -X utf8 engine/v1_start.py --check-consumption
下一步 按真实可用问题和不同首选设计隔离合成排序对照，不回填冻结库。
## P4-010
双库71项对照及六个保持方名的替换拒绝均通过。同步文件仅保留自己一行，历史已核存HANDOFF。
公开复现 python -B -X utf8 engine/v1_start.py --check-consumption
下一步 不造排序答案。下一项按现有声明式包逐规则核对证据消费和停止依据，§156留DSH。
## P4-011
两库 --check-declared 通过。128组合成输入，43规则106个终帧结果，Y46 N7 U53，223槽位关联。
公开复现 python -B -X utf8 engine/v1_start.py --check-declared
下一步 扩至逐步前缀，重点核对未记、冲突和证据首次出现时点。
## P4-012
双库退出0，43规则749个前缀结果，693待补、46命中、10关闭。
逐条加入已登记回答，新增槽位ID只能来自该步，未消费新证时状态和待问键不变。wave1.1 第13条第五条记录才命中。按规则计数，非独立会话，冻结轨迹未见冲突。
下一步 补测已命中后出现冲突及错域反证。
python -B -X utf8 engine/v1_start.py --check-declared
## P4-013
两库退出0，186次同域追加反证转冲突，186次错病程及186次超截止回执不变。
从46个合成命中包中逐个对已用ID构造相反极性的新ID。核对原槽位、撤下目标、澄清键和整张回执。仅重算给定包，未验证交互缓存撤回。
下一步 逐个删证及翻转，检验实际消费与必要性差异。
python -B -X utf8 engine/v1_start.py --check-declared
## P4-014
两库退出0，186次删证都退回待问，186次反转中185关闭，§215能食记录1次仍命中。
bulk-xu042-song215-r215_3 的 oriel-42-note-4 从明确无改成明确有仍命中，删除回到未知，追加反证冲突。这里要求明确记录，不可泛化到其他规则。930个单字段干预含前批558个，不重复累计。
下一步 将§215四态分叉与既有Lean局部证明及实际回执对照。
python -B -X utf8 engine/v1_start.py --check-declared
## P4-015
两库严格编译通过，actual215Known 仅依赖标准 propext。
从实跑包后缀式生成Lean表达式，应用P3Known.guarded。阳明语境、谵语、潮热三项合取成立且能食记录明确有或无，恰为该表达式成立条件。冲突在三值求值前拦截，仅有实跑覆盖。未证明Python转换器或医学读法。
下一步 复核其余规则的正负前件和下一问是否一致，保留独立盲测边界。
python -B -X utf8 engine/v1_start.py --check-declared
## P4-016
双库退出0，43规则178个规则内槽位，169需肯定、8需否定、1需已知。
按规则ID和槽位键去重，未合并不同范围的同词。186次删证后必问被删项，反转结果符合实际式中要求。命令逐项打印required及原始记录ID。
下一步 用实际包生成Lean充要条件，验证全部槽位极性。
python -B -X utf8 engine/v1_start.py --check-declared
## P4-017
两库严格编译退出0，signedGuard0至42逐项检查公理输出，无sorryAx。
首次因未使用化简参数被严格拒绝，按需局部化简通过。proof行映射定理编号与槽序。对任意三值赋值证明Python从实包重建的43个表达式肯定当且仅当对应条件表满足。不证明转换器、临床真实性或冲突层。
下一步 复核每个槽位单独缺失时的下一问和关闭充分条件。
python -B -X utf8 engine/v1_start.py --check-declared
## P4-018
43个关闭充要条件与43个肯定充要条件双库严格编译通过。
closedGuard0至42逐式核对。关闭当且仅当存在明确违反极性的槽位；单纯未记不能充当违反项。已知条件不单独导致关闭。限三值表达式，不含外部冲突处理。
下一步 验证三值待补的精确刻画及不能单问区分的条件。
python -B -X utf8 engine/v1_start.py --check-declared
## P4-019
43条三值分类共129个生成定理通过。357个双缺证包全待补，下一问均为缺失且有方向的条件。
pendingGuard0至42断言未违反又未充分满足时待补。354组双有向，3组有向加已知。有限测试未改默认选问或推断最优。
下一步 直接复算双缺证首问的正反回答并检验停止和继续依据。
python -B -X utf8 engine/v1_start.py --check-declared
## P4-020
双库714分支全过，357继续问另一项、357关闭，未提前命中。
344组答有继续、答无关闭；13组答有关闭、答无继续。follow逐行打印首问ID、回答、结果和下一问。同一规则下反事实复算，不比较策略优劣。
下一步 复核第二问四态和第一问冲突，验证实际用证及澄清键。
python -B -X utf8 engine/v1_start.py --check-declared
## P4-021
双库退出0。第二问明确回答360命中、354关闭。首问和次问各357冲突均暂停，核对两侧证据ID。
第二问未记沿用第一问后待补包，不造未知记录。三组§215允许两种明确回答。仅声明式包重放，不是在线交互验收。
下一步 将验证结果接回问答解释，检查问题来源与具名出口的消费信息。
python -B -X utf8 engine/v1_start.py --check-declared
## P4-022
双库 --check-transfer 退出0，128次引导回放134出口，46声明式回执186证据关联；28处会话完成、18处仍有未记。
使用本轮新算Lean帧缓存和实际guided输入输出。wave1.1 第13条五个ID全齐，其他路线仍缺。只认证声明式链路，其他88出口未计。
下一步 验证未记混合会话中待问与已命中路线严格分离，检查错位反例。
python -B -X utf8 engine/v1_start.py --check-transfer
## P4-023
双库退出0，18个混合会话含48个待问路线位置，均未冒充已签发路线，72个构造替换拒绝。
合成引导回放。false_complete、borrow、wrong_source、duplicate在离线检查器中各拒绝18例，未修改默认入口。仅凭展示与回执相等不能排除两者同时被换。
下一步 检查展示与回执同时替换、整组遗漏能否被独立重建识别。
python -B -X utf8 engine/v1_start.py --check-transfer
## P4-024
双库128会话通过。46张声明式回执各6个联合替换均能通过表面一致检查，回查求值帧拒绝276次。
整组遗漏、双改出处、双改名称、伪造审定、角色替换和版本替换。离线核查依赖本次重算帧，未声称认证外部事实。
下一步 按来源适配器区分剩余88个非声明式出口，明确实际用证可核边界。
python -B -X utf8 engine/v1_start.py --check-transfer
