import sqlite3, tempfile, pathlib
key = ("demo-user", "JL-06", 3)
sample = dict(summary="人「閉じた後に迷う」 AI「B案の条件02に戻す？」",
              decision="架空PO「保留」", next="段落が消えたらどうする？",
              harness="次回は対象の案を先に確認する案", raw="非同意の全文")
product = ("summary", "decision", "next")
allowed = product + ("harness",)
def save(db, consent, fields, data):
    if consent is not True or not fields or set(fields)-set(allowed):
        return
    with db:
        db.executemany("insert into notes values(?,?,?,?,?)",
                       [(*key,f,data[f]) for f in fields])
def resume(db,k):
    return dict(db.execute("select field,value from notes where person=? and item=? and edition=?",k))
with tempfile.TemporaryDirectory(dir=pathlib.Path(__file__).resolve().parent) as folder:
    path=pathlib.Path(folder)/"test.db"
    db=sqlite3.connect(path)
    db.execute("create table notes(person,item,edition,field,value)")
    for flag in (False,None):
        save(db,flag,product,sample)
    save(db,True,("raw",),sample)
    assert db.total_changes==0
    save(db,True,product,sample)
    save(db,False,product,dict(sample,decision="採用"))
    save(db,False,("harness",),sample)
    assert db.total_changes==3
    db.close()
    db=sqlite3.connect(path)
    assert resume(db,key)=={f:sample[f] for f in product}
    save(db,True,("harness",),sample)
    db.close()
    db=sqlite3.connect(path)
    assert resume(db,key)=={f:sample[f] for f in allowed}
    for k in [("other","JL-06",3),("demo-user","JL-05",3),("demo-user","JL-06",2)]:
        assert not resume(db,k)
    db.close()
print("PASS 0 -> 3 -> 3 -> 4 / reopen twice / isolation")
