/** Adapt any generated Rootbit instruction to Solana clients without RPC or signing. */
export type WireInstruction = {
  programId: string
  keys: readonly { pubkey: string; isSigner: boolean; isWritable: boolean }[]
  data: Uint8Array
}

export function toWeb3<Key, Data extends Uint8Array>(
  ix: WireInstruction, PublicKey: new (address: string) => Key,
  buffer: (bytes: Uint8Array) => Data
) {
  return {
    programId: new PublicKey(ix.programId),
    keys: ix.keys.map(({pubkey, isSigner, isWritable}) => ({
      pubkey: new PublicKey(pubkey), isSigner, isWritable
    })),
    data: buffer(ix.data.slice())
  }
}

export function toKit<Address extends string>(ix: WireInstruction, address: (s: string) => Address) {
  return {
    programAddress: address(ix.programId),
    accounts: ix.keys.map(({pubkey, isSigner, isWritable}) => ({
      address: address(pubkey),
      role: (Number(isSigner) * 2 + Number(isWritable)) as 0 | 1 | 2 | 3
    })),
    data: ix.data.slice()
  }
}

/** Require the expected program owner and address before decoding a fetched account. */
export function decodeOwned<T>(
  expected: { address: string; owner: string },
  account: { address: string; owner: string; data: Uint8Array } | null,
  decode: (data: Uint8Array) => T
): T {
  if (!account || !expected.address || !expected.owner ||
      account.address !== expected.address || account.owner !== expected.owner)
    throw new Error('Unexpected Rootbit account or owner')
  return decode(account.data)
}
