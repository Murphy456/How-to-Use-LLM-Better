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
    def test_courses_can_share_one_public_help_source(self):
        shared=self.root/'shared';shared.mkdir();(shared/'help.md').write_text('# 操作帮助\n\n按需查阅。')
        for slug in ('first','second'):
            path=self.root/'courses'/slug/'resources.json'
            path.write_text(json.dumps({'resources':[{'source':'shared/help.md','route':'help/index.html','index':True}]}))
        out=self.root/'dist';build(self.root,out)
        self.assertIn('按需查阅',(out/'help/index.html').read_text())
        self.assertIn('help/index.html',(out/'courses/second/materials/index.html').read_text())
    def test_legacy_owner_does_not_change_when_courses_are_reordered(self):
        path=self.root/'series.json';data=json.loads(path.read_text())
        data.update({'courses':['courses/second/course.json','courses/first/course.json'],'compatibility':'legacy.json','legacy_course_slug':'first'})
        path.write_text(json.dumps(data))
        (self.root/'legacy.json').write_text(json.dumps({'entries':[],'old_generated':['learn/task.html','slides/task.html'],'legacy_anchors':{}}))
        out=self.root/'dist';build(self.root,out)
        entries=json.loads((out/'compatibility.json').read_text())
        self.assertEqual(next(x['target'] for x in entries if x['old']=='learn/task.html'),'courses/first/lessons/task/index.html')
    def test_conflicting_resource_route_preserves_previous_build(self):
        out=self.root/'dist';build(self.root,out);before=(out/'index.html').read_bytes()
        path=self.root/'courses/first/resources.json'
        path.write_text(json.dumps({'resources':[{'source':'courses/first/lesson.md','route':'index.html'}]}))
        with self.assertRaises(ValueError):build(self.root,out)
        self.assertEqual((out/'index.html').read_bytes(),before)
    def test_required_task_cannot_silently_disappear(self):
        out=self.root/'dist';build(self.root,out);before=(out/'index.html').read_bytes()
        path=self.root/'courses/first/catalog.json';data=json.loads(path.read_text())
        data['modules'][0]['task']='courses/first/missing-task.md';path.write_text(json.dumps(data))
        with self.assertRaises(ValueError):build(self.root,out)
        self.assertEqual((out/'index.html').read_bytes(),before)
    def test_compatibility_changes_require_regeneration(self):
        from check_series import check
        path=self.root/'series.json';data=json.loads(path.read_text())
        data.update({'compatibility':'legacy.json','legacy_course_slug':'first'});path.write_text(json.dumps(data))
        legacy=self.root/'legacy.json';legacy.write_text(json.dumps({'entries':[],'old_generated':[],'legacy_anchors':{}}))
        out=self.root/'dist';build(self.root,out)
        changed=json.loads(legacy.read_text());changed['description']='updated mapping';legacy.write_text(json.dumps(changed))
        self.assertTrue(any('来源修改后尚未重建' in error for error in check(self.root,out)['errors']))
    def test_each_course_uses_its_own_learning_path_and_entry(self):
        path=self.root/'courses/second/course.json';data=json.loads(path.read_text())
        data.update({'learning_path':'先比较两种数据口径，再交付自己的分析。','start_unit':'task','format':['图文']})
        path.write_text(json.dumps(data));out=self.root/'dist';build(self.root,out)
        intro=(out/'courses/second/index.html').read_text()
        self.assertIn('先比较两种数据口径',intro)
        self.assertNotIn('先做一项共同基础任务',intro)
        self.assertNotIn('先看简短导读',intro)
    def test_course_can_recommend_a_separate_foundation_course(self):
        path=self.root/'courses/first/course.json';data=json.loads(path.read_text())
        data['guide_course']='second';path.write_text(json.dumps(data))
        out=self.root/'dist';build(self.root,out)
        intro=(out/'courses/first/index.html').read_text()
        self.assertIn('href="../second/index.html"',intro)
        self.assertIn('先导课：second课程',intro)
        reading=(out/'courses/first/lessons/task/index.html').read_text()
        self.assertNotIn('second章节',reading)
    def test_changed_catalog_requires_regeneration(self):
        from check_series import check
        out=self.root/'dist';build(self.root,out)
        path=self.root/'courses/first/catalog.json';data=json.loads(path.read_text())
        data['modules'][0]['stage']='阶段变更';path.write_text(json.dumps(data))
        self.assertTrue(any('来源修改后尚未重建' in error for error in check(self.root,out)['errors']))
    def test_invalid_catalog_references_are_rejected_before_cleaning_output(self):
        out=self.root/'dist';out.mkdir();(out/'keep.txt').write_text('last good build')
        path=self.root/'courses/first/catalog.json';d=json.loads(path.read_text());d['modules'][0]['prerequisites']=['missing'];path.write_text(json.dumps(d))
        with self.assertRaises(ValueError):build(self.root,out)
        self.assertEqual((out/'keep.txt').read_text(),'last good build')

if __name__=='__main__':unittest.main()
