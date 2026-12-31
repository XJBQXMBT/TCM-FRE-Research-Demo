"""An unanswered independent branch must not block a structured route."""
from p2_guided import guided

def mixed():
    answers=iter(["未记","1","Y","first","","90","90","event-a","","OK",
                  "1","Y","second","@","100","100","event-a","longstanding_and_currently_present","OK"])
    def read(label):
        return next(answers)
    result=guided(["项背强","久利"],read,lambda *_:None)
    assert next(answers,None) is None
    assert result["stop"]=="unrecorded" and not result["receipts"]
    assert len(result["audit"])==3
    first,a,b=result["audit"]
    assert first["answer"]=="未记" and first["records"]==[]
    assert [x["records"][0]["key"] for x in (a,b)]==[
        "earlier_diarrhea_same_course","currently_persistent_longstanding_diarrhea"]
    item,=result["literature"]
    assert item["item"]=="XU113-108" and item["source"]["clause"]==338
    print("one deferred context; two independent form records; only section 338 shown")

if __name__=="__main__":mixed()
