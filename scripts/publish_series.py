"""Prepare a tested Pages commit using an isolated index; never push implicitly."""
from pathlib import Path
import argparse,json,os,subprocess,tempfile
from build_series import ROOT,build
from check_series import check

def git(*args,env=None):
    return subprocess.check_output(['git',*args],cwd=ROOT,env=env,text=True).strip()

def prepare(record=True):
    build();report=check()
    if report['errors']:raise SystemExit('\n'.join(report['errors']))
    subprocess.run(['git','fetch','origin','pages-site'],cwd=ROOT,check=True)
    parent=git('rev-parse','origin/pages-site')
    with tempfile.TemporaryDirectory() as temporary:
        env={**os.environ,'GIT_INDEX_FILE':str(Path(temporary)/'pages-index')}
        flags=('--git-dir='+str(ROOT/'.git'),'--work-tree='+str(ROOT/'dist'))
        git(*flags,'read-tree','--empty',env=env)
        git(*flags,'add','-A',env=env)
        tree=git(*flags,'write-tree',env=env)
        commit=git('commit-tree',tree,'-p',parent,'-m','Publish AI collaboration series learner site',env=env)
    result={'previous_site_commit':parent,'release_tree':tree,'local_release_commit':commit,'site':'https://murphy456.github.io/How-to-Use-LLM-Better/','status':'prepared_not_pushed','validation':report}
    path=ROOT/'docs/verification/ai-collaboration-basics/release-preparation.json'
    if record:path.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps(result,ensure_ascii=False,indent=2))
    return result

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--prepare',action='store_true',required=True)
    parser.parse_args();prepare()
