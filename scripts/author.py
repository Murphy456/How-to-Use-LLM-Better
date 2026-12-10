"""Find source paragraphs, preview safely, and publish an already saved revision."""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import argparse
import shutil
import subprocess
import tempfile
import threading
import time

from build_series import ROOT, build, load_series
from check_series import check


def locate(root, query=''):
    matches=[]
    for course in load_series(root)[1]:
        for unit in course['modules']:
            path=root/unit['source']
            for number,line in enumerate(path.read_text(encoding='utf-8').splitlines(),1):
                if (query and query.casefold() in line.casefold()) or (not query and line.startswith('# ')):
                    matches.append((course['title'],unit['number'],unit['title'],unit['source'],number,line))
    return matches


def preview_build(root=ROOT):
    """Validate in a sibling directory before replacing the last usable preview."""
    with tempfile.TemporaryDirectory(prefix='course-preview-',dir=root.parent) as temporary:
        stage=Path(temporary)/'site'
        build(root,stage)
        report=check(root,stage)
        if report['errors']:raise ValueError('\n'.join(report['errors']))
        output=root/'dist'
        if output.exists():
            if not (output/'build-manifest.json').is_file():raise ValueError('dist不是带构建标记的预览目录')
            output.rename(Path(temporary)/'previous')
        stage.rename(output)
    return report


def snapshot(root):
    paths=[root/'series.json']
    for folder in ('courses','shared','site','scripts'):
        paths.extend(p for p in (root/folder).rglob('*') if p.is_file() and '__pycache__' not in p.parts)
    return tuple((str(p),p.stat().st_mtime_ns,p.stat().st_size) for p in sorted(paths))


def preview(port):
    report=preview_build()
    server=ThreadingHTTPServer(('127.0.0.1',port),partial(SimpleHTTPRequestHandler,directory=str(ROOT/'dist')))
    server.daemon_threads=True
    worker=threading.Thread(target=server.serve_forever,daemon=True);worker.start()
    print(f'预览已生成：{report["chapters"]}章。打开 http://127.0.0.1:{port}/author/index.html',flush=True)
    print('保存课程原稿后会自动重建；刷新浏览器看结果。Ctrl+C结束。',flush=True)
    previous=snapshot(ROOT)
    try:
        while True:
            time.sleep(.8)
            current=snapshot(ROOT)
            if current!=previous:
                previous=current
                try:
                    preview_build();print('已更新预览，刷新页面即可。',flush=True)
                except Exception as error:
                    print('本次未更新，保留上一次可用预览：'+str(error),flush=True)
    except KeyboardInterrupt:
        pass
    finally:
        server.shutdown();server.server_close()


def publish(push=False):
    if push:
        status=subprocess.check_output(['git','status','--porcelain'],cwd=ROOT,text=True)
        if status.strip():raise ValueError('请先保存、提交并合并本次原稿；工作区仍有未提交内容。')
        subprocess.run(['git','fetch','origin','main'],cwd=ROOT,check=True)
        head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()
        main=subprocess.check_output(['git','rev-parse','origin/main'],cwd=ROOT,text=True).strip()
        if head!=main:raise ValueError('当前版本与远端main不同，请先合并并同步最新原稿再发布。')
    preview_build()
    subprocess.run(['python','-m','unittest','discover','-s','tests'],cwd=ROOT,check=True)
    from publish_series import prepare
    result=prepare(record=False)
    if push:
        subprocess.run(['git','push','origin',result['local_release_commit']+':refs/heads/pages-site'],cwd=ROOT,check=True)
        print('发布版本已推送。请在GitHub Actions确认Pages部署成功，再打开线上页核对。')
    else:
        print('候选版本已检查，尚未发布。正式更新线上页面时运行：python scripts/author.py publish --push')


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    commands=parser.add_subparsers(dest='command',required=True)
    find=commands.add_parser('find',help='按原文关键词查找段落');find.add_argument('query',nargs='?',default='')
    view=commands.add_parser('preview',help='生成并自动更新本地预览');view.add_argument('--port',type=int,default=8000)
    send=commands.add_parser('publish',help='检查并准备发布版本');send.add_argument('--push',action='store_true',help='将已合并原稿的发布版本推送到pages-site')
    args=parser.parse_args()
    try:
        if args.command=='find':
            for course,number,title,path,line,text in locate(ROOT,args.query):
                print(f'{course} / 第{number}章 {title}\n{path}:{line}  {text}\n')
        elif args.command=='preview':preview(args.port)
        else:publish(args.push)
    except (ValueError,subprocess.CalledProcessError,OSError) as error:
        parser.exit(1,str(error)+'\n')


if __name__=='__main__':main()
