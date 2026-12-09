"""Compatibility command: validate the series learner site."""
import json
from check_series import check
if __name__=='__main__':
    report=check();print(json.dumps(report,ensure_ascii=False,indent=2));raise SystemExit(bool(report['errors']))
