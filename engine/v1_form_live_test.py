from unittest.mock import patch
from contextlib import redirect_stdout
from io import StringIO
from trace_console import render,explain
from v1_live import live
lines=["F","/","F","1","U"]
for i,sign in enumerate("YYYNN"):
    row=["1",sign,"","@" if i else "","100" if i else "75","103" if i else "78","event1" if not i else ":1",""]
    if i==0:lines+=["F",*row,"cancel"]
    if i:lines+=["F",*row[:-2],"wrong","","OK"]
    lines+=["F",*row,"OK"]
buf=StringIO()
with patch("builtins.input",side_effect=lines),redirect_stdout(buf):
    live(["--frame","100","115","心下满"],render,explain)
text=buf.getvalue()
assert text.count("须绑定同次下法和复核")==4
for part in ["已取消","未记，仍待补","未确认","须绑定同次下法","半夏泻心汤","已登记记录 5"]:
    assert part in text,part
print("interactive form 149: cancel, unknown, refused wrong event, five accepted")
