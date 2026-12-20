import struct
import unittest
from rb.compiler import Compiler
from rb.equiv import compare, validate
from rb.ir import encode
from rb.language import Program, address
from rb.verify import VerificationError, verify


TIMELOCK_OK = """\
program timelock_withdraw
input amount:u64
account authority signer
account vault mut owned balance:u64 unlock_slot:u64
account time clockvar
ensures signed(authority) == 1
ensures time.slot >= vault.unlock_slot
ensures vault.balance + amount == old(vault.balance)
require amount > 0
require time.slot >= vault.unlock_slot
require vault.balance >= amount
prove safe(vault.balance - amount) == 1
vault.balance = vault.balance - amount
accept
"""

TIMELOCK_MISSING_GUARD = """\
program timelock_bad
input amount:u64
account authority signer
account vault mut owned balance:u64 unlock_slot:u64
account time clockvar
ensures time.slot >= vault.unlock_slot
require amount > 0
require vault.balance >= amount
vault.balance = vault.balance - amount
accept
"""

TIMESTAMP_OK = """\
program timestamp_gate
input deadline:u64
account state mut owned count:u64
account time clockvar
ensures time.unix_timestamp <= deadline
ensures state.count == old(state.count) + 1
require time.unix_timestamp <= deadline
require state.count < 18446744073709551615
state.count = state.count + 1
accept
"""

CLOCK_KEY_BYTES = address("SysvarC1ock11111111111111111111111111111111")


def _run_clock_binary(binary: bytes, clock_key: bytes, slot: int, unlock_slot: int, balance: int, amount: int) -> int:
    """Minimal sBPF interpreter for TIMELOCK_OK to verify Clock pubkey rejection."""
    buf = bytearray((3).to_bytes(8, "little"))
    # Account 0: authority (signer, 0 data)
    pos = len(buf)
    buf.extend(bytes(10336))
    buf[pos : pos + 3] = bytes([255, 1, 0])
    buf[pos + 8 : pos + 40] = (1).to_bytes(32, "little")
    # Account 1: vault (mut, owned, 16 bytes: balance + unlock_slot)
    pos = len(buf)
    buf.extend(bytes(10336 + 16))
    buf[pos : pos + 3] = bytes([255, 0, 1])
    buf[pos + 8 : pos + 40] = (2).to_bytes(32, "little")
    buf[pos + 80 : pos + 88] = (16).to_bytes(8, "little")
    buf[pos + 88 : pos + 96] = balance.to_bytes(8, "little")
    buf[pos + 96 : pos + 104] = unlock_slot.to_bytes(8, "little")
    # Account 2: time (clockvar, 40 bytes: slot at offset 0)
    pos = len(buf)
    buf.extend(bytes(10336 + 40))
    buf[pos : pos + 3] = bytes([255, 0, 0])
    buf[pos + 8 : pos + 40] = clock_key
    buf[pos + 80 : pos + 88] = (40).to_bytes(8, "little")
    buf[pos + 88 : pos + 96] = slot.to_bytes(8, "little")
    # Instruction data (amount: u64) + program_id (32 zero bytes) + stack
    buf.extend((8).to_bytes(8, "little"))
    buf.extend(amount.to_bytes(8, "little"))
    buf.extend(bytes(32 + 4096))

    r = [0] * 11
    r[10] = len(buf)
    code = list(struct.iter_unpack("<BBhi", binary[120:]))
    mask = (1 << 64) - 1
    pc = 0
    for _ in range(10000):
        op, ds, off, imm = code[pc]
        d, s = ds & 15, ds >> 4
        pc += 1
        rhs = r[s] if op & 8 else imm & mask
        if op == 0x95:
            return r[0]
        elif op == 0xBF:
            r[d] = r[s]
        elif op == 0xB7:
            r[d] = imm & mask
        elif op == 0x18:
            r[d] = (imm & 0xFFFFFFFF) | ((code[pc][3] & 0xFFFFFFFF) << 32)
            pc += 1
        elif op == 0x05:
            pc += off
        elif op == 0x07 or op == 0x0F:
            r[d] = (r[d] + rhs) & mask
        elif op == 0x17 or op == 0x1F:
            r[d] = (r[d] - rhs) & mask
        elif op in (0x57, 0x5F):
            r[d] = (r[d] & rhs) & mask
        elif op == 0x71:
            r[d] = buf[r[s] + off]
        elif op == 0x79:
            r[d] = int.from_bytes(buf[r[s] + off : r[s] + off + 8], "little")
        elif op == 0x7B:
            buf[r[d] + off : r[d] + off + 8] = r[s].to_bytes(8, "little")
        elif op in (0x15, 0x1D):
            if r[d] == rhs:
                pc += off
        elif op in (0x55, 0x5D):
            if r[d] != rhs:
                pc += off
        elif op in (0x25, 0x2D):
            if r[d] > rhs:
                pc += off
        elif op in (0x35, 0x3D):
            if r[d] >= rhs:
                pc += off
        elif op in (0xA5, 0xAD):
            if r[d] < rhs:
                pc += off
        elif op in (0xB5, 0xBD):
            if r[d] <= rhs:
                pc += off
        else:
            raise AssertionError(f"unexpected opcode {op:#x}")
    raise AssertionError("program did not terminate")


