import struct
import unittest
from rb import ir
from rb.compiler import Compiler
from rb.language import Program, address

TOKEN_2022_OWNER = address("TokenzQdBNbLqP5VEhdkAS6EPFLC1PHnBqCXEpPxuEb")

TLV_HAS_EXT = """\
program tlv_has
account m mint2022
account out mut owned has_fee:u64
out.has_fee = has_extension(m, TransferFeeConfig)
accept
"""

TLV_READ_U64 = """\
program tlv_read
account m mint2022
account out mut owned val:u64
out.val = extension_u64(m, TransferFeeConfig, 0)
accept
"""


def _build_mint2022_data(tlv_tail: bytes) -> bytes:
    """Build a valid Token-2022 Mint account buffer (82 B mint + 83 B pad + AccountType::Mint=1 + TLV)."""
    data = bytearray(166)
    data[45] = 1  # Mint::is_initialized = true
    data[165] = 1  # AccountType::Mint = 1
    data.extend(tlv_tail)
    return bytes(data)


def _tlv_record(ext_id: int, payload: bytes, declared_len: int | None = None) -> bytes:
    length = len(payload) if declared_len is None else declared_len
    return struct.pack("<HH", ext_id, length) + payload


def _run_mint2022_binary(binary: bytes, mint_data: bytes) -> tuple[int, int]:
    """Minimal sBPF interpreter for 2-account (mint2022, out:u64) TLV programs."""
    buf = bytearray((2).to_bytes(8, "little"))
    # Account 0: m (mint2022)
    pos = len(buf)
    padded_mint = 8 * ((len(mint_data) + 7) // 8)
    buf.extend(bytes(10336 + padded_mint))
    buf[pos : pos + 3] = bytes([255, 0, 0])
    buf[pos + 8 : pos + 40] = (1).to_bytes(32, "little")
    buf[pos + 40 : pos + 72] = TOKEN_2022_OWNER
    buf[pos + 80 : pos + 88] = len(mint_data).to_bytes(8, "little")
    buf[pos + 88 : pos + 88 + len(mint_data)] = mint_data
    # Account 1: out (mut, owned, 8 bytes)
    out_pos = len(buf)
    buf.extend(bytes(10336 + 8))
    buf[out_pos : out_pos + 3] = bytes([255, 0, 1])
    buf[out_pos + 8 : out_pos + 40] = (2).to_bytes(32, "little")
    buf[out_pos + 80 : out_pos + 88] = (8).to_bytes(8, "little")
    # Instruction data (0 bytes) + program_id (32 zero bytes) + stack
    buf.extend((0).to_bytes(8, "little"))
    buf.extend(bytes(32 + 4096))

    r = [0] * 11
    r[10] = len(buf)
    code = list(struct.iter_unpack("<BBhi", binary[120:]))
    mask = (1 << 64) - 1
    pc = 0
    for _ in range(20000):
        op, ds, off, imm = code[pc]
        d, s = ds & 15, ds >> 4
        pc += 1
        rhs = r[s] if op & 8 else imm & mask
        if op == 0x95:
            out_val = int.from_bytes(buf[out_pos + 88 : out_pos + 96], "little")
            return r[0], out_val
        elif op == 0xBF:
            r[d] = r[s]
        elif op == 0xB7:
            r[d] = imm & mask
        elif op == 0x18:
            r[d] = (imm & 0xFFFFFFFF) | ((code[pc][3] & 0xFFFFFFFF) << 32)
            pc += 1
        elif op == 0x05:
            pc += off
        elif op in (0x07, 0x0F):
            r[d] = (r[d] + rhs) & mask
        elif op in (0x17, 0x1F):
            r[d] = (r[d] - rhs) & mask
        elif op in (0x57, 0x5F):
            r[d] = (r[d] & rhs) & mask
        elif op == 0x71:
            r[d] = buf[r[s] + off]
        elif op == 0x69:
            r[d] = int.from_bytes(buf[r[s] + off : r[s] + off + 2], "little")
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


class TestTlvUnknownExtensions(unittest.TestCase):
    def test_tlv_assembly_skips_unknown_ids_with_bounds_intact(self):
        c = Compiler(Program(ir.encode(TLV_HAS_EXT)))
        _, asm = c.build()
        self.assertNotIn("if r4 > 27 goto error_7", asm)
        self.assertIn("if r3 < 4 goto error_7", asm)
        self.assertIn("if r3 < r4 goto error_7", asm)
        self.assertIn("if r5 == 0 goto error_7", asm)

    def test_runtime_skips_unknown_extension_and_finds_following_known_extension(self):
        has_bin, _ = Compiler(Program(ir.encode(TLV_HAS_EXT))).build()
        read_bin, _ = Compiler(Program(ir.encode(TLV_READ_U64))).build()

        # Unknown extension ID 99 (12 bytes) followed by TransferFeeConfig (ID 1, 8-byte payload)
        tlv = _tlv_record(99, b"\xaa" * 12) + _tlv_record(1, (0x123456789ABCDEF0).to_bytes(8, "little"))
        mint = _build_mint2022_data(tlv)

        status, has_fee = _run_mint2022_binary(has_bin, mint)
        self.assertEqual((status, has_fee), (0, 1))

        status, val = _run_mint2022_binary(read_bin, mint)
        self.assertEqual((status, val), (0, 0x123456789ABCDEF0))

    def test_runtime_unknown_extension_only_returns_absent(self):
        has_bin, _ = Compiler(Program(ir.encode(TLV_HAS_EXT))).build()
        mint = _build_mint2022_data(_tlv_record(99, b"\xbb" * 8))
        status, has_fee = _run_mint2022_binary(has_bin, mint)
        self.assertEqual((status, has_fee), (0, 0))

    def test_runtime_rejects_truncated_and_overflowing_tlv_records(self):
        has_bin, _ = Compiler(Program(ir.encode(TLV_HAS_EXT))).build()

        # Truncated header: 2-byte non-zero extension ID with missing 2-byte length
        truncated_mint = _build_mint2022_data(struct.pack("<H", 99))
        status, _ = _run_mint2022_binary(has_bin, truncated_mint)
        self.assertEqual(status, 7)

        # Declared payload length (32) exceeds remaining bytes (4)
        overflow_mint = _build_mint2022_data(_tlv_record(99, b"\x00" * 4, declared_len=32))
        status, _ = _run_mint2022_binary(has_bin, overflow_mint)
        self.assertEqual(status, 7)

    def test_runtime_repeated_extensions_and_step_limit(self):
        read_bin, _ = Compiler(Program(ir.encode(TLV_READ_U64))).build()
        has_bin, _ = Compiler(Program(ir.encode(TLV_HAS_EXT))).build()

        # Repeated TransferFeeConfig returns first match cleanly
        repeated = _tlv_record(1, (111).to_bytes(8, "little")) + _tlv_record(1, (222).to_bytes(8, "little"))
        status, val = _run_mint2022_binary(read_bin, _build_mint2022_data(repeated))
        self.assertEqual((status, val), (0, 111))

        # 28 unknown records exceed the bounded 28-step traversal budget and fail with status 7
        too_many = _tlv_record(99, b"") * 28
        status, _ = _run_mint2022_binary(has_bin, _build_mint2022_data(too_many))
        self.assertEqual(status, 7)


if __name__ == "__main__":
    unittest.main()
