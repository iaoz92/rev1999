"""针对 scripts/unityfs.py 的单元测试（纯标准库，使用合成二进制夹具）。"""
from __future__ import annotations

import struct
import sys
import unittest
from pathlib import Path
from unittest import mock

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "scripts"))

import unityfs  # noqa: E402


def _expected_bundle_skip(filename: str) -> int:
    basename = Path(filename).name
    prefix = basename.split(".", 1)[0]
    key = sum(ord(c) for c in prefix)
    key += 4 if key % 2 == 1 else 2
    return (key % 256) % 8 + 1


def _make_unityfs_fixture(
    payload: bytes = b"hello unityfs",
    *,
    junk: bytes = b"\xaa\xbb\xcc",
    unity_ver: str = "5.x.x",
    unity_rev: str = "2022.3.10f1",
    block_flags: int = unityfs.COMP_NONE,
    block_count_override: int | None = None,
    extra_blocks: list[tuple[bytes, int]] | None = None,
) -> bytes:
    """构造最小合法 UnityFS 二进制夹具（无需真实游戏包）。"""
    chunks = extra_blocks if extra_blocks is not None else [(payload, block_flags)]
    nblocks = len(chunks) if block_count_override is None else block_count_override

    block_entries = bytearray()
    raw_data = bytearray()
    for chunk, flags in chunks:
        block_entries += struct.pack(">IIH", len(chunk), len(chunk), flags)
        raw_data += chunk

    blocks_info = b"\x00" * 16 + struct.pack(">I", nblocks) + bytes(block_entries)
    cbi_size = len(blocks_info)
    ubi_size = len(blocks_info)

    prefix_part = (
        unityfs.MAGIC
        + struct.pack(">I", 7)
        + unity_ver.encode("utf-8") + b"\0"
        + unity_rev.encode("utf-8") + b"\0"
    )
    total_size = len(prefix_part) + 8 + 4 + 4 + 4 + cbi_size + len(raw_data)
    header = prefix_part + struct.pack(">qIII", total_size, cbi_size, ubi_size, 0)
    return junk + header + blocks_info + bytes(raw_data)


class TestCalcBundleSkip(unittest.TestCase):
    """测试文件名到垃圾头跳过字节数的推导算法。"""

    def _ensure_func(self) -> None:
        if not hasattr(unityfs, "calc_bundle_skip"):
            self.fail("unityfs.calc_bundle_skip 尚未实现")

    def test_odd_and_even_sums(self) -> None:
        self._ensure_func()
        # 'a' -> ord=97 (odd): (97 + 4) % 256 % 8 + 1 = 101 % 8 + 1 = 6
        self.assertEqual(unityfs.calc_bundle_skip("a.dat"), 6)
        # 'b' -> ord=98 (even): (98 + 2) % 256 % 8 + 1 = 100 % 8 + 1 = 5
        self.assertEqual(unityfs.calc_bundle_skip("b.dat"), 5)
        # 多字符且超过 255 折返：'abcd' sum=394 (even), 'abcde' sum=495 (odd)
        self.assertEqual(unityfs.calc_bundle_skip("abcd.dat"), _expected_bundle_skip("abcd.dat"))
        self.assertEqual(unityfs.calc_bundle_skip("abcde.dat"), _expected_bundle_skip("abcde.dat"))

    def test_with_directory_and_multiple_suffixes(self) -> None:
        self._ensure_func()
        self.assertEqual(
            unityfs.calc_bundle_skip("/tmp/bundles/a.dat"),
            unityfs.calc_bundle_skip("a.dat"),
        )
        self.assertEqual(
            unityfs.calc_bundle_skip("nested/dir/foo.bar.dat"),
            unityfs.calc_bundle_skip("foo.dat"),
        )
        self.assertEqual(
            unityfs.calc_bundle_skip("plainname"),
            _expected_bundle_skip("plainname"),
        )

    def test_return_range_always_within_1_to_8(self) -> None:
        self._ensure_func()
        for i in range(64):
            name = f"bundle_{i:04d}.dat"
            val = unityfs.calc_bundle_skip(name)
            self.assertGreaterEqual(val, 1)
            self.assertLessEqual(val, 8)
            self.assertEqual(val, _expected_bundle_skip(name))

    def test_empty_prefix_raises_value_error(self) -> None:
        self._ensure_func()
        for bad in ("", ".dat", "dir/.dat"):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    unityfs.calc_bundle_skip(bad)