class ClockvarVerifyTests(unittest.TestCase):
    def test_clockvar_slot_proved_with_equivalence(self):
        blob = encode(TIMELOCK_OK)
        prog = Program(blob)
        report = verify(prog)
        self.assertEqual(report["status"], "proved")
        compiler = Compiler(prog)
        binary, _ = compiler.build(verify_all=True)
        eq = compare(blob, compiler, binary)
        self.assertEqual(eq["before"]["status"], "proved")
        self.assertEqual(eq["after"]["status"], "proved")

    def test_clockvar_missing_guard_counterexample(self):
        prog = Program(encode(TIMELOCK_MISSING_GUARD))
        with self.assertRaises(VerificationError) as ctx:
            verify(prog)
        self.assertEqual(ctx.exception.result["status"], "counterexample")

    def test_clockvar_unix_timestamp_proved_with_equivalence(self):
        blob = encode(TIMESTAMP_OK)
        prog = Program(blob)
        report = verify(prog)
        self.assertEqual(report["status"], "proved")
        compiler = Compiler(prog)
        binary, _ = compiler.build(verify_all=True)
        eq = compare(blob, compiler, binary)
        self.assertEqual(eq["before"]["status"], "proved")
        self.assertEqual(eq["after"]["status"], "proved")

    def test_clockvar_rejects_wrong_clock_account_at_runtime(self):
        blob = encode(TIMELOCK_OK)
        compiler = Compiler(Program(blob))
        binary, _ = compiler.build(verify_all=True)
        # Canonical Clock sysvar succeeds when unlocked
        self.assertEqual(
            _run_clock_binary(binary, CLOCK_KEY_BYTES, slot=100, unlock_slot=100, balance=50, amount=10),
            0,
        )
        # Spoofed Clock account (1-bit flip) must be rejected even when slot >= unlock_slot
        spoofed = bytearray(CLOCK_KEY_BYTES)
        spoofed[0] ^= 1
        self.assertNotEqual(
            _run_clock_binary(binary, bytes(spoofed), slot=100, unlock_slot=100, balance=50, amount=10),
            0,
        )

    def test_clockvar_tampered_clock_pubkey_in_elf_fails_equivalence(self):
        blob = encode(TIMELOCK_OK)
        compiler = Compiler(Program(blob))
        binary, _ = compiler.build(verify_all=True)
        first_word = int.from_bytes(CLOCK_KEY_BYTES[:8], "little")
        lo = first_word & 0xFFFFFFFF
        hi = (first_word >> 32) & 0xFFFFFFFF
        pc = next(
            i
            for i in range(len(compiler.insns) - 1)
            if compiler.insns[i][0] == 0x18
            and (compiler.insns[i][4] & 0xFFFFFFFF) == lo
            and (compiler.insns[i + 1][4] & 0xFFFFFFFF) == hi
        )
        tampered = bytearray(binary)
        tampered[120 + 8 * pc + 4] ^= 1
        with self.assertRaisesRegex(ValueError, "entry mismatch"):
            validate(blob, compiler, bytes(tampered))


if __name__ == "__main__":
    unittest.main()
