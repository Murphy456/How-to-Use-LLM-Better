"""Public build behavior for shared terminology and retired learner paths."""
import json
from pathlib import Path
import sys,tempfile,unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from build_series import build

class SharedTerminology(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.root=Path(self.temp.name)
        (self.root/'series.json').write_text(json.dumps({'schema_version':1,'name':'AI协同','courses':['course/course.json'],'glossary':'shared/terms.json'}))
        p=self.root/'course';p.mkdir();(self.root/'shared').mkdir()
        (p/'course.json').write_text(json.dumps({'slug':'course','title':'课程','summary':'起步','status':'published','level':'入门','topics':['基础'],'audience':'新手','prerequisites':'无需基础','outcomes':['能起步'],'updated_at':'2026-12-09','catalog':'catalog.json','resources':'resources.json'}))
        (p/'catalog.json').write_text(json.dumps({'schema_version':2,'modules':[{'id':'one','slug':'one','title':'第一章','stage':'起步','source':'course/one.md'}]}))
        (p/'resources.json').write_text('{"resources":[]}')
        (p/'one.md').write_text('# 第一章\n\n上下文影响回答。再说上下文。[上下文](https://example.com)与`上下文`保持原样。\n')
        self.data={'schema_version':1,'categories':[{'id':'input','title':'输入与对话'}],'terms':[{'id':'context','title':'上下文','aliases':['Context'],'category':'input','level':'基础','brief':'本次回答能参考的信息。','explanation':'不等于全部历史。','example':'更新时间。','impact':'核对输入。','confusion':'不等于训练。','related':[],'sources':[{'label':'定义来源','url':'https://example.com/definition'}],'legacy_anchors':['上下文context']}]}
        self.save()
    def save(self):(self.root/'shared/terms.json').write_text(json.dumps(self.data,ensure_ascii=False))
    def tearDown(self):self.temp.cleanup()
    def test_shared_definition_is_browsable_and_first_occurrence_is_linked(self):
        out=self.root/'dist';build(self.root,out)
        glossary=(out/'glossary/index.html').read_text()
        for text in ['id="context"','id="上下文context"','Context','本次回答能参考的信息。','定义来源']:self.assertIn(text,glossary)
        lesson=(out/'courses/course/lessons/one/index.html').read_text()
        self.assertEqual(lesson.count('class="term-ref"'),1)
        self.assertIn('glossary/index.html#context',lesson)
        self.assertIn('<code>上下文</code>',lesson)
        self.assertIn('<a href="https://example.com">上下文</a>',lesson)
    def test_retired_guide_and_fragments_can_move_to_another_course_path(self):
        series=json.loads((self.root/'series.json').read_text())
        series.update({'compatibility':'legacy.json','legacy_course_slug':'course','redirects':[
            {'from':'learn/start.html','to':'courses/course/lessons/one/index.html','source':'old.md','anchors':{'旧标题':'courses/course/lessons/one/index.html#新起点'}},
            {'from':'slides/start.html','to':'courses/course/slides/one/index.html'}]})
        (self.root/'series.json').write_text(json.dumps(series))
        (self.root/'old.md').write_text('# 已迁移\n')
        (self.root/'course/one.md').write_text('# 第一章\n\n## 新起点\n\n上下文。')
        (self.root/'legacy.json').write_text(json.dumps({'entries':[],'old_generated':['learn/start.html','slides/start.html'],'legacy_anchors':{'old.md':[{'id':'旧标题','heading':'旧标题'}]}}))
        out=self.root/'dist';build(self.root,out)
        alias=(out/'learn/start.html').read_text()
        self.assertIn('id="旧标题"',alias)
        self.assertIn('courses/course/lessons/one/index.html#新起点',alias)
        self.assertIn('location.replace',alias)
    def test_invalid_term_identifier_preserves_the_previous_complete_build(self):
        out=self.root/'dist'
        for invalid in ['missing_id','Missing','missing "link title"']:
            with self.subTest(target=invalid):
                (self.root/'course/one.md').write_text('# 第一章\n\n有效正文。\n')
                build(self.root,out);previous=(out/'index.html').read_bytes()
                (self.root/'course/one.md').write_text('# 第一章\n\n[不应丢失旧构建](term:'+invalid+')\n')
                with self.assertRaises(ValueError):build(self.root,out)
                self.assertTrue((out/'index.html').is_file(),'无效术语引用不得清空上次可用构建')
                self.assertEqual((out/'index.html').read_bytes(),previous)
    def test_inline_explanations_leave_form_and_editable_content_untouched(self):
        (self.root/'course/one.md').write_text('# 第一章\n\n<select><option>上下文</option></select>\n\n<div contenteditable="true"><p>上下文</p></div>\n\n普通正文：上下文。\n')
        out=self.root/'dist';build(self.root,out)
        lesson=(out/'courses/course/lessons/one/index.html').read_text()
        self.assertIn('<option>上下文</option>',lesson)
        self.assertIn('<div contenteditable="true"><p>上下文</p></div>',lesson)
        self.assertIn('普通正文：<a class="term-ref"',lesson)
    def test_missing_redirect_fragment_is_rejected_before_cleaning_output(self):
        out=self.root/'dist';build(self.root,out);previous=(out/'index.html').read_bytes()
        path=self.root/'series.json';series=json.loads(path.read_text())
        series['redirects']=[{'from':'retired.html','to':'courses/course/lessons/one/index.html#does-not-exist'}]
        path.write_text(json.dumps(series))
        with self.assertRaisesRegex(ValueError,'迁移目标锚点不存在'):build(self.root,out)
        self.assertEqual((out/'index.html').read_bytes(),previous)

if __name__=='__main__':unittest.main()
