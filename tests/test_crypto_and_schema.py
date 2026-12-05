"""针对解密模块、列位置配置与 build_review 纯函数的单元测试。"""
from __future__ import annotations

import json
import sys
import tempfile
import types
import unittest
from pathlib import Path
from unittest import mock

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "scripts"))

import build_review  # noqa: E402

try:
    import decrypt_configs  # noqa: E402
except ImportError:
    decrypt_configs = None

try:
    from Crypto.Cipher import AES as _PYCRYPTO_AES  # type: ignore
    HAS_PYCRYPTODOME = True
except Exception:
    _PYCRYPTO_AES = None
    HAS_PYCRYPTODOME = False

COLUMN_POSITIONS_PATH = REPO_ROOT / "reference" / "column_positions.json"


def _make_fake_crypto_modules(decrypt_fn=None) -> dict[str, types.ModuleType]:
    """构造最小伪造 Crypto.Cipher 模块，用于在纯标准库下测试 decrypt_bytes 逻辑。"""
    crypto_pkg = types.ModuleType("Crypto")
    cipher_mod = types.ModuleType("Crypto.Cipher")

    class _FakeCipher:
        def decrypt(self, data: bytes) -> bytes:
            return decrypt_fn(data) if decrypt_fn is not None else data

    class _FakeAES:
        MODE_CBC = 2

        @staticmethod
        def new(key: bytes, mode: int, iv: bytes) -> _FakeCipher:
            return _FakeCipher()

    cipher_mod.AES = _FakeAES  # type: ignore[attr-defined]
    crypto_pkg.Cipher = cipher_mod  # type: ignore[attr-defined]
    return {"Crypto": crypto_pkg, "Crypto.Cipher": cipher_mod}


