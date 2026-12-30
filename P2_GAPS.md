# 统一表型接管与条件定位缺口

P2-020 原79键已分层。41项位置待审，4项跨条草稿，5项仅解释，29项需事件、身份、关系或读法证据。分层不构成全部走通。第25条组号允许唯一推得，不强制显式选组。

P2-019 分出14个独立记录或时间关系键，余15项待分层。未将临床记录要求当作原文直接事实。

P2-018 在 33 项中查得 4 项跨条前评定位，余 29 项待分层。§12 的前评不等于 §34 的当前表现。

P2-017 新增41项位置待审，不提升为医学授权。余33项待定位、5项仅解释。以下原始分账依据 P2-015。公开受测代码 04d98e99bc8e252186c7dc6af45591a5274c5c6d，[独立 Linux 运行 14/14](https://github.com/XJBQXMBT/TCM-FRE-Research-Demo/actions/runs/52755094891)。增量核验程序只在私库，定位依赖本机冻结材料。公开库可复验入口与原有路径。

478 键中 399 键至少有一个条件位置。下表列出尚无直接条件位置的 79 键。5 键有解释性位置，74 键待定位。路线来自历史问题或辅助键归属，不能据此认定原文明确写出该条件。代码 15、55 表示适配器家族，不是条号。

## 分工建议

- DSH 可先核对 15 路适配器的键与原生字段，区分原词、联合条件、派生事件和审核所需的额外证据。
- DOT 可独立核对 55 路的关系与时间跨度。注意原文“后”不能单独证明特定剂次和观察身份。双方均不得上传受限文本。
- 每条交回 key、route、版本、条号、列、起止偏移、角色、证据缺口及一个交换事件或否定的反例。保留多读法。不得据同名或共现自动批准映射。
- 以 [表型接管指南](PHENOTYPE.md) 复现。新工作从本人独立分支开始，不改他人分支。冻结盲卷不进入模型开发与测试。自动核验不替代医学审批。

|条件键|家族|缺口|可查路线|
|---|---|---|---|
|F_before_L|15|需独立记录 · 潮热与微利的先后|104|
|H_before_selected_A|15|需独立记录 · 实服与所选复评的先后|104|
|actual_afternoon_tidal_fever|15|位置待审|104|
|actual_emesis_procedure|55|需独立记录 · 实吐法事件|r76_5, r76_7, r76_8|
|actual_ingestion_xiaochaihu|15|需独立记录 · 实服凭据，许可不能代填|104|
|actual_mild_diarrhea|15|位置待审|104|
|actual_other_purge|15|位置待审|149|
|actual_purgation|15|位置待审|034|
|actual_purgation_procedure|55|需独立记录 · 实际下法事件|r107_1-relative-before-source-v1, r147_2-actual-distinct-chain-relative-v1, r76_5, r76_7, r76_8, r79_1-bound-study, r80_1-bound-study|
|actual_sweating_procedure|55|需独立记录 · 实际施汗事件|r147_2-actual-distinct-chain-relative-v1, r70_4-bound-study, r76_5, r76_7, r76_8|
|cold_aversion|15|§12 前评→§34，局部草稿|034|
|current_group_malaria_like|15|位置待审|025|
|dyspnea|15|位置待审|034|
|early_diarrhea|15|位置待审|315|
|emesis_precedes_assessment|55|需独立记录 · 吐法先于评估|r76_5, r76_7, r76_8|
|fever|15|§12 前评→§34，局部草稿|034|
|followup_diarrhea_relative|15|位置待审|159|
|gancao_ginger_actually_administered|15|仅解释|r29_4|
|generic_xiexin_actually_ingested|15|位置待审|159|
|guizhi_actually_ingested|15|仅解释|r29_2, r29_4|
|guizhi_surface_intent|15|仅解释|r29_2, r29_4|
|hard|15|位置待审|233|
|honey_text|15|位置待审|233|
|independent_chest_bind|15|位置待审|131|
|independent_post_purge_review|15|事件后独立复核|149|
|initial_decoction_followup|15|首剂复评身份|159|
|initial_decoction_ingested|15|位置待审|159|
|initial_diarrhea_persists|15|位置待审|159|
|initial_epigastric_pi_hard|15|位置待审|159|
|initial_shanghan_context|15|位置待审|159|
|judgment|15|位置待审|233|
|lizhong_actually_given|15|位置待审|159|
|lizhong_followup|15|理中后复评身份|159|
|nasal_noise|15|§12 前评→§34，局部草稿|034|
|observed_heavy_sweat_after_ingestion|15|位置待审|025|
|observed_spontaneous_sweat_event|55|需独立记录 · 实见自汗，非施汗|r165_1-bound-study|
|onset_of_same_literary_course|55|需独立记录 · 同程起病锚点|r107_1-relative-before-source-v1, r135_1-same-site-study, r146_1-relative-stage-v1, r147_2-actual-distinct-chain-relative-v1|
|other_purge_after_xiexin|15|位置待审|159|
|other_purge_followup|15|他药下后复评身份|159|
|persistent_diarrhea|15|位置待审|034|
|persisting_diarrhea|15|位置待审|315|
|pig_heading|15|位置待审|233|
|pig_material|15|位置待审|233|
|post_dose_review|15|同剂后评身份|315|
|post_purge_diarrhea_persists|15|位置待审|159|
|post_purge_epigastric_full|15|位置待审|149|
|post_purge_epigastric_hard|15|双读法鉴别项，非明文不硬|149|
|post_purge_epigastric_pain|15|位置待审|149|
|previous_assessment_anchor|15|前评身份|034|
|prior_actual_treatment|15|真实前治，文献不能代证|315|
|prior_guizhi_actual_ingestion|15|位置待审|025|
|pulse_absent|15|位置待审|315|
|pulse_capture|15|同次采察身份|315|
|purgation_precedes_assessment|55|需独立记录 · 下法先于评估|r107_1-relative-before-source-v1, r147_2-actual-distinct-chain-relative-v1, r76_5, r76_7, r76_8, r79_1-bound-study, r80_1-bound-study|
|rapid_irregular_pulse|15|位置待审|034|
|reversal|15|位置待审|315|
|same_assessment_flexible_spasm_appearance|15|位置待审|131|
|same_assessment_neck_stiffness|15|位置待审|§131|
|same_day_actual_attack|15|逐次实见发作|025|
|same_dose_full_limb_cold_resolved|15|仅解释|r29_4|
|same_dose_hands_still_cold|15|仅解释|§29|
|selected_pair_attack_identity|15|发作对身份|025|
|selected_posterior_assessment|15|需独立记录 · 所选复评身份|104|
|selected_same_day_attack_group|15|同日发作组身份|025|
|self_sweat|15|位置待审|034, 233|
|shaoyin_attested|15|位置待审|315|
|solar_context|15|位置待审|034|
|sweat_observation_precedes_assessment|55|需独立记录 · 自汗先于评估|r165_1-bound-study|
|sweat_precedes_assessment|55|需独立记录 · 施汗先于评估|r70_4-bound-study, r76_5, r76_7, r76_8|
|sweating|15|位置待审|034|
|sweating_before_purgation|55|需独立记录 · 施汗先于下法|r147_2-actual-distinct-chain-relative-v1|
|taiyang_wind_context|15|§12 前评→§34，局部草稿|034|
|urge|15|位置待审|233|
|urine|15|位置待审|233|
|yangming|15|位置待审|233|
|原病实见复作|15|劳复联合解释 · 复作观察|393|
|大病实际好转|15|位置待审|393|
|实际劳作|15|劳复联合解释 · 独立事件|393|
|独立劳作关联|15|劳复联合解释 · 关联另证|393|
