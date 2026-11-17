#!/usr/bin/env python3
"""A small offline HTML QA check for website changes.
Independent sample for a junior frontend/full-stack/QA application, not employer code.
Run: python check.py page.html | Tests: python check.py --test
Checks duplicate IDs, missing image alt attributes, missing document language,
and links to missing fragment IDs. Does not render CSS, execute JS, or claim WCAG compliance.
"""
from html.parser import HTMLParser
import json
import sys

class Page(HTMLParser):
    def __init__(self):
        super().__init__(); self.ids=set(); self.refs=[]; self.issues=[]; self.lang=False
    def handle_starttag(self, tag, attrs):
        a=dict(attrs)
        if tag=='html': self.lang=bool((a.get('lang') or '').strip())
        if 'id' in a:
            if a['id'] in self.ids: self.issues.append('duplicate-id:'+a['id'])
            self.ids.add(a['id'])
        if tag=='img' and 'alt' not in a: self.issues.append('image-missing-alt')
        if tag=='a' and (a.get('href') or '').startswith('#') and len(a['href'])>1:
            self.refs.append(a['href'][1:])

def check(html):
    p=Page(); p.feed(html); p.close()
    if not p.lang: p.issues.append('missing-document-language')
    p.issues.extend('missing-fragment:'+x for x in p.refs if x not in p.ids)
    return p.issues

def tests():
    import unittest
    class Test(unittest.TestCase):
        def test_valid(self): self.assertEqual(check('<html lang="en"><p id="x"></p><a href="#x">Go</a></html>'),[])
        def test_dup(self): self.assertIn('duplicate-id:x',check('<html lang="en"><i id="x"></i><b id="x"></b></html>'))
        def test_alt(self): self.assertIn('image-missing-alt',check('<html lang="en"><img src="x"></html>'))
        def test_decorative(self): self.assertEqual(check('<html lang="en"><img alt="" src="x"></html>'),[])
        def test_fragment(self): self.assertIn('missing-fragment:x',check('<html lang="en"><a href="#x">Go</a></html>'))
        def test_forward_ref(self): self.assertEqual(check('<html lang="en"><a href="#x">Go</a><p id="x"></p></html>'),[])
        def test_external(self): self.assertEqual(check('<html lang="en"><a href="https://example.org/#x">Go</a></html>'),[])
        def test_language(self): self.assertIn('missing-document-language',check('<html lang=" "></html>'))
    r=unittest.TextTestRunner().run(unittest.defaultTestLoader.loadTestsFromTestCase(Test))
    if not r.wasSuccessful(): raise SystemExit(1)

if __name__=='__main__':
    if sys.argv[1:]==['--test']: tests()
    elif len(sys.argv)==2:
        with open(sys.argv[1],encoding='utf-8') as f: issues=check(f.read())
        print(json.dumps({'ok':not issues,'issues':issues},indent=2))
        raise SystemExit(bool(issues))
    else: print(__doc__)
