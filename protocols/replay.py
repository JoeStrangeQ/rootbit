"""Replay simultaneous mainnet SOL/USD and Clock snapshots in a private VM."""
import base64,json,subprocess,struct,tempfile
from pathlib import Path

here=Path(__file__).resolve().parent
feed=bytes.fromhex("ef0d8b6fda2ceba41da15d4095d1da392a0d2f8ed0c6c7bc0f4cfac8c280b56d")
with tempfile.TemporaryDirectory() as tmp:
    for name in ["stale","fresh"]:
        result=json.loads((here/(name+".json")).read_text())["result"]
        price,clock=result["value"]
        assert price["owner"]=="rec5EKMGg6MxZYaMdyBfgwp4d5rB9T1VQH5pJv5LtFJ"
        assert clock["owner"]=="Sysvar1111111111111111111111111111111111111"
        data,time=[base64.b64decode(x["data"][0],validate=True) for x in (price,clock)]
        assert len(data)==134 and data[41:73]==feed and len(time)==40
        slot=struct.unpack_from("<Q",time)[0]
        assert slot==result["context"]["slot"]
        age=struct.unpack_from("<q",time,32)[0]-struct.unpack_from("<q",data,93)[0]
        assert (0<=age<=20)==(name=="fresh")
        (Path(tmp)/name).write_bytes(time+data)
        print(name,slot,age,flush=True)
    subprocess.run(["cargo","+stable","run","--locked","--manifest-path","../defi/harness/Cargo.toml","--example","oracle","--",tmp],cwd=here,check=True)
