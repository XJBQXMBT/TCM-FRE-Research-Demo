from v1_live import e
from plan_data import D
INDICES=[0, 4, 8, 12, 16, 20, 24, 28, 32, 36, 40, 44, 48, 52, 56, 60, 64, 68, 72, 76, 80, 84, 88, 92, 96, 100, 104, 108, 112, 116, 120, 124, 128, 132, 135, 138, 141, 144, 145, 147, 150, 151, 153, 156, 159, 162, 166, 170, 174, 177, 180, 183, 187, 191, 194, 197, 198, 199, 200, 201, 202, 203, 206, 210, 214, 218, 222, 225, 229, 230, 233, 236, 239, 242, 245, 248, 251, 254, 257, 260, 263, 268, 274, 280, 285, 290, 295, 299, 303, 307, 313, 317, 320, 324, 329, 332, 335, 341, 349, 353, 357, 362, 367, 370, 373, 376, 388, 399, 401, 403, 405, 407, 409, 410, 413, 414, 418, 422, 424, 425, 426, 427, 428, 429, 434, 438, 441, 444]
DIGEST="7e265465b6d5cb56f14687c23d658c502d671dd03ec8244135008a333d98e9a4"
items={i["name"]:i for i in e.read(D/"catalogue.json")["items"]}
assert len(items)==113
sessions=[]
for wave in [*e.read(D/"release-ledger.json")["waves"],"prior15"]:
    cases=([v["input"] for v in e.read(D/"prior15/独立全15逐问矩阵.json")["sessions"]]
           if wave=="prior15" else e.read(D/"qa"/(wave+".json"))["cases"])
    sessions.extend((f"{wave}.{i}",case) for i,case in enumerate(cases,1))
assert len(sessions)==448 and len(set(INDICES))==len(INDICES)==128
