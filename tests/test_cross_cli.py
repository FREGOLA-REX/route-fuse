from pathlib import Path
from tempfile import TemporaryDirectory
import stat
import unittest

from cpr.cross_cli import AdapterRegistry, ReadOnlyCliAdapter


class CrossCliTests(unittest.TestCase):
    def fake_cli(self, root: Path) -> str:
        path = root / "fake-cli"
        path.write_text("#!/bin/sh\nprintf 'antigravity 1.6.5\\n'\n")
        path.chmod(path.stat().st_mode | stat.S_IXUSR)
        return str(path)

    def test_read_only_discovery_returns_capabilities_without_write_authority(self):
        with TemporaryDirectory() as temp:
            adapter = ReadOnlyCliAdapter("antigravity", self.fake_cli(Path(temp)))
            identity = adapter.discover()
            self.assertEqual(identity.version, "antigravity 1.6.5")
            self.assertFalse(identity.capabilities.can_write_route)
            with self.assertRaisesRegex(RuntimeError, "write_adapter_not_accepted"):
                adapter.write_route({"model": "fixture"})

    def test_registry_owns_discovery_order_and_rejects_duplicate_owner(self):
        with TemporaryDirectory() as temp:
            registry = AdapterRegistry()
            registry.register(ReadOnlyCliAdapter("antigravity", self.fake_cli(Path(temp))))
            self.assertEqual(registry.discover()[0].client_id, "antigravity")
            with self.assertRaisesRegex(ValueError, "adapter_already_registered"):
                registry.register(ReadOnlyCliAdapter("antigravity", self.fake_cli(Path(temp))))

    def test_failed_discovery_is_explicit(self):
        with self.assertRaisesRegex(RuntimeError, "gemini_discovery_failed"):
            ReadOnlyCliAdapter("gemini", "/definitely/missing/gemini").discover()


if __name__ == "__main__":
    unittest.main()
