import importlib
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

try:
    import pygame  # noqa: F401
    TEM_PYGAME = True
except ImportError:
    TEM_PYGAME = False


class TestImports(unittest.TestCase):
    def test_settings_module_exists(self):
        module = importlib.import_module("settings")
        self.assertTrue(hasattr(module, "FPS"))
        self.assertTrue(hasattr(module, "CHAO_Y"))

    @unittest.skipUnless(TEM_PYGAME, "pygame nao instalado")
    def test_game_module_imports(self):
        module = importlib.import_module("game")
        self.assertTrue(hasattr(module, "Game"))


if __name__ == "__main__":
    unittest.main()