class TestFindUnityFS(unittest.TestCase):
    """测试 UnityFS 魔数定位。"""

    def test_finds_magic_at_zero_and_with_junk_prefix(self) -> None:
        self.assertEqual(unityfs.find_unityfs(b"UnityFS\0rest"), 0)
        self.assertEqual(unityfs.find_unityfs(b"\xde\xad\xbe" + b"UnityFS\0rest"), 3)

    def test_missing_magic_raises_value_error(self) -> None:
        for raw in (b"", b"UnityFS", b"not a bundle"):
            with self.subTest(raw=raw):
                with self.assertRaises(ValueError):
                    unityfs.find_unityfs(raw)


class TestReadBundle(unittest.TestCase):
    """测试 UnityFS 块表解析与载荷读取。"""

    def test_reads_minimal_uncompressed_bundle(self) -> None:
        payload = b'{"a": 1}\nhello'
        raw = _make_unityfs_fixture(
            payload,
            junk=b"\x01\x02\x03",
            unity_ver="5.x.x",
            unity_rev="2022.3.10f1",
            block_flags=unityfs.COMP_NONE,
        )
        unity_ver, out, blocks = unityfs.read_bundle(raw)
        self.assertEqual(unity_ver, "5.x.x")
        self.assertEqual(out, payload)
        self.assertEqual(blocks, [(len(payload), len(payload), unityfs.COMP_NONE)])

    def test_reads_multiple_uncompressed_blocks(self) -> None:
        part1 = b"first-"
        part2 = b"second"
        raw = _make_unityfs_fixture(
            extra_blocks=[(part1, unityfs.COMP_NONE), (part2, unityfs.COMP_NONE)]
        )
        unity_ver, out, blocks = unityfs.read_bundle(raw)
        self.assertEqual(unity_ver, "5.x.x")
        self.assertEqual(out, part1 + part2)
        self.assertEqual(
            blocks,
            [
                (len(part1), len(part1), unityfs.COMP_NONE),
                (len(part2), len(part2), unityfs.COMP_NONE),
            ],
        )

    def test_reads_bundle_with_filename_hit_and_fallback(self) -> None:
        payload = b"hello filename"
        filename = "a.dat"
        expected_skip = unityfs.calc_bundle_skip(filename)  # 6

        # 1. filename 推导长度与实际垃圾头一致：直接命中，不回退到 find_unityfs
        raw_match = _make_unityfs_fixture(payload, junk=b"\x00" * expected_skip)
        with mock.patch.object(
            unityfs, "find_unityfs", wraps=unityfs.find_unityfs
        ) as spy_find:
            unity_ver, out, blocks = unityfs.read_bundle(raw_match, filename=filename)
            spy_find.assert_not_called()
        self.assertEqual(unity_ver, "5.x.x")
        self.assertEqual(out, payload)
        self.assertEqual(blocks, [(len(payload), len(payload), unityfs.COMP_NONE)])

        # 2. filename 推导长度与实际垃圾头不一致：自动回退到魔数扫描并正常解包
        raw_mismatch = _make_unityfs_fixture(payload, junk=b"\x01\x02")
        with mock.patch.object(
            unityfs, "find_unityfs", wraps=unityfs.find_unityfs
        ) as spy_find:
            unity_ver, out, blocks = unityfs.read_bundle(raw_mismatch, filename=filename)
            spy_find.assert_called_once()
        self.assertEqual(unity_ver, "5.x.x")
        self.assertEqual(out, payload)
        self.assertEqual(blocks, [(len(payload), len(payload), unityfs.COMP_NONE)])

    def test_invalid_block_count_raises_value_error(self) -> None:
        for bad_count in (0, 10000):
            with self.subTest(bad_count=bad_count):
                raw = _make_unityfs_fixture(b"hello", block_count_override=bad_count)
                with self.assertRaises(ValueError):
                    unityfs.read_bundle(raw)

    def test_unsupported_compression_raises_not_implemented(self) -> None:
        for bad_comp in (unityfs.COMP_LZMA, 5):
            with self.subTest(bad_comp=bad_comp):
                raw = _make_unityfs_fixture(b"hello", block_flags=bad_comp)
                with self.assertRaises(NotImplementedError):
                    unityfs.read_bundle(raw)


if __name__ == "__main__":
    unittest.main()
