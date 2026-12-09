"""Summarize the A2 ORFS/OpenSTA metrics into results/flow.json."""
import argparse
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]


def last_metric(path, key):
    if not path.exists():
        return None
    values = re.findall(r'"' + re.escape(key) + r'"\s*:\s*([-+0-9.eE]+|null)', path.read_text())
    if not values or values[-1] == 'null':
        return None
    return float(values[-1])


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--logs', type=Path, required=True)
    parser.add_argument('--out', type=Path, default=ROOT / 'results' / 'flow.json')
    args = parser.parse_args()
    logs = args.logs
    keys = {
        'setup_ws_ns': ('6_report.json', 'finish__timing__setup__ws'),
        'hold_ws_ns': ('6_report.json', 'finish__timing__hold__ws'),
        'tns_ns': ('6_report.json', 'finish__timing__setup__tns'),
        'instance_count': ('6_report.json', 'finish__design__instance__count'),
        'instance_area_um2': ('6_report.json', 'finish__design__instance__area'),
        'drc_errors': ('5_2_route.json', 'detailedroute__route__drc_errors'),
        'antenna_violating_nets': ('5_2_route.json', 'detailedroute__antenna__violating__nets'),
        'antenna_violating_pins': ('5_2_route.json', 'detailedroute__antenna__violating__pins'),
    }
    result = {name: last_metric(logs / f, k) for name, (f, k) in keys.items()}
    result['pass'] = (result['setup_ws_ns'] is not None and result['setup_ws_ns'] >= 0
                      and result['hold_ws_ns'] is not None and result['hold_ws_ns'] >= 0
                      and result['drc_errors'] == 0
                      and result['antenna_violating_nets'] == 0
                      and result['antenna_violating_pins'] == 0)
    args.out.write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
