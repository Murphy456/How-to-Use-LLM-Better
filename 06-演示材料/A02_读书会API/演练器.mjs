// 教师复现工具：只回放本轮GPT已编写的内容，不连接网络或调用模型。
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const base = path.dirname(fileURLToPath(import.meta.url));
export const data = JSON.parse(fs.readFileSync(path.join(base, '演练数据.json'), 'utf8'));

export function simulate(state, task, id) {
  const teaching = {
    evidence_type: 'teaching_simulation',
    real_api_call: false,
    content_origin: data.content_origin,
    protocol_and_usage_origin: data.metadata_origin,
    usage_is_assumed: true,
    real_api_spend_cny: 0,
  };
  const record = {
    _teaching: teaching,
    attempt: id,
    simulation_state: { ...state },
    request: { model: state.model, messages: [{ role: 'user', content: data.tasks[task].input }] },
    simulated_http_status: null,
    body: null,
    assumed_cost_cny: null,
  };
  if (!state.configured) {
    record.stage = 'simulated_client_block';
    record.explanation = '教学设定：本机模拟配置已移除，停在客户端，不产生服务端响应。';
  } else if (state.revoked) {
    record.stage = 'simulated_server_rejection';
    record.simulated_http_status = 401;
    record.body = { error: { code: 'SIM_CREDENTIAL_REVOKED', message: '教学设定：这份模拟凭据已撤销。' } };
  } else if (state.model !== data.model_placeholder) {
    record.stage = 'simulated_model_error';
    record.simulated_http_status = 400;
    record.body = { error: { code: 'SIM_INVALID_MODEL', message: '教学设定：模型占位名无效，请恢复SIM-GPT-CURRENT。' } };
  } else {
    record.stage = 'simulated_success';
    const example = data.tasks[task];
    record.simulated_http_status = 200;
    record.body = {
      id: `SIM-A02-${id}`,
      object: 'chat.completion',
      model: data.model_placeholder,
      choices: [{ index: 0, finish_reason: 'stop', message: { role: 'assistant', content: example.result } }],
      usage: { ...example.assumed_usage },
    };
    record.assumed_cost_cny = Number(((example.assumed_usage.prompt_tokens * data.assumed_rates_cny_per_million.input + example.assumed_usage.completion_tokens * data.assumed_rates_cny_per_million.output) / 1e6).toFixed(8));
  }
  return record;
}

export function exercise() {
  const state = { credential_id: 'SIM-CREDENTIAL-1', configured: true, revoked: false, model: data.model_placeholder };
  const records = [simulate(state, 'main', '01')];
  state.model = 'SIM-WRONG-MODEL';
  records.push(simulate(state, 'main', '02'));
  state.model = data.model_placeholder;
  records.push(simulate(state, 'main', '03'));
  records.push(simulate(state, 'transfer', '04'));
  state.configured = false;
  records.push(simulate(state, 'transfer', '05'));
  // 重新选用同一教学占位凭据，才能对比客户端移除与服务端撤销。
  state.configured = true;
  state.revoked = true;
  records.push(simulate(state, 'transfer', '06'));
  return records;
}

if (process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  const out = path.join(base, '证据');
  fs.mkdirSync(out, { recursive: true });
  const records = exercise();
  for (const record of records) fs.writeFileSync(path.join(out, `模拟_${record.attempt}.json`), JSON.stringify(record, null, 2) + '\n');
  const successes = records.filter(r => r.stage === 'simulated_success');
  const ledger = {
    evidence_type: 'teaching_simulation',
    usage_origin: '固定教学数值，不是分词器计数或API用量',
    rates_origin: '假设单价，不是当前产品报价',
    attempts: records.length,
    simulated_successes: successes.length,
    assumed_input_tokens: successes.reduce((n, r) => n + r.body.usage.prompt_tokens, 0),
    assumed_output_tokens: successes.reduce((n, r) => n + r.body.usage.completion_tokens, 0),
    assumed_total_tokens: successes.reduce((n, r) => n + r.body.usage.total_tokens, 0),
    assumed_total_cost_cny: Number(successes.reduce((n, r) => n + r.assumed_cost_cny, 0).toFixed(8)),
    real_api_calls: 0,
    real_api_spend_cny: 0,
    note: '失败与客户端拦截未设教学用量；不能据此推断真实失败请求是否计费。',
  };
  fs.writeFileSync(path.join(out, '模拟用量账本.json'), JSON.stringify(ledger, null, 2) + '\n');
  fs.writeFileSync(path.join(out, '主任务_结果.md'), '# GPT编写的模拟结果\n\n' + data.tasks.main.result + '\n');
  fs.writeFileSync(path.join(out, '迁移任务_结果.md'), '# GPT编写的模拟结果\n\n' + data.tasks.transfer.result + '\n');
  console.log(JSON.stringify({ mode: 'teaching_simulation', attempts: records.length, real_api_calls: 0 }));
}
