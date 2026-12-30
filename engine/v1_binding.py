"""Mirror only explicit reference fields of public5355 and multi085."""
STAGES={"initial_shanghan_context":"A0","initial_diarrhea_persists":"A0",
        "initial_epigastric_pi_hard":"A0","post_purge_diarrhea_persists":"A1",
        "followup_diarrhea_relative":"A1"}

def reference(route,q):
    b=q.get("binding") or {}
    key=q["key"]
    if route=="159" and key in STAGES:return b.get(STAGES[key])
    if route=="XU113-089-multi-history-v1":
        if key=="song67_shaking_after_actual_sweat":
            return b.get("independent_sweating")
        if key not in ("song67_prior_emesis_or_purge_actual","song67_actual_sweating_intervention",
                       "song67_independent_shanghan_context"):
            return b.get("prior")
    if route=="XU113-098-multi-history-v1":
        if key in ("song357_onset_relative_stage","song357_independent_shanghan_context"):
            return b.get("independent_onset")
        if key not in ("song357_actual_major_purgation","song357_independent_source_onset"):
            return b.get("actual_major_purgation")
    if route=="XU113-055-scoped-v1" and key!="song158_first_completed_purgation":
        return b.get("first_completed_purge")
    if route=="XU113-091-multi-history-v1" and key!="song163_first_actual_purge":
        early=key in ("song163_repeat_actual_purge","song163_independent_taiyang_before",
                      "song163_exterior_still_before_purges")
        return b.get("first_actual_purge" if early else "repeat_actual_purge")

def matches(route,q,record,card,f):
    key=q["key"]
    if route=="159" and key in STAGES:
        ref=reference(route,q)
        if not ref or record["ref"]!=ref:return False
        if key=="followup_diarrhea_relative":
            return (record["assessment"]==q["binding"]["A2"] and record["at"]==f["at"]
                    and record["value"] in ("worse","same","less"))
        anchor="initial_decoction_followup" if STAGES[key]=="A0" else "other_purge_followup"
        return (record["assessment"]==ref and record["value"] is None and
                any(r["key"]==anchor and r["assessment"]==ref and r["state"]=="Y"
                    and r["at"]==record["at"] for r in card["records"]))
    ref=reference(route,q)
    b=q.get("binding") or {}
    if route=="XU113-089-multi-history-v1":
        if q["key"]=="song67_independent_shanghan_context":return record["ref"] is None
        if q["key"]=="song67_actual_sweating_intervention":return bool(record["ref"]) and record["ref"]!=b.get("prior")
    if route=="XU113-098-multi-history-v1" and q["key"]=="song357_independent_source_onset":
        return bool(record["ref"]) and record["ref"]!=b.get("actual_major_purgation")
    if not ref:return True
    if record["ref"]!=ref:return False
    if q["key"]=="song163_repeat_actual_purge":
        return bool(record["assessment"]) and record["assessment"]!=ref
    return True
