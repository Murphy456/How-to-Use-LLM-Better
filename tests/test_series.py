"""Series build contract: public routes, isolation and publication boundaries."""
import json
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from build_series import build

class SeriesBuild(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.root=Path(self.temp.name)
        (self.root/'series.json').write_text(json.dumps({'schema_version':1,'name':'AI协同','base_path':'/How-to-Use-LLM-Better/','courses':['courses/first/course.json','courses/second/course.json','courses/draft/course.json']}))
        for slug,status in [('first','published'),('second','published'),('draft','draft')]:
            p=self.root/'courses'/slug;p.mkdir(parents=True)
            (p/'course.json').write_text(json.dumps({'schema_version':1,'slug':slug,'title':slug+'课程','summary':'完成任务','level':'入门','topics':['文字' if slug=='first' else '数据'],'audience':'普通读者','prerequisites':'无需编程','outcomes':['交出文件'],'status':status,'updated_at':'2026-12-09','catalog':'catalog.json','resources':'resources.json'}))
            (p/'lesson.md').write_text('# '+slug+'章节\n\n## 检查成果\n\n完成自己的文件。\n')
            (p/'catalog.json').write_text(json.dumps({'schema_version':2,'modules':[{'id':'one','slug':'task','title':slug+'章节','stage':'共同基础','source':f'courses/{slug}/lesson.md','task':None,'sections':[],'prerequisites':[]}]}))
            (p/'resources.json').write_text(json.dumps({'resources':[]}))
    def tearDown(self):self.temp.cleanup()
    def test_registered_courses_are_browsable_and_drafts_have_no_output(self):
        out=self.root/'dist';build(self.root,out)
        home=(out/'index.html').read_text()
        self.assertIn('AI协同',home);self.assertIn('first课程',home);self.assertIn('second课程',home)
        self.assertNotIn('draft课程',home);self.assertFalse((out/'courses/draft').exists())
        lesson=(out/'courses/first/lessons/task/index.html').read_text()
        self.assertIn('first章节',lesson);self.assertNotIn('second章节',lesson)
        self.assertTrue((out/'courses/first/slides/task/index.html').exists())
        self.assertIn('first课程',(out/'courses/first/index.html').read_text())
        self.assertNotIn('/draft/',(out/'sitemap.xml').read_text())
    def test_rebuild_is_deterministic_and_does_not_touch_sources(self):
        out=self.root/'dist';source=self.root/'courses/first/lesson.md';before=source.read_bytes()
        build(self.root,out);first={p.relative_to(out):p.read_bytes() for p in out.rglob('*') if p.is_file()}
        build(self.root,out);second={p.relative_to(out):p.read_bytes() for p in out.rglob('*') if p.is_file()}
        self.assertEqual(first,second);self.assertEqual(source.read_bytes(),before)
    def test_invalid_catalog_references_are_rejected_before_cleaning_output(self):
        out=self.root/'dist';out.mkdir();(out/'keep.txt').write_text('last good build')
        path=self.root/'courses/first/catalog.json';d=json.loads(path.read_text());d['modules'][0]['prerequisites']=['missing'];path.write_text(json.dumps(d))
        with self.assertRaises(ValueError):build(self.root,out)
        self.assertEqual((out/'keep.txt').read_text(),'last good build')

if __name__=='__main__':unittest.main()
