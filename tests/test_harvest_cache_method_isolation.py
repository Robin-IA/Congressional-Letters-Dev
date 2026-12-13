"""Issue #2039: importing harvest_ltr_supplement must not leak into harvest.

harvest_ltr_supplement.py used to overwrite harvest.CACHE_METHOD as a
module-level side effect of being imported, with no restore -- safe only
because it always ran in its own separate interpreter. A single process that
imports both (every ``unittest discover`` run) saw that override leak into
every other caller depending on harvest.CACHE_METHOD's own default, for as
long as the process lived. The fix passes the ltr-specific tag explicitly to
load_partial/save_partial instead of mutating the shared global.

    python3 -m unittest discover -s tests
"""

import importlib
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "build"))

import harvest  # noqa: E402


class CacheMethodIsolation(unittest.TestCase):
    def test_importing_ltr_supplement_leaves_harvest_cache_method_alone(self):
        real_default = harvest.CACHE_METHOD
        import harvest_ltr_supplement  # noqa: F401
        self.assertEqual(
            harvest.CACHE_METHOD, real_default,
            "importing harvest_ltr_supplement must not change "
            "harvest.CACHE_METHOD for every other caller in this process")
        # Re-importing (already-imported module, a cached no-op) must not
        # change it either -- guards against the mutation moving into some
        # other import-time code path instead of being removed.
        importlib.reload(sys.modules["harvest_ltr_supplement"])
        self.assertEqual(harvest.CACHE_METHOD, real_default)

    def test_ltr_supplement_tags_its_own_partial_cache_explicitly(self):
        import harvest_ltr_supplement as hls
        self.assertEqual(hls.LTR_CACHE_METHOD, "ltr-supplement-v1")
        self.assertNotEqual(hls.LTR_CACHE_METHOD, harvest.CACHE_METHOD)


if __name__ == "__main__":
    unittest.main()
