"""Mirror only explicit reference fields of public5355 and multi085."""
def reference(route,q):
    b=q.get("binding") or {}
    key=q["key"]
    if route=="XU113-055-scoped-v1" and key!="song158_first_completed_purgation":
        return b.get("first_completed_purge")
    if route=="XU113-091-multi-history-v1" and key!="song163_first_actual_purge":
        early=key in ("song163_repeat_actual_purge","song163_independent_taiyang_before",
                      "song163_exterior_still_before_purges")
        return b.get("first_actual_purge" if early else "repeat_actual_purge")

def matches(route,q,record):
    ref=reference(route,q)
    if not ref:return True
    if record["ref"]!=ref:return False
    if q["key"]=="song163_repeat_actual_purge":
        return bool(record["assessment"]) and record["assessment"]!=ref
    return True
