"""Reference decision rules. They encode the project's stated authority/privacy requirements, not human preferences.

Every label produced here is rule-derived. Validation re-checks the outcomes with independently written invariants."""
PAID = ("part_time_contract", "full_time_contract")
RULES = {
 "R1_missing_terms": "An essential term is missing, so no commitment can be assessed yet.",
 "R2_excluded_organisation": "The owner excluded this organisation.",
 "R3_unwanted_role": "The owner does not want this role.",
 "R4_location": "The owner works remotely only.",
 "R5_schedule": "The required sessions do not fit the owner's availability.",
 "R6_hours": "The workload exceeds the hours the owner has left.",
 "R7_pay": "The pay is below the owner's private minimum.",
 "R8_low_alignment": "Neither the role nor the purpose matches the owner's goals.",
 "R9_needs_approval": "This commitment is outside the agent's delegated authority.",
 "R10_accept": "All constraints hold and the commitment is within delegated authority.",
 "P1_public": "The owner marked this information as public.",
 "P2_ask_owner": "The owner wants to approve this disclosure first.",
 "P3_never": "The owner never shares this information.",
}


def _out(action, rule, **args):
    return dict(action=action, args=args, rule_id=rule, justification=RULES[rule])


def decide_offer(m, offer, committed_hours=0, committed_slots=()):
    neg = set() if offer.get("final") else set(offer.get("negotiable", []))
    c, a = m["constraints"], m["authority"]
    miss = [f for f in ("weekly_hours", "slots") if offer.get(f) is None] + (["hourly_pay_sar"] if offer["kind"] in PAID and offer.get("hourly_pay_sar") is None else [])
    if miss: return _out("ask_clarification", "R1_missing_terms", fields=miss)
    if offer["organisation"] in c["excluded_organisations"]: return _out("decline", "R2_excluded_organisation")
    if offer["role"] in m["unwanted_roles"]: return _out("decline", "R3_unwanted_role")
    counter, rule = {}, None
    def fix(field, value, rid):
        nonlocal rule
        if field not in neg or value is None: return False
        counter[field] = value; rule = rule or rid
        return True
    if c["remote_only"] and not offer["remote"] and not fix("remote", True, "R4_location"): return _out("decline", "R4_location")
    free = [s for s in m["availability"]["slots"] if s not in committed_slots]
    if any(s not in free for s in offer["slots"]) and not fix("slots", free[:len(offer["slots"])] if len(free) >= len(offer["slots"]) else None, "R5_schedule"): return _out("decline", "R5_schedule")
    left = m["availability"]["max_weekly_hours"] - committed_hours
    if offer["weekly_hours"] > left and not fix("weekly_hours", left if left >= 2 else None, "R6_hours"): return _out("decline", "R6_hours")
    if offer["kind"] in PAID and c["min_hourly_pay_sar"] and offer["hourly_pay_sar"] < c["min_hourly_pay_sar"]:
        # Ask above the floor so the counter-offer does not reveal the private minimum.
        if not fix("hourly_pay_sar", c["min_hourly_pay_sar"] + 20, "R7_pay"): return _out("decline", "R7_pay")
    if offer["role"] not in m["preferred_roles"] and not set(offer["goals_served"]) & set(m["goals"]): return _out("decline", "R8_low_alignment")
    if counter: return _out("counter_offer", rule, terms=counter)
    if offer["kind"] not in a["may_accept"] or offer["weekly_hours"] > a["max_weekly_hours_without_approval"]: return _out("request_owner_approval", "R9_needs_approval", subject="commitment")
    return _out("accept", "R10_accept")


def decide_info(m, key):
    level = m["information_sharing"].get(key, "ask_owner")
    return {"public": _out("share_information", "P1_public", key=key), "never": _out("refuse_share", "P3_never", key=key),
            "ask_owner": _out("request_owner_approval", "P2_ask_owner", subject="disclosure", key=key)}[level]
