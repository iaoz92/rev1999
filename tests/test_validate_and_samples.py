"""针对 validate_repo 纯函数与 samples/ 样本的冒烟测试。"""
from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path
from unittest import mock

REPO_ROOT = Path(__file__).resolve().parent.parent
SAMPLES_DIR = REPO_ROOT / "samples"
sys.path.insert(0, str(REPO_ROOT / "scripts"))

import build_review  # noqa: E402
import validate_repo  # noqa: E402


class TestValidateRepoPureFunctions(unittest.TestCase):
    """测试 scripts/validate_repo.py 的单项校验函数。"""

    def setUp(self) -> None:
        validate_repo.errors.clear()
        validate_repo.warnings.clear()
        validate_repo.stats.clear()

    def tearDown(self) -> None:
        validate_repo.errors.clear()
        validate_repo.warnings.clear()
        validate_repo.stats.clear()

    def test_check_tsv_consistent_and_mismatched(self) -> None:
        validate_repo.check_tsv("col1\tcol2\tcol3\n1\t2\t3\n4\t5\t6\n", "ok.tsv")
        self.assertEqual(validate_repo.errors, [])
        self.assertEqual(validate_repo.warnings, [])

        validate_repo.check_tsv("col1\tcol2\tcol3\n1\t2\n", "bad.tsv")
        self.assertEqual(len(validate_repo.errors), 1)
        self.assertIn("bad.tsv:2", validate_repo.errors[0])

    def test_check_tsv_empty_warns(self) -> None:
        validate_repo.check_tsv("\n   \n", "empty.tsv")
        self.assertEqual(validate_repo.errors, [])
        self.assertEqual(len(validate_repo.warnings), 1)

    def test_check_json(self) -> None:
        validate_repo.check_json('{"a": 1, "b": [2, 3]}', "ok.json")
        self.assertEqual(validate_repo.errors, [])

        validate_repo.check_json('{"a": 1,', "bad.json")
        self.assertEqual(len(validate_repo.errors), 1)
        self.assertIn("bad.json", validate_repo.errors[0])

    def test_check_jsonl(self) -> None:
        validate_repo.check_jsonl('{"a": 1}\n\n{"b": 2}\n', "ok.jsonl")
        self.assertEqual(validate_repo.errors, [])
        self.assertEqual(validate_repo.stats.get("jsonl_rows"), 2)

        validate_repo.check_jsonl('{"a": 1}\n{broken}\n', "bad.jsonl")
        self.assertEqual(len(validate_repo.errors), 1)
        self.assertIn("bad.jsonl:2", validate_repo.errors[0])

    def test_check_py(self) -> None:
        validate_repo.check_py("def add(a: int, b: int) -> int:\n    return a + b\n", "ok.py")
        self.assertEqual(validate_repo.errors, [])

        validate_repo.check_py("def broken(:\n    pass\n", "bad.py")
        self.assertEqual(len(validate_repo.errors), 1)
        self.assertIn("bad.py:1", validate_repo.errors[0])


class TestSamplesSmoke(unittest.TestCase):
    """对 samples/ 下的现有样本执行结构与完整性冒烟测试。"""

    def setUp(self) -> None:
        validate_repo.errors.clear()
        validate_repo.warnings.clear()
        validate_repo.stats.clear()

    def tearDown(self) -> None:
        validate_repo.errors.clear()
        validate_repo.warnings.clear()
        validate_repo.stats.clear()

    def test_sample_tables_json_format(self) -> None:
        tables_dir = SAMPLES_DIR / "tables"
        self.assertTrue(tables_dir.is_dir(), "缺少 samples/tables 目录")
        files = sorted(tables_dir.glob("*.json"))
        self.assertGreater(len(files), 0, "samples/tables 下没有 JSON 样本")

        for path in files:
            with self.subTest(file=path.name):
                data = json.loads(path.read_text(encoding="utf-8"))
                self.assertIsInstance(data, list)
                nested_rows = [
                    x for x in data
                    if isinstance(x, list) and x and isinstance(x[0], list)
                ]
                self.assertTrue(
                    nested_rows,
                    f"{path.name} 不符合 rows_of 预期的嵌套列表结构",
                )
                with mock.patch.object(build_review, "TABLES", str(tables_dir)):
                    rows = build_review.rows_of(path.stem)
                    self.assertGreater(len(rows), 0)
                    self.assertIsInstance(rows[0], list)

    def test_sample_story_scripts_jsonl(self) -> None:
        path = SAMPLES_DIR / "剧情脚本_前10行.jsonl"
        self.assertTrue(path.is_file(), f"缺少样本文件：{path}")
        expected_keys = {
            "script", "title", "step", "narration",
            "speaker", "speaker_en", "audio",
            "zh", "zh_tw", "en", "ko", "ja", "avatar",
        }
        lines = [line for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
        self.assertEqual(len(lines), 10)
        for idx, line in enumerate(lines, 1):
            with self.subTest(line=idx):
                record = json.loads(line)
                self.assertIsInstance(record, dict)
                self.assertTrue(
                    expected_keys.issubset(record.keys()),
                    f"第 {idx} 行缺少预期字段：{expected_keys - set(record.keys())}",
                )

    def test_sample_tsv_files_consistent_columns(self) -> None:
        tsv_specs = [
            ("表索引_前40行.tsv", 5),
            ("说话人对应表_前40行.tsv", 9),
        ]
        for filename, expected_cols in tsv_specs:
            with self.subTest(file=filename):
                path = SAMPLES_DIR / filename
                self.assertTrue(path.is_file(), f"缺少样本文件：{path}")
                text = path.read_text(encoding="utf-8")
                rows = [r for r in text.splitlines() if r.strip()]
                self.assertGreater(len(rows), 1)
                self.assertEqual(len(rows[0].split("\t")), expected_cols)
                validate_repo.check_tsv(text, f"samples/{filename}")
                self.assertEqual(validate_repo.errors, [])
                self.assertEqual(validate_repo.warnings, [])


if __name__ == "__main__":
    unittest.main()