class TestDecryptConfigs(unittest.TestCase):
    """测试 scripts/decrypt_configs.py 的常量、PKCS7 去填充与解密校验。"""

    def setUp(self) -> None:
        if decrypt_configs is None:
            self.fail("scripts/decrypt_configs.py 尚未就绪，无法导入 decrypt_configs")

    def test_crypto_constants(self) -> None:
        self.assertIsInstance(decrypt_configs.KEY, bytes)
        self.assertIsInstance(decrypt_configs.IV, bytes)
        self.assertEqual(len(decrypt_configs.KEY), 32)
        self.assertEqual(len(decrypt_configs.IV), 16)
        self.assertEqual(decrypt_configs.HEADER_SKIP, 48)

    def test_unpad_pkcs7_valid(self) -> None:
        # 1 字节填充
        self.assertEqual(decrypt_configs.unpad_pkcs7(b"a" * 15 + b"\x01"), b"a" * 15)
        # 4 字节填充
        body = b'{"a": 1}1234'
        self.assertEqual(decrypt_configs.unpad_pkcs7(body + b"\x04" * 4), body)
        # 16 字节整块填充
        block = b"0123456789abcdef"
        self.assertEqual(decrypt_configs.unpad_pkcs7(block + b"\x10" * 16), block)
        self.assertEqual(decrypt_configs.unpad_pkcs7(b"\x10" * 16), b"")

    def test_unpad_pkcs7_invalid_raises_value_error(self) -> None:
        bad_cases = [
            ("empty", b""),
            ("unaligned_short", b"hello\x01"),
            ("unaligned_17", b"a" * 16 + b"\x01"),
            ("zero_pad", b"a" * 15 + b"\x00"),
            ("pad_gt_16", b"a" * 15 + b"\x11"),
            ("inconsistent_pad", b"a" * 12 + b"\x04\x04\x03\x04"),
        ]
        for label, data in bad_cases:
            with self.subTest(case=label):
                with self.assertRaises(ValueError):
                    decrypt_configs.unpad_pkcs7(data)

    def test_decrypt_bytes_rejects_short_or_unaligned_input(self) -> None:
        bad_inputs = [
            ("empty", b""),
            ("exact_header_48", b"\x00" * 48),
            ("header_plus_15", b"\x00" * (48 + 15)),
            ("header_plus_17", b"\x00" * (48 + 17)),
        ]
        with mock.patch.dict(sys.modules, _make_fake_crypto_modules()):
            for label, raw in bad_inputs:
                with self.subTest(case=label):
                    with self.assertRaises(ValueError):
                        decrypt_configs.decrypt_bytes(raw)

    def test_decrypt_bytes_with_mock_aes_valid_and_non_json(self) -> None:
        # 合法 JSON 载荷 + PKCS7 填充
        plaintext = b'{"a": 1}'
        pad_len = 16 - (len(plaintext) % 16)
        padded = plaintext + bytes([pad_len]) * pad_len
        raw = b"\x00" * decrypt_configs.HEADER_SKIP + padded
        with mock.patch.dict(sys.modules, _make_fake_crypto_modules()):
            self.assertEqual(decrypt_configs.decrypt_bytes(raw), plaintext)

        # 非 '{' 开头载荷必须报错
        bad_plain = b"[1, 2, 3]"
        bad_pad = 16 - (len(bad_plain) % 16)
        bad_raw = b"\x00" * decrypt_configs.HEADER_SKIP + bad_plain + bytes([bad_pad]) * bad_pad
        with mock.patch.dict(sys.modules, _make_fake_crypto_modules()):
            with self.assertRaises(ValueError):
                decrypt_configs.decrypt_bytes(bad_raw)

    def test_decrypt_bytes_without_pycryptodome_raises_clear_error(self) -> None:
        dummy_valid_len = b"\x00" * (48 + 16)
        with mock.patch.dict(sys.modules, {"Crypto": None, "Crypto.Cipher": None}):
            with self.assertRaises((ImportError, RuntimeError)) as ctx:
                decrypt_configs.decrypt_bytes(dummy_valid_len)
            self.assertIn("pycryptodome", str(ctx.exception).lower())

    @unittest.skipUnless(HAS_PYCRYPTODOME, "未安装 pycryptodome，跳过真 AES-256-CBC 往返测试")
    def test_decrypt_bytes_aes_roundtrip(self) -> None:
        plaintext = b'{"a": 1}'
        pad_len = 16 - (len(plaintext) % 16)
        padded = plaintext + bytes([pad_len]) * pad_len
        cipher = _PYCRYPTO_AES.new(
            decrypt_configs.KEY,
            _PYCRYPTO_AES.MODE_CBC,
            decrypt_configs.IV,
        )
        raw = b"\x00" * decrypt_configs.HEADER_SKIP + cipher.encrypt(padded)
        self.assertEqual(decrypt_configs.decrypt_bytes(raw), plaintext)


