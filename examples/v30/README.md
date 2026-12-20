# Build a vault and escrow locally

Install the [3.0 compiler](https://rootbit.org/guide.html). In a new workspace, run these commands.

```sh
rootbit template vault myvault
rootbit template escrow myescrow
(cd myvault && rootbit build -o vault.so)
(cd myescrow && rootbit build -o escrow.so)
```

Read the generated `src/main.root` files beside the [vault](../../rb/templates/vault.root) and [escrow](../../rb/templates/escrow.root) sources.

Both examples take little-endian u64 fields `tag` and `amount`. The accounts in order are a signing authority, writable program-owned state, writable custody and external classic SPL token accounts, and the SPL Token program. Supply already initialized state and token accounts. The serialized user fields are kind, authority, value, custody and recipient.

| Template | PDA seeds before bump | Kind | Tag 1 | Tag 2 |
|---|---|---:|---|---|
| Vault | UTF-8 vault, authority key | 43 | Deposit into custody | Withdraw to the authority |
| Escrow | UTF-8 escrow, authority key | 44 | Fund empty escrow | Release all to the stored recipient token account |

The example checks that the state references the custody account, the PDA controls it, and the mints match. The signer authorizes both actions. The escrow is an authority-controlled release, with no timeout or dispute system. Neither template creates accounts or initializes state. They are unaudited teaching programs. Build locally and use test accounts only.

Run `python3 -m unittest discover -s tests -p test_v30.py` from the repository to compare both templates with their explicit implementations at IR and ELF level.
