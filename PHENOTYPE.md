# 统一临床表型空间（研究接口）

源自 v1_registry.py 的 scope_policy 与条件键。运行时从冻结 43、55、15 三路重新检索并检查键集。仅合成输入，局部键不自动跨条传播。以下命令按对应仓库选择。
## P2-001
两端校验退出0。478个键与冻结三路并集相等，455个单家族、23个跨家族同键。219个局部保留，108当前、84时段、40绑定、16跨期、7事件、3辅助、1关系。重名不产生跨范围授权。
私库复现 python -B -X utf8 xu_graph/v1_start.py --check-phenotypes
公开复现 python -B -X utf8 engine/v1_start.py --check-phenotypes
