"""Public gate, parser and generated entrance tests."""
import hashlib
import json
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path

from build_transcripts import approved_transcript, build_transcripts, make_page, parse_script
from build_episode_index import episode_number

NOW = datetime(2026, 12, 23, tzinfo=timezone.utc)
VID = "A1234567890"
KEY = "example-public"
URL = "https://www.youtube.com/watch?v=" + VID
OLD = """---
Internal text must never render
---
# title
## Episode Description
private metadata
## 本編
[CAST: Host=amakawachan-layered]
[CAST: Guest=mobuko-v2]
### Host
こんにちは
### Guest
文字 <img src=x onerror=evil()> & のテスト
[CAST: Guest=mobumi]
### Host + Guest
壁ラジ！
## Ending Sequence
not a spoken line
"""
NEW = OLD.replace("こんにちは", chr(96)*3+'json\n{"subtitle":"こんにちは","speech":"ひみつの読み上げ"}\n'+chr(96)*3)

class Gate(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.ep = self.root / "episodes" / KEY
        self.ep.mkdir(parents=True)
        (self.root / "site/tools").mkdir(parents=True)
        self.record = {"youtube":{"videoId":VID,"url":URL,"actualPrivacy":"public"}}
        self.entry = {"episodeKey":KEY,"episodeNumber":56,"title":"<script>alert(1)</script>","youtubeUrl":URL}
        self.approval = {"videoId":VID,"scriptSha256":hashlib.sha256(NEW.encode()).hexdigest(),"reviewedAt":"2026-12-22T19:00:00Z","reviewEvidence":"synthetic QA only"}
        (self.ep / "script.md").write_text(NEW, encoding="utf-8")
        self.sync()

    def sync(self):
        (self.ep / "publication.json").write_text(json.dumps(self.record), encoding="utf-8")
        (self.root / "site/tools/transcript-publications.json").write_text(json.dumps({KEY:self.approval}), encoding="utf-8")

    def gate(self, verdict=True, status=True):
        return approved_transcript(self.root,self.entry,self.approval,verdict,NOW,lambda _id:status)

    def test_old_and_current_and_cast(self):
        expected = [("あまかわちゃん","こんにちは"),("モブ子","文字 <img src=x onerror=evil()> & のテスト"),("あまかわちゃん・モブ美","壁ラジ！")]
        self.assertEqual(parse_script(OLD), expected)
        self.assertEqual(parse_script(NEW), expected)
        self.assertEqual(self.gate(), expected)

    def test_unknown_format_fail_closed(self):
        with self.assertRaises(ValueError):
            parse_script(OLD.replace("mobuko-v2","unknown"))
        with self.assertRaises(ValueError):
            parse_script(NEW.replace('"subtitle"','"internal"'))

    def test_nonpublic_or_inconclusive(self):
        for state in ('private','unlisted','unknown',None):
            self.record["youtube"]["actualPrivacy"]=state
            self.sync()
            self.assertIsNone(self.gate())
        self.record["youtube"]["actualPrivacy"]="public"
        self.sync()
        self.assertIsNone(self.gate(verdict=None))
        self.assertIsNone(self.gate(verdict=False))
        self.assertIsNone(self.gate(status=False))
        self.record["youtube"]["publishAt"]="2027-01-01T00:00:00Z"
        self.sync()
        self.assertIsNone(self.gate())

    def test_hash_and_id_mismatch(self):
        self.approval["scriptSha256"]="0"*64
        self.assertIsNone(self.gate())
        self.approval["scriptSha256"]=hashlib.sha256(NEW.encode()).hexdigest()
        self.approval["videoId"]="B1234567890"
        self.assertIsNone(self.gate())

    def test_build_entrance_and_stale(self):
        self.assertEqual(build_transcripts(self.root,[self.entry],{KEY:True},NOW,lambda _id:True),1)
        page=self.root/"site"/self.entry["transcriptUrl"]/"index.html"
        body=page.read_text(encoding="utf-8")
        self.assertIn("台本を読む",body)
        self.assertIn("&lt;script&gt;alert(1)&lt;/script&gt;",body)
        self.assertIn("&lt;img src=x onerror=evil()&gt; &amp;",body)
        for text in ("private metadata","ひみつの読み上げ","[CAST:","not a spoken line","<img src=x","<script>alert"):
            self.assertNotIn(text,body)
        self.assertIn("href=\"../../\"",body)
        self.assertIn(URL,body)
        self.assertEqual(build_transcripts(self.root,[self.entry],{KEY:True},NOW,lambda _id:False),0)
        self.assertFalse(page.exists())
        self.assertNotIn("transcriptUrl",self.entry)

    def test_number_prefix_and_new_suffix(self):
        self.assertEqual(episode_number("【壁ラジ】#55 example",None),55)
        self.assertEqual(episode_number("#56 example【壁ラジ】",None),56)

if __name__=="__main__":
    unittest.main()
