"""Integrity checks for the reusable media helper; no user footage or model downloads."""
import contextlib
import hashlib
import importlib.util
import io
import json
import tempfile
import unittest
import zipfile
from pathlib import Path

HELPER = Path(__file__).resolve().parents[1] / 'skills/footage-intelligence/scripts/media.py'
spec = importlib.util.spec_from_file_location('neuroedit_media', HELPER)
media = importlib.util.module_from_spec(spec)
spec.loader.exec_module(media)

class MediaIntegrityTests(unittest.TestCase):
    def test_archive_path_escape_is_rejected_before_extraction(self):
        with tempfile.TemporaryDirectory() as temp:
            episode = Path(temp).resolve() / 'S0E1'; episode.mkdir()
            archive = episode / 'album.zip'
            with zipfile.ZipFile(archive, 'w') as z:
                z.writestr('safe.txt', 'safe')
                z.writestr('../escape.txt', 'escape')
            with self.assertRaisesRegex(ValueError, 'escapes'):
                media.extract(episode, archive)
            self.assertFalse((episode / 'footage/safe.txt').exists())
            self.assertFalse((episode / 'escape.txt').exists())

    def test_extraction_refuses_overwrite(self):
        with tempfile.TemporaryDirectory() as temp:
            episode = Path(temp).resolve() / 'S0E1'; (episode / 'footage').mkdir(parents=True)
            source = episode / 'footage/clip.txt'; source.write_text('original')
            archive = episode / 'album.zip'
            with zipfile.ZipFile(archive, 'w') as z: z.writestr('clip.txt', 'replacement')
            with self.assertRaisesRegex(ValueError, 'collision'):
                media.extract(episode, archive)
            self.assertEqual(source.read_text(), 'original')
            self.assertTrue(archive.exists())

    def test_label_preserves_identity_provenance_and_user_correction(self):
        with tempfile.TemporaryDirectory() as temp:
            episode = Path(temp).resolve() / 'S0E1'; (episode / 'footage').mkdir(parents=True)
            source = episode / 'footage/IMG_0001.JPG'; source.write_bytes(b'fixture bytes; no image decoding required')
            digest = hashlib.sha256(source.read_bytes()).hexdigest()
            item = {'asset_id':'S0E1-A001','filename':source.name,'source_path':'footage/'+source.name,
                    'sha256':digest,'type':'photo','user_correction':'This is the departure, not arrival.'}
            (episode / 'footage_inventory.json').write_text(json.dumps({'assets':[item]}))
            with contextlib.redirect_stdout(io.StringIO()):
                media.label(episode, 'S0E1-A001', 'Departure')
                media.check(episode)
            result = json.loads((episode / 'footage_inventory.json').read_text())['assets'][0]
            self.assertEqual(result['asset_id'], 'S0E1-A001')
            self.assertEqual(result['original_filename'], 'IMG_0001.JPG')
            self.assertEqual(result['user_correction'], item['user_correction'])
            self.assertEqual(result['sha256'], digest)
            self.assertTrue((episode / result['source_path']).exists())
            self.assertFalse(source.exists())

    def test_integrity_check_detects_changed_media(self):
        with tempfile.TemporaryDirectory() as temp:
            episode = Path(temp).resolve() / 'S0E1'; (episode / 'footage').mkdir(parents=True)
            source = episode / 'footage/photo.jpg'; source.write_bytes(b'changed')
            item = {'asset_id':'S0E1-A001','filename':source.name,'source_path':'footage/photo.jpg',
                    'sha256':hashlib.sha256(b'original').hexdigest(),'type':'photo'}
            (episode / 'footage_inventory.json').write_text(json.dumps({'assets':[item]}))
            with contextlib.redirect_stdout(io.StringIO()):
                with self.assertRaises(SystemExit): media.check(episode)

if __name__ == '__main__': unittest.main()
