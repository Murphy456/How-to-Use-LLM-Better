"""Learner routes, legacy bookmarks and preserved teaching contracts."""
from pathlib import Path
import json,re,sys,unittest

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
from check_series import check
from build_public_assets import validate_timeline

COURSE=ROOT/'courses/ai-collaboration-basics'
OUT=ROOT/'dist'

def lesson(slug,deck=False):
    return (OUT/'courses/ai-collaboration-basics'/('slides' if deck else 'lessons')/slug/'index.html').read_text()

class CourseReading(unittest.TestCase):
    def test_all_routes_and_resources_are_reachable(self):
        report=check();self.assertEqual(report['errors'],[], '\n'.join(report['errors']))
    def test_old_lesson_addresses_have_one_destination(self):
        for name in ['M01','M02','M03','M04','M05','M06','M07','M08']:
            path=next((COURSE/'lessons').glob(name+'_*.md'));text=path.read_text()
            self.assertIn('继续阅读',text);self.assertLess(len(text),1200)
            self.assertNotRegex(text,r'^## L\d','旧地址不能暴露第二套课程正文')
    def test_poster_and_public_experience_use_separate_materials(self):
        poster=lesson('poster');experience=lesson('experience')
        self.assertIn('松果社区',poster);self.assertIn('青禾帆布袋',experience)
        for fact in ['38×34','39元','自制']:self.assertIn(fact,experience)
    def test_decks_have_working_navigation_contract(self):
        data=json.loads((COURSE/'catalog.json').read_text())
        script=(OUT/'assets/series.js').read_text()
        for unit in data['modules']:
            text=lesson(unit['slug'],True)
            for marker in ['id="previous"','id="next"','aria-live="polite"']:self.assertIn(marker,text)
            self.assertNotRegex(text,r'<h[123][^>]*>\s*[A-Z]\d{2}\b')
        self.assertIn('ArrowRight',script);self.assertIn('ArrowLeft',script)
    def test_api_stays_simulated_and_help_is_optional(self):
        api=lesson('api');guide=lesson('start')
        self.assertIn('没有真实外部调用或消费',api)
        self.assertIn('ai-foundations',guide);self.assertIn('location.replace',guide)
        intro=(OUT/'courses/ai-collaboration-basics/index.html').read_text()
        self.assertIn('先导课：AI 协同先导课',intro)
        glossary=(OUT/'glossary/index.html').read_text()
        for word in ['Token','RAG','Embedding','Fine-tuning','Inference','Reasoning']:self.assertIn(word,glossary)
    def test_unsupported_video_size_is_rejected(self):
        with self.assertRaisesRegex(ValueError,'720×1280'):
            validate_timeline({'size':[1920,1080],'fps':25,'scenes':[{'seconds':5}]})
    def test_original_numbered_bookmark_remains_reachable(self):
        anchor='b0101-先看看这张图要替谁办事6分钟'
        self.assertIn('id="'+anchor+'"',lesson('poster'))
        aliases=json.loads((OUT/'compatibility.json').read_text())
        old=next(x for x in aliases if x['old']=='learn/poster.html')
        self.assertEqual(next(x['mode'] for x in old['anchors'] if x['id']==anchor),'exact')
    def test_no_production_sources_or_logs_in_learner_output(self):
        self.assertFalse((OUT/'docs').exists());self.assertFalse((OUT/'scripts').exists())
        self.assertFalse(list(OUT.rglob('*.py')))
        self.assertEqual(json.loads((OUT/'build-manifest.json').read_text())['sources']['series.json'],__import__('hashlib').sha256((ROOT/'series.json').read_bytes()).hexdigest())

if __name__=='__main__':unittest.main()
