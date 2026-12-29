import json
import sys
from pathlib import Path
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills/one-for-all/scripts"))
from inbox import REPO, shortlist


def example(n=1):
    return dict(number=n, html_url=f"{REPO}/issues/{n}", user={"type":"User", "login":"excluded"},
                state="open", locked=False, title="[Help] A weekly chart", body="Example\n\nAI-assisted help welcome. #OneForAllHelp",
                labels=[],assignees=[],comments=0)


class IntakeTests(unittest.TestCase):
    def test_private_fields_never_returned(self):
        result = shortlist([example(),example(),example(2)], [2])
        self.assertEqual(result, {"inspected":3,"review_only":[REPO+"/issues/1"]})
        for text in ["excluded","Example","chart"]:
            self.assertNotIn(text, json.dumps(result))

    def test_recheck_latest_and_exclude_claimed_or_wrong(self):
        for field,value in [("user",{"type":"Bot"}),("state","closed"), ("assignees",[1]),
                            ("locked",True),("comments",1),("labels",["answered"]),
                            ("html_url","https://example.org/1"),("state_reason","duplicate"),
                            ("title","[Help] "),("pull_request",{}),("number",True),
                            ("body","#OneForAllHelp"),("body","AI-assisted help welcome. #OneForAllHelp\nSolved")]:
            with self.subTest(field=field):
                self.assertEqual(shortlist([dict(example(),**{field:value})])["review_only"],[])

    def test_new_reply_or_withdrawn_permission_blocks_handoff(self):
        original = example()
        self.assertEqual(len(shortlist([original])["review_only"]), 1)
        for changes in ({"comments":1}, {"body":"No AI please."}, {"assignees":["new"]}):
            self.assertEqual(shortlist([dict(original, **changes)])["review_only"], [])

    def test_same_request_across_sites_and_an_answered_copy(self):
        code = "OFA-AABB12FF0909"
        post = dict(example(),body=code+"\r\n"+example()["body"])
        self.assertEqual(shortlist([post],seen_codes=[code])["review_only"],[])
        self.assertEqual(shortlist([post])["review_only"],[post["html_url"]])
        other = dict(example(2),body=post["body"],comments=1)
        self.assertEqual(shortlist([post,other])["review_only"],[])

    def test_ambiguous_fields_cannot_qualify(self):
        for key in example():
            record = example()
            del record[key]
            self.assertEqual(shortlist([record])["review_only"],[])
        with self.assertRaises(ValueError):
            shortlist([example()]*4)

    def test_chinese_request_and_existing_receipt(self):
        item = dict(example(),body="表格\r\n欢迎 AI 协助解答。#OneForAllHelp\r\n")
        self.assertEqual(shortlist([item])["review_only"],[item["html_url"]])
        self.assertEqual(shortlist([item],[1])["review_only"],[])