class TestColumnPositionsAndBuildReview(unittest.TestCase):
    """测试 reference/column_positions.json 与 build_review 纯逻辑函数。"""

    def test_column_positions_json_schema(self) -> None:
        self.assertTrue(
            COLUMN_POSITIONS_PATH.is_file(),
            f"缺少列位置配置文件：{COLUMN_POSITIONS_PATH}",
        )
        data = json.loads(COLUMN_POSITIONS_PATH.read_text(encoding="utf-8"))
        self.assertIsInstance(data, dict)
        self.assertIn("verified_on", data)
        self.assertIsInstance(data["verified_on"], str)
        self.assertTrue(data["verified_on"].strip())

        tables = (
            data["tables"]
            if isinstance(data.get("tables"), dict)
            else {k: v for k, v in data.items() if isinstance(v, dict)}
        )
        self.assertEqual(len(tables), 24)
        for table_name, spec in tables.items():
            with self.subTest(table=table_name):
                self.assertIsInstance(spec, dict)
                for col_key in ("text_col", "scene_col"):
                    self.assertIn(col_key, spec)
                    val = spec[col_key]
                    self.assertIsInstance(val, int)
                    self.assertNotIsInstance(val, bool)
                    self.assertGreaterEqual(val, 0)
                if spec.get("kind_col") is not None:
                    self.assertIsInstance(spec["kind_col"], int)
                    self.assertNotIsInstance(spec["kind_col"], bool)
                    self.assertGreaterEqual(spec["kind_col"], 0)

    def test_load_column_positions_errors_and_success(self) -> None:
        if not hasattr(build_review, "load_column_positions"):
            self.fail("build_review.load_column_positions 尚未实现")

        with tempfile.TemporaryDirectory() as tmpdir:
            tmp = Path(tmpdir)
            missing = tmp / "missing.json"
            with self.assertRaises(FileNotFoundError):
                build_review.load_column_positions(missing)

            broken = tmp / "broken.json"
            broken.write_text("{not valid json", encoding="utf-8")
            with self.assertRaises(ValueError):
                build_review.load_column_positions(broken)

            incomplete = tmp / "incomplete.json"
            incomplete.write_text(
                json.dumps({"verified_on": "test", "tables": {"t1": {"text_col": 1}}}),
                encoding="utf-8",
            )
            with self.assertRaises(ValueError):
                build_review.load_column_positions(incomplete)

        if COLUMN_POSITIONS_PATH.is_file():
            loaded = build_review.load_column_positions(COLUMN_POSITIONS_PATH)
            if isinstance(loaded, tuple):
                self.assertEqual(len(loaded[0]), 24)
            elif isinstance(loaded, dict):
                tables = loaded.get("tables", loaded)
                self.assertEqual(len(tables), 24)
            else:
                self.fail(f"意外的 load_column_positions 返回类型：{type(loaded).__name__}")

    def test_clean_and_cjk(self) -> None:
        self.assertEqual(build_review.clean("  hello\t\n  world  "), "hello world")
        self.assertEqual(build_review.clean(""), "")
        self.assertEqual(build_review.clean(None), "")
        self.assertEqual(build_review.clean(123), "")

        self.assertEqual(build_review.cjk("测试abc123"), 2)
        self.assertEqual(build_review.cjk("hello world"), 0)
        self.assertEqual(build_review.cjk(None), 0)

    def test_placeholder_constants(self) -> None:
        self.assertEqual(build_review.ROLE_PLACEHOLDER, "{roleName}")
        self.assertIn("{roleName}", build_review.HIDDEN)
        self.assertIn("？？？", build_review.HIDDEN)
        self.assertIn("???", build_review.HIDDEN)
        self.assertIn("？？？", build_review.PLACEHOLDER)
        self.assertIn("???", build_review.PLACEHOLDER)

    def test_voice_of_synthetic_events(self) -> None:
        amap = {
            1001: ("play_guide507801_systemvoc_001", "bank_sys", "story_role_audio"),
            1002: ("play_guide3023_main_002", "bank_main", "story_audio_main"),
            1003: ("play_Hero99999_talk_01", "bank_hero", "story_audio"),
            1004: ("play_sfx_click_01", "bank_sfx", "story_audio_effect"),
        }

        res1 = build_review.voice_of(1001, amap)
        self.assertEqual(
            res1,
            {
                "kind": "guide",
                "token": "507801",
                "event": "play_guide507801_systemvoc_001",
                "source": "story_role_audio",
            },
        )

        res2 = build_review.voice_of(1002, amap)
        self.assertEqual(res2["kind"], "guide")
        self.assertEqual(res2["token"], "3023")

        res3 = build_review.voice_of(1003, amap)
        self.assertEqual(res3["kind"], "hero")
        self.assertEqual(res3["token"], "99999")

        self.assertIsNone(build_review.voice_of(1004, amap))
        self.assertIsNone(build_review.voice_of(9999, amap))
        self.assertIsNone(build_review.voice_of(0, amap))
        self.assertIsNone(build_review.voice_of(None, amap))


if __name__ == "__main__":
    unittest.main()
