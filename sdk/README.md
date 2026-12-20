# Rootbit TypeScript client

Generate [TypeScript](finance.ts) and a [Rootbit IDL](finance.json) from the same program.

```sh
python3 rootbit.py --emit ts compare/full.root -o sdk/finance.ts
python3 rootbit.py --emit idl compare/full.root -o sdk/finance.json
```

Use an ES2020 target. The generated client uses bigint for u64 and has no runtime dependencies. This example encodes a rent transition.

```ts
import { instruction, decodeInstruction, decode_out } from './finance';

export function rent(programId: string, out: string, accountData: Uint8Array) {
  const ix = instruction(programId, {out}, {
    op:11n, a:1000n, b:0n, c:2000n, d:8n, e:1n, f:2n, g:0n, h:0n, i:0n
  });
  return {ix, args:decodeInstruction(ix.data), state:decode_out(accountData)};
}
```

Readers require the exact declared length and support byte subviews. Check account address and ownership before decoding untrusted data. The returned instruction uses string addresses. Signing and transport belong to the caller. The IDL describes Rootbit wire layouts, including field offsets and ordered accounts.

To inspect a local fixture use `python3 rootbit.py debug compare/full.root sdk/rent.json --compact-errors --case 0 --line 6`. Case indices start at zero. The line filter selects trace steps while the state and instruction counts cover the whole invocation. Local counts are distinct from LiteSVM CU.
