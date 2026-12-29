import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from reference import make_brief, normalize_reference

class ReferenceTests(unittest.TestCase):
    def test_youtube_formats_and_tracking(self):
        for link in ("https://www.youtube.com/shorts/abcdefghijk?si=track", "https://youtu.be/abcdefghijk?t=4", "https://m.youtube.com/watch?v=abcdefghijk&feature=share"):
            self.assertEqual(normalize_reference(link), ("YouTube","https://www.youtube.com/watch?v=abcdefghijk"))

    def test_tiktok_and_reel(self):
        self.assertEqual(normalize_reference("https://www.tiktok.com/@creator/video/1234567890123?share_id=x")[1], "https://www.tiktok.com/@creator/video/1234567890123")
        self.assertEqual(normalize_reference("https://vm.tiktok.com/abcd/?id=private")[1], "https://vm.tiktok.com/abcd/")
        self.assertEqual(normalize_reference("https://www.instagram.com/reel/ABC123/?igsh=track")[1], "https://www.instagram.com/reel/ABC123/")

    def test_unsupported_inputs(self):
        for link in ("http://youtu.be/abcdefghijk", "https://youtube.com.evil.example/watch?v=abcdefghijk", "https://user:password@youtube.com/watch?v=abcdefghijk", "https://youtube.com:443/watch?v=abcdefghijk", "https://youtube.com/@creator", "file:///private", "https://youtube.com/watch?v=abcdefghijk&v=12345678901", "https://youtube.com/watch?v=bad", "https://youtu.be/abcdefghijk\\evil"):
            with self.subTest(link=link), self.assertRaises(ValueError):
                normalize_reference(link)

    def test_brief_not_claiming_analysis(self):
        brief=make_brief("https://youtu.be/abcdefghijk","New park","Visual hook",20)
        self.assertFalse(brief["reference_reviewed"])
        self.assertEqual(brief["status"], "awaiting_reference_review")
        self.assertIn("No copying", brief["prompt"])
        self.assertIn("New park", brief["prompt"])
        self.assertIn("do not claim to have watched",brief["prompt"])

    def test_invalid_duration_text(self):
        for duration in (0,181,True,15.5):
            with self.assertRaises(ValueError):make_brief("https://youtu.be/abcdefghijk", seconds=duration)
        with self.assertRaises(ValueError):make_brief("https://youtu.be/abcdefghijk",idea="x"*4001)

    def test_cli_writes_and_rejects(self):
        script=Path(__file__).resolve().parents[1]/"reference.py"
        with tempfile.TemporaryDirectory() as d:
            output=Path(d)/"brief.json"
            proc=subprocess.run([sys.executable,str(script),"--url","https://youtu.be/abcdefghijk","--output",str(output)],capture_output=True,text=True)
            self.assertEqual(proc.returncode,0,proc.stderr)
            self.assertEqual(json.loads(output.read_text()),json.loads(proc.stdout))
            self.assertNotEqual(subprocess.run([sys.executable,str(script),"--url","https://evil.example/"],capture_output=True).returncode,0)
