"""真实重建与播放器时钟回归。浏览器布局仍需另测。"""
from pathlib import Path
import json, shutil, subprocess, sys, tempfile, unittest

ROOT=Path(__file__).resolve().parents[1]

class MediaWorkflow(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp=tempfile.TemporaryDirectory()
        cls.root=Path(cls.temp.name)
        (cls.root/'courses/ai-collaboration-basics/production').mkdir(parents=True)
        shutil.copy(ROOT/'courses/ai-collaboration-basics/production/build_materials.py',cls.root/'courses/ai-collaboration-basics/production/build_materials.py')
        cls.target=cls.root/'courses/ai-collaboration-basics/materials/T4_视频'
        cls.target.mkdir(parents=True)
        project=json.loads((ROOT/'courses/ai-collaboration-basics/materials/T4_视频/timeline.json').read_text())
        project['scenes'][0]['title']='编辑重建验证'
        project['scenes'][0]['caption']='这是编辑后的字幕。'
        project['scenes'][0]['duration']=9
        project['scenes'][1]['duration']=11
        (cls.target/'timeline.json').write_text(json.dumps(project,ensure_ascii=False))
        subprocess.run([sys.executable,str(cls.root/'courses/ai-collaboration-basics/production/build_materials.py')],check=True,capture_output=True)

    @classmethod
    def tearDownClass(cls):
        cls.temp.cleanup()

    def test_edits_survive_rebuild_and_change_outputs(self):
        project=json.loads((self.target/'timeline.json').read_text())
        self.assertEqual(project['scenes'][0]['title'],'编辑重建验证')
        self.assertIn('这是编辑后的字幕。',(self.target/'字幕.srt').read_text())
        self.assertIn('00:00:09,000',(self.target/'字幕.srt').read_text())
        self.assertNotEqual((self.target/'镜头01.png').read_bytes(),(ROOT/'courses/ai-collaboration-basics/materials/T4_视频/镜头01.png').read_bytes())

    def test_player_advances_at_60hz_pauses_seeks_and_finishes(self):
        js=r"""
const fs=require('fs'),vm=require('vm'),assert=require('assert');
const markup=fs.readFileSync(process.argv[1],'utf8');
const script=markup.match(/<script>([\s\S]*?)<\/script>/)[1];
const elements={};
for(const k of ['n','t','d','c','clock','play'])elements[k]={textContent:''};
let val=0;
elements.seek={get value(){return String(val)},set value(x){val=Math.round(Math.max(0,Math.min(45,Number(x)))*10)/10}};
let next;
const context=vm.createContext({document:{querySelector:s=>elements[s.slice(1)]},requestAnimationFrame:f=>{next=f}});
vm.runInContext(script,context);
next(0);elements.play.onclick();
for(let i=1;i<=12;i++)next(i*1000/60);
assert(Number(elements.seek.value)>0,'60Hz播放必须推进');
elements.play.onclick();const paused=elements.clock.textContent;next(300);assert.equal(elements.clock.textContent,paused);
elements.seek.value=12;elements.seek.oninput();assert(elements.clock.textContent.startsWith('12.0'));
elements.play.onclick();next(400);for(let i=1;i<=50;i++)next(400+i*1000);
assert.equal(Number(elements.seek.value),45);assert.equal(elements.play.textContent,'播放');
elements.play.onclick();next(50500);assert(Number(elements.seek.value)>0 && Number(elements.seek.value)<45,'播完后重播必须从头推进');
"""
        result=subprocess.run(['node','-e',js,str(self.target/'分镜预览.html')],capture_output=True)
        self.assertEqual(result.returncode,0,result.stderr.decode())

    def test_error_exercise_changes_subtitle_not_fact_card(self):
        bad=json.loads((self.target/'教学错误时间线.json').read_text())
        self.assertIn('15:00',bad['scenes'][1]['detail'])
        self.assertIn('30分',bad['scenes'][1]['caption'])
        self.assertTrue((self.target/'教学错误字幕预览.html').exists())
        self.assertIn('30分',(self.target/'教学错误字幕.srt').read_text())
        self.assertNotIn('30分',(self.target/'字幕.srt').read_text())

if __name__=='__main__':unittest.main()
