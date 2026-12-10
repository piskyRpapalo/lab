import base64, json, hashlib, sys, pathlib, binascii

def pack(raw):
    return {"size":len(raw),"sha256":hashlib.sha256(raw).hexdigest(),
            "base64":base64.b64encode(raw).decode("ascii")}

def verify(record):
    try:
        raw = base64.b64decode(record["base64"], validate=True)
        return pack(raw) == record
    except (ValueError,TypeError,KeyError,binascii.Error):
        return False

if __name__ == "__main__":
    files = ("tagged.txt","tagged.struct","control.struct")
    data = {n:pack(pathlib.Path(n).read_bytes()) for n in files}
    wire = json.dumps(data,sort_keys=True,ensure_ascii=True)
    parsed = json.loads(wire)
    assert all(verify(parsed[n]) for n in files)
    assert parsed["tagged.struct"]["size"] == 118
    assert parsed["control.struct"]["size"] == 0
    original = pathlib.Path("tagged.struct").read_bytes()
    for changed in (original.replace(b'    "',b' "',1), original.rstrip(b"\n"), original.replace(b"\n",b"\r\n")):
        record=dict(parsed["tagged.struct"],base64=pack(changed)["base64"])
        assert not verify(record)
    print(wire)
    print("roundtrip=3/3 mutation_rejected=3/3",file=sys.stderr)
