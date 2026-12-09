"""Regressions for learner-visible routes, old bookmarks and generated assets."""
from pathlib import Path
import json
import re
import sys
import unittest
import tempfile
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from check_course import check
from build_course import reader_sources
from build_public_assets import validate_timeline


class CourseReading(unittest.TestCase):
    def test_all_routes_and_resources_are_reachable(self):
        report = check()
        self.assertEqual(report['errors'], [], '\n'.join(report['errors']))

    def test_old_lesson_addresses_have_one_destination(self):
        for name in ['M01', 'M02', 'M03', 'M04', 'M05', 'M06', 'M07', 'M08']:
            path = next((ROOT / '05-课程文稿').glob(name + '_*.md'))
            text = path.read_text()
            self.assertIn('继续阅读', text)
            self.assertLess(len(text), 1200)
            self.assertNotRegex(text, r'^## L\d', '旧地址不能继续暴露第二套课程正文')

    def test_poster_and_public_experience_use_separate_materials(self):
        poster = (ROOT / 'learn/poster.html').read_text()
        experience = (ROOT / 'learn/experience.html').read_text()
        self.assertIn('松果社区', poster)
        self.assertIn('青禾帆布袋', experience)
        self.assertIn('38×34', experience)
        self.assertIn('39元', experience)
        self.assertIn('自制', experience)

    def test_decks_have_working_navigation_contract(self):
        data = json.loads((ROOT / 'course/catalog.json').read_text())
        for unit in data['modules']:
            text = (ROOT / 'slides' / (unit['slug'] + '.html')).read_text()
            self.assertIn('id="previous"', text)
            self.assertIn('id="next"', text)
            self.assertIn('ArrowRight', text)
            self.assertIn('aria-live="polite"', text)
            self.assertNotRegex(text, r'<h[123][^>]*>\s*[A-Z]\d{2}\b')

    def test_api_stays_simulated_and_help_is_optional(self):
        api = (ROOT / 'learn/api.html').read_text()
        guide = (ROOT / 'learn/start.html').read_text()
        self.assertIn('没有真实外部调用或消费', api)
        self.assertIn('按需要查阅', guide)
        self.assertIn('不需要先完成一套电脑基础练习', guide)
        glossary = (ROOT / 'learn/materials/03-参考资料/大模型概念速查.html').read_text()
        for word in ['Token', 'RAG', 'Embedding', 'Fine-tuning', 'Inference', 'Reasoning']:
            self.assertIn(word, glossary)

    def test_catalog_change_requires_regeneration(self):
        raw = (ROOT / 'course/catalog.json').read_text()
        load = json.loads
        changed = load(raw)
        changed['modules'][2]['stage'] = '阶段变更测试'
        with patch('check_course.json.loads', side_effect=lambda text, *a, **kw: changed if text == raw else load(text, *a, **kw)):
            report = check()
        self.assertTrue(any('课程目录修改后尚未重建入口' in e for e in report['errors']))

    def test_reader_routes_respect_the_supplied_root(self):
        data = json.loads((ROOT / 'course/catalog.json').read_text())
        unit = next(m for m in data['modules'] if m['id'] == 'B01')
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / unit['source']
            source.parent.mkdir(parents=True)
            source.write_text('# 临时课程')
            routes = reader_sources(data, root)
            self.assertEqual(routes[source], root / 'learn/poster.html')

    def test_unsupported_video_size_is_rejected(self):
        timeline = {'size': [1920, 1080], 'fps': 25, 'scenes': [{'seconds': 5}]}
        with self.assertRaisesRegex(ValueError, '720×1280'):
            validate_timeline(timeline)

    def test_original_numbered_bookmark_remains_reachable(self):
        self.assertIn('id="b0101-先看看这张图要替谁办事6分钟"', (ROOT / 'learn/poster.html').read_text())


if __name__ == '__main__':
    unittest.main()
