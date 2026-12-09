"""核对实际生成的模拟文件、状态边界和假设算术，不执行外部API。"""
import datetime as _series_datetime
from zoneinfo import ZoneInfo as _SeriesZoneInfo
from course_checks import verify_unit, modules
from pathlib import Path
from decimal import Decimal
import json
import re

ROOT = Path(__file__).resolve().parents[2]
REPORT_DIR = ROOT / 'docs/verification/ai-collaboration-basics/series-regression'
REPORT_DIR.mkdir(parents=True, exist_ok=True)
CASE = ROOT / 'courses/ai-collaboration-basics/materials/A02_读书会API'


def check():
    errors = []
    records = [json.loads((CASE / '证据' / f'模拟_{i:02}.json').read_text()) for i in range(1, 7)]
    stages = ['simulated_success', 'simulated_model_error', 'simulated_success', 'simulated_success', 'simulated_client_block', 'simulated_server_rejection']
    statuses = [200, 400, 200, 200, None, 401]
    for record, stage, status in zip(records, stages, statuses):
        if record['stage'] != stage or record['simulated_http_status'] != status:
            errors.append(f"状态错误：{record['attempt']}")
        label = record['_teaching']
        if label['evidence_type'] != 'teaching_simulation' or label['real_api_call'] or not label['usage_is_assumed'] or label['real_api_spend_cny'] != 0:
            errors.append(f"模拟边界缺失：{record['attempt']}")
    first, wrong, recovered, transfer, removed, revoked = records
    if first['request']['messages'] != wrong['request']['messages'] or wrong['request']['messages'] != recovered['request']['messages']:
        errors.append('错误恢复误改业务输入')
    if first['request']['model'] != recovered['request']['model'] or first['request']['model'] == wrong['request']['model']:
        errors.append('模型名错误与恢复对照不符')
    for field in ['credential_id', 'configured', 'revoked']:
        if len({r['simulation_state'][field] for r in [first, wrong, recovered]}) != 1:
            errors.append('局部修改意外改变凭据状态：' + field)
    if recovered['simulation_state'] != transfer['simulation_state']:
        errors.append('迁移意外改变配置')
    if removed['body'] is not None or removed['simulation_state']['configured']:
        errors.append('客户端移除不应有服务端响应')
    if not revoked['simulation_state']['configured'] or not revoked['simulation_state']['revoked'] or removed['simulation_state']['credential_id'] != revoked['simulation_state']['credential_id']:
        errors.append('凭据撤销示例与客户端移除混淆')
    checks = []
    expected = [
        (first, ['周末读书会', '2026年12月12日15:00–16:00', '青禾空间二楼讨论室', '最多12人', '一本书和笔记本']),
        (recovered, ['周末读书会', '2026年12月12日15:00–16:00', '青禾空间二楼讨论室', '最多12人', '一本书和笔记本']),
        (transfer, ['周末手作课', '2026年12月19日10:00–11:30', '青禾空间一楼工坊', '最多8人', '围裙和水杯']),
    ]
    for record, facts in expected:
        body = record['body']['choices'][0]['message']['content']
        matched = all(f in body and f in record['request']['messages'][0]['content'] for f in facts)
        matched = matched and '已报名' in body and '未提供费用、联系电话或再次报名方式' in body and '教学模拟' in body
        checks.append({'attempt': record['attempt'], 'facts_matched': matched})
        if not matched:
            errors.append('业务事实不符：' + record['attempt'])
    for record, filename in [(first, '主任务_结果.md'), (transfer, '迁移任务_结果.md')]:
        if record['body']['choices'][0]['message']['content'] not in (CASE / '证据' / filename).read_text():
            errors.append('独立正文与模拟信封不一致：' + filename)
    ledger = json.loads((CASE / '证据/模拟用量账本.json').read_text())
    inputs = outputs = 0
    costs = Decimal(0)
    for record in records:
        if record['stage'] == 'simulated_success':
            usage = record['body']['usage']
            if usage['total_tokens'] != usage['prompt_tokens'] + usage['completion_tokens']:
                errors.append('假设用量加总错误：' + record['attempt'])
            expected_cost = (Decimal(usage['prompt_tokens']) * 2 + Decimal(usage['completion_tokens']) * 8) / 1000000
            if Decimal(str(record['assumed_cost_cny'])) != expected_cost:
                errors.append('假设费用公式错误：' + record['attempt'])
            inputs += usage['prompt_tokens']
            outputs += usage['completion_tokens']
            costs += expected_cost
        elif record['assumed_cost_cny'] is not None or (record['body'] and 'usage' in record['body']):
            errors.append('失败样例不应被填成实际用量或零收费')
    if (ledger['assumed_input_tokens'], ledger['assumed_output_tokens'], ledger['assumed_total_tokens'], Decimal(str(ledger['assumed_total_cost_cny']))) != (inputs, outputs, inputs + outputs, costs):
        errors.append('模拟账本与记录不符')
    if ledger['real_api_calls'] != 0 or ledger['real_api_spend_cny'] != 0:
        errors.append('模拟账本误记真实消费')
    script = (CASE / '演练器.mjs').read_text()
    if re.search(r'\bfetch\s*\(|node:https?\b|XMLHttpRequest|\bWebSocket\b', script):
        errors.append('固定样例回放脚本含网络入口')
    lecture = (ROOT / 'courses/ai-collaboration-basics/lessons/A02_API接入.md').read_text()
    verify_unit("A02", lecture, errors)
    unit = next(m for m in modules() if m["id"] == "A02")
    minutes = [s["minutes"] for s in unit["sections"]]
    report = {"checked_on": _series_datetime.datetime.now(_SeriesZoneInfo("Asia/Shanghai")).date().isoformat(),
        'date': '2026-12-01',
        'scope': 'GPT编写正文＋本地固定样例回放；仅模拟验收',
        'errors': errors,
        'simulated_records_checked': len(records),
        'stages': stages,
        'simulated_statuses': statuses,
        'business_fact_checks': checks,
        'assumed_totals': {'input_tokens': inputs, 'output_tokens': outputs, 'total_tokens': inputs + outputs, 'cost_cny': str(costs)},
        'real_api_calls': 0,
        'real_api_spend_cny': 0,
        'real_api_implementation_verified': False,
        'lesson_minutes': minutes,
        'simulation_file_checks_passed': not errors,
        'limits': ['状态码、模型名、用量和单价均为教学设定', '不证明外部API连通或真实凭据撤销', '未记录目标学员独立模拟效果或实际课程时长'],
    }
    (REPORT_DIR / 'Issue10_准备材料检查.json').write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n')
    return report


if __name__ == '__main__':
    report = check()
    print(json.dumps(report, ensure_ascii=False, indent=2))
    raise SystemExit(bool(report['errors']))
