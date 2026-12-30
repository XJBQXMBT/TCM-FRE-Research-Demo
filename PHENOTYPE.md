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
