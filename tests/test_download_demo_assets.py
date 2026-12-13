import hashlib
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

import download_demo_assets as assets


class AdapterDownloadTests(TestCase):
    def setUp(self):
        temporary = self.enterContext(TemporaryDirectory())
        self.root = Path(temporary)
        self.config_name = 'released/adapter_config.json'
        self.weights_name = 'released/adapter_model.safetensors'
        names = (self.config_name, self.weights_name)
        self.paths = {name: self.root / name for name in names}
        self.expected = {
            self.config_name: b'{\n  "r": 8\n}\n',
            self.weights_name: b'released adapter weights',
        }
        self.manifest = self.root / 'checkpoints/download_manifest.json'
        self.manifest.parent.mkdir()
        self.manifest.write_text(
            json.dumps({
                'files': [
                    {'path': name, 'bytes': len(payload), 'sha256': hashlib.sha256(payload).hexdigest()}
                    for name, payload in self.expected.items()
                ],
            }),
            encoding='utf-8',
        )
        self.original_manifest = self.manifest.read_bytes()
        for name, path in self.paths.items():
            path.parent.mkdir(exist_ok=True)
            path.write_bytes(self.expected[name])
        self.enterContext(patch.object(assets, 'ROOT', self.root))
        self.enterContext(patch.object(assets, 'selected_files', return_value=self.paths))

    def test_matching_cache_including_windows_json_is_verified_offline(self):
        self.paths[self.config_name].write_bytes(self.expected[self.config_name].replace(b'\n', b'\r\n'))
        with patch.object(assets, 'kernel_urls') as urls:
            assets.download_adapters()
        urls.assert_not_called()
        self.assertEqual(self.manifest.read_bytes(), self.original_manifest)

    def test_restores_only_invalid_cache_using_recorded_hash(self):
        weights = self.paths[self.weights_name]
        weights.write_bytes(b'\x00' * len(self.expected[self.weights_name]))
        url = 'https://example.invalid/adapter'

        def fetch(request_url, staged, *, timeout):
            self.assertEqual(request_url, url)
            self.assertNotEqual(staged, weights)
            staged.write_bytes(self.expected[self.weights_name])
            return assets.file_details(staged)

        with patch.object(assets, 'kernel_urls', return_value={self.weights_name: url}), \
             patch.object(assets, 'fetch_file', side_effect=fetch) as download:
            assets.download_adapters()
        download.assert_called_once()
        self.assertEqual(weights.read_bytes(), self.expected[self.weights_name])
        self.assertEqual(self.manifest.read_bytes(), self.original_manifest)

    def test_rejects_unexpected_download_before_replacing_cache(self):
        weights = self.paths[self.weights_name]
        cached = b'old, invalid local cache'
        weights.write_bytes(cached)

        def fetch(url, staged, *, timeout):
            staged.write_bytes(b'\x01' * len(self.expected[self.weights_name]))
            return assets.file_details(staged)

        with patch.object(assets, 'kernel_urls', return_value={self.weights_name: 'https://example.invalid/adapter'}), \
             patch.object(assets, 'fetch_file', side_effect=fetch):
            with self.assertRaisesRegex(OSError, 'recorded size or SHA-256'):
                assets.download_adapters()
        self.assertEqual(weights.read_bytes(), cached)
        self.assertEqual(self.manifest.read_bytes(), self.original_manifest)
