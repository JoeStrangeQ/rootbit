export type Args = {
"op": bigint;
"a": bigint;
"b": bigint;
"c": bigint;
"d": bigint;
"e": bigint;
"f": bigint;
"g": bigint;
"h": bigint;
"i": bigint;
};
export type Accounts = {"out":string;};
export function encode(args:Args){const data=new Uint8Array(80);const view=new DataView(data.buffer);
{const x=args["op"];
if(typeof x!=="bigint"||x<0n||x>0xffffffffffffffffn)throw RangeError("u64");view.setBigUint64(0,x,true);
}
{const x=args["a"];
if(typeof x!=="bigint"||x<0n||x>0xffffffffffffffffn)throw RangeError("u64");view.setBigUint64(8,x,true);
}
{const x=args["b"];
if(typeof x!=="bigint"||x<0n||x>0xffffffffffffffffn)throw RangeError("u64");view.setBigUint64(16,x,true);
}
{const x=args["c"];
if(typeof x!=="bigint"||x<0n||x>0xffffffffffffffffn)throw RangeError("u64");view.setBigUint64(24,x,true);
}
{const x=args["d"];
if(typeof x!=="bigint"||x<0n||x>0xffffffffffffffffn)throw RangeError("u64");view.setBigUint64(32,x,true);
}
{const x=args["e"];
if(typeof x!=="bigint"||x<0n||x>0xffffffffffffffffn)throw RangeError("u64");view.setBigUint64(40,x,true);
}
{const x=args["f"];
if(typeof x!=="bigint"||x<0n||x>0xffffffffffffffffn)throw RangeError("u64");view.setBigUint64(48,x,true);
}
{const x=args["g"];
if(typeof x!=="bigint"||x<0n||x>0xffffffffffffffffn)throw RangeError("u64");view.setBigUint64(56,x,true);
}
{const x=args["h"];
if(typeof x!=="bigint"||x<0n||x>0xffffffffffffffffn)throw RangeError("u64");view.setBigUint64(64,x,true);
}
{const x=args["i"];
if(typeof x!=="bigint"||x<0n||x>0xffffffffffffffffn)throw RangeError("u64");view.setBigUint64(72,x,true);
}
return data;}
export function instruction(programId:string, accounts:Accounts,args:Args){return {programId,data:encode(args),keys:[
{pubkey:accounts["out"],isSigner:false,isWritable:true},
]};}
export const idl = {
  "format": "rootbit-abi-1",
  "program": "decisions",
  "accounts": [
    {
      "name": "out",
      "signer": false,
      "writable": true,
      "flags": [
        "mut",
        "owned"
      ],
      "address": null,
      "size": 48,
      "fields": [
        {
          "name": "status",
          "offset": 0,
          "type": "u64"
        },
        {
          "name": "p",
          "offset": 8,
          "type": "u64"
        },
        {
          "name": "q",
          "offset": 16,
          "type": "u64"
        },
        {
          "name": "r",
          "offset": 24,
          "type": "u64"
        },
        {
          "name": "s",
          "offset": 32,
          "type": "u64"
        },
        {
          "name": "t",
          "offset": 40,
          "type": "u64"
        }
      ]
    }
  ],
  "inputs": [
    {
      "name": "op",
      "offset": 0,
      "type": "u64"
    },
    {
      "name": "a",
      "offset": 8,
      "type": "u64"
    },
    {
      "name": "b",
      "offset": 16,
      "type": "u64"
    },
    {
      "name": "c",
      "offset": 24,
      "type": "u64"
    },
    {
      "name": "d",
      "offset": 32,
      "type": "u64"
    },
    {
      "name": "e",
      "offset": 40,
      "type": "u64"
    },
    {
      "name": "f",
      "offset": 48,
      "type": "u64"
    },
    {
      "name": "g",
      "offset": 56,
      "type": "u64"
    },
    {
      "name": "h",
      "offset": 64,
      "type": "u64"
    },
    {
      "name": "i",
      "offset": 72,
      "type": "u64"
    }
  ],
  "instructionBytes": 80,
  "pdas": []
} as const;
export function decodeInstruction(data:Uint8Array) {
if(data.byteLength!==80) throw RangeError("decodeInstruction length");
const v=new DataView(data.buffer,data.byteOffset,data.byteLength);
return {
["op"]: v.getBigUint64(0,true),
["a"]: v.getBigUint64(8,true),
["b"]: v.getBigUint64(16,true),
["c"]: v.getBigUint64(24,true),
["d"]: v.getBigUint64(32,true),
["e"]: v.getBigUint64(40,true),
["f"]: v.getBigUint64(48,true),
["g"]: v.getBigUint64(56,true),
["h"]: v.getBigUint64(64,true),
["i"]: v.getBigUint64(72,true),
};}
export function decode_out(data:Uint8Array) {
if(data.byteLength!==48) throw RangeError("decode_out length");
const v=new DataView(data.buffer,data.byteOffset,data.byteLength);
return {
["status"]: v.getBigUint64(0,true),
["p"]: v.getBigUint64(8,true),
["q"]: v.getBigUint64(16,true),
["r"]: v.getBigUint64(24,true),
["s"]: v.getBigUint64(32,true),
["t"]: v.getBigUint64(40,true),
};}
