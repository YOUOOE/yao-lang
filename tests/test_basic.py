"""YaoLang 冒烟测试 —— python3 -m unittest discover tests"""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from yao2 import HEX, YaoREPL  # noqa: E402


class TestYaoLang(unittest.TestCase):
    def test_64_instructions(self):
        self.assertEqual(len(HEX), 64)

    def test_storage_transform_create(self):
        r = YaoREPL().eval("艮艮 离离 乾乾", "hello")
        self.assertEqual(r["results"][-1]["out"], "hello")

    def test_english_names(self):
        r = YaoREPL().eval("STORE_ONE TRANSF_DIFF CREATE_ALL", "abc")
        self.assertEqual(r["results"][-1]["out"], "abc")

    def test_compile_runs(self):
        from yao_compiler import transpile
        code = transpile("INPUT_ALL TRANSF_DIFF CREATE_ALL")
        self.assertIn("def main", code)
        self.assertIn("data[::-1]", code)


if __name__ == "__main__":
    unittest.main()
