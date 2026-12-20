# Shared benchmark contract

Independent programs. Program IDs are 32 repeats of byte 42 for counter (3qbR1eZRqXUWroWKKYhbDmR3FfqTHfqSU8zZSxtANzYh), 43 for vault (3uWi9x2SRpmjztkpkr2WWeBoVq3exjXG2YfDWLvm8KsQ), 44 for escrow (3yS1JFVT284y8z1LC9MRoWxZjzFrdoD5axKsZiyMsfC7). Aligned input ABI, sBPFv3. Preprovisioned PDA and token accounts. No creation is measured.

Instruction bytes exactly 16. First eight bytes are little-endian u64 tag (use Anchor custom discriminator). Second eight bytes are LE u64 amount > 0. Each account below must be distinct. Reject extra or missing accounts and any invalid required permissions. Additional writable or signer privilege is OK. Failures may use different error numbers.

1. authority, must sign. Use a normal wallet with zero data in fixtures, distinct from fee payer.
2. state, writable, owned by this program, exact size 48 (counter) or 112 (vault/escrow). First 8 bytes are LE u64 type = 42/43/44 respectively. Then authority pubkey at 8, must equal account 1. LE u64 value at 40. For vault/escrow the stored custody token account pubkey is at 48, recipient token account pubkey at 80 (unused in vault). PDA canonical find_program_address with two seeds [ASCII program name "counter"/"vault"/"escrow", authority pubkey], current program ID. Validate canonical PDA on every instruction.
3. custody (only vault, escrow), writable. Key must equal state.custody. Token authority field at 32 must equal state PDA.
4. external (only vault, escrow), writable, differs from custody. Token authority field must equal authority signer except on escrow release, where external key must equal state.recipient instead.
5. token program (only vault, escrow), must equal classic TokenkegQfeZyiNwAJbNbGKPFXCWuBvf9Ss623VQ5DA. Accounts 3 and 4 must both be owned by this program (Tokenkeg), size 165, initialized state byte at 108 == 1, same mint bytes at 0. All transfers via actual SPL Token Transfer (opcode 3 + amount LE64). No mint account.

- Counter tag 1 increment by amount with checked u64 addition.
- Vault tag 1 deposit. Checked add to state.value, CPI external -> custody with signer authority.
- Vault tag 2 withdraw. Checked subtract from state.value, CPI custody -> external with state PDA signing.
- Escrow tag 1 fund. Require value == 0, set value to amount, CPI external -> custody with signer authority.
- Escrow tag 2 release. Require value == amount, set value to 0, CPI custody -> precommitted recipient external, state PDA signing. Still require depositor signature. Can be funded again.

Only these tags are valid for each program. All checks before token transfer. Preserve unrelated fields, enforce CPI success and atomic failure. No logs required. Escrow is a basic depositor-approved conditional payment demonstration with preconfigured recipient. This benchmark omits timeouts, cancellation and account setup.
