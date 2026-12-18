"""Write a short text digest of each n8n workflow that the Inventory and Installation guides describe.

Read only: one GET per workflow, nothing is run and nothing is changed in n8n.

1. Fetch each workflow fresh from n8n.
2. Print its notes (README, What breaks, lane notes).
3. Walk the steps from each trigger and print what each step reads, decides, writes or sends.

Run: N8N_API_KEY=... python3 digest.py        (writes facts/<name>.txt next to this file. Never commit facts/.)
"""
import json
import os
import re
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
N8N = 'https://trajektsports.app.n8n.cloud/api/v1/workflows/'
WORKFLOWS = {
    'install_1_new_sale_alert': 'cGG9lrEqLy44es2C',
    'install_2_logistic_call': 'ZzTE9ElGK2w7fQ4g',
    'install_3_machine_shipment': 'N06weQMKSGNSNynr',
    'install_4_installation_complete': 'buu1BoUXxHJcocyF',
    'install_0_readme': 'kIqLJoj0KPD92pJ2',
    'inventory_purchase_order': 'jdcUlfWf46hPHyYr',
    'inventory_stock_adjustment': 'rNmTT327SUQ76eyo',
    'inventory_wheel_swap': 'hQcQmJ2k6jwc01pX',
    'inventory_shopify': 'Fq5w4TWXLSRRGYRo',
    'inventory_add_part': 'VAsr4mJu8ryEAerE',
    'inventory_low_stock': 'UUXaTiN6uqKKGJDf',
}
# long enough to keep a full email body or decision, short enough to read 11 workflows in one sitting
TEXT_LIMIT, NOTE_LIMIT = 700, 2500
TRIGGERS = ('webhook', 'Trigger', 'trigger')


def short(value, limit=TEXT_LIMIT):
    text = value if isinstance(value, str) else json.dumps(value, ensure_ascii=False)
    text = re.sub(r'\s+', ' ', text).strip()
    return text if len(text) <= limit else text[:limit] + ' [...]'


def picked(value):
    """The readable name of a resource picker (table, channel, folder), else its raw value."""
    if isinstance(value, dict):
        return value.get('cachedResultName') or value.get('value') or ''
    return value or ''


def conditions(parameters):
    """Each test of an IF, Filter or Switch step as 'left operation right'."""
    found = []

    def walk(node):
        if isinstance(node, dict):
            if 'leftValue' in node and 'operator' in node:
                operator = node['operator']
                found.append(f"{node['leftValue']} {operator.get('operation', '')} {node.get('rightValue', '')}".strip())
            for value in node.values():
                walk(value)
        elif isinstance(node, list):
            for value in node:
                walk(value)

    walk(parameters)
    return found


def facts(node):
    """The few settings of a step that say what it does."""
    kind, p = node['type'].split('.')[-1], node.get('parameters', {})
    if kind == 'webhook':
        return f"path={p.get('path')} method={p.get('httpMethod', 'GET')}"
    if kind in ('if', 'filter', 'switch'):
        return 'tests: ' + short(' | '.join(conditions(p)) or p)
    if kind == 'slack':
        channel = picked(p.get('channelId')) or picked(p.get('user')) or picked(p.get('options', {}).get('channelId'))
        return f"{p.get('resource', 'message')}/{p.get('operation', 'post')} to={channel} text={short(p.get('text', ''))}"
    if kind == 'gmail':
        options = p.get('options', {})
        return (f"{p.get('resource', 'message')}/{p.get('operation', 'send')} to={short(p.get('sendTo', ''), 200)} cc={short(options.get('ccList', ''), 200)} "
                f"subject={short(p.get('subject', ''), 200)} body={short(p.get('message', ''))}")
    if kind == 'airtable':
        columns = list((p.get('columns') or {}).get('value', {}) or {})
        return f"{p.get('operation', 'read')} base={picked(p.get('base'))} table={picked(p.get('table'))} formula={short(p.get('filterByFormula', ''), 250)} columns={short(columns, 400)}"
    if kind == 'code':
        return 'code: ' + short(p.get('jsCode') or p.get('pythonCode') or '', 500)
    if kind == 'httpRequest':
        return f"{p.get('method', 'GET')} {short(p.get('url', ''), 250)}"
    if kind == 'set':
        names = [a.get('name') for a in (p.get('assignments') or {}).get('assignments', [])]
        return 'sets: ' + short(names or p.get('jsonOutput') or p, 400)
    if kind == 'stickyNote':
        return ''
    return short({k: (picked(v) if isinstance(v, dict) and '__rl' in v else v) for k, v in p.items()}, 400)


def digest(workflow):
    lines = [f"# {workflow['name']}", f"id {workflow['id']} | active {workflow['active']} | version {workflow.get('versionId')} | updated {workflow.get('updatedAt')}", '']
    nodes = {node['name']: node for node in workflow['nodes']}

    lines.append('## Notes on the canvas')
    for node in workflow['nodes']:
        if node['type'].endswith('stickyNote'):
            lines += [short(node['parameters'].get('content', ''), NOTE_LIMIT), '']

    lines.append('## Steps, walked from each trigger')
    links = workflow.get('connections', {})
    waiting = [name for name, node in nodes.items() if any(word in node['type'] for word in TRIGGERS)]
    seen = set()
    while waiting:
        name = waiting.pop(0)
        if name in seen or name not in nodes:
            continue
        seen.add(name)
        node = nodes[name]
        outputs = links.get(name, {}).get('main', [])
        # an IF step has two outputs (true, false) and a Switch has one per rule, so keep them apart
        targets = ' || '.join(', '.join(link['node'] for link in output or []) or 'nothing' for output in outputs) or 'END'
        off = ' (DISABLED)' if node.get('disabled') else ''
        lines += [f"- {name} [{node['type'].split('.')[-1]}]{off}", f"    {facts(node)}", f"    next: {targets}"]
        waiting += [link['node'] for output in outputs for link in output or []]
    unreached = [name for name, node in nodes.items() if name not in seen and not node['type'].endswith('stickyNote')]
    if unreached:
        lines += ['', 'Not connected to a trigger: ' + ', '.join(unreached)]
    return '\n'.join(lines) + '\n'


def main():
    key = os.environ['N8N_API_KEY']
    os.makedirs(os.path.join(HERE, 'facts'), exist_ok=True)
    for name, workflow_id in WORKFLOWS.items():
        request = urllib.request.Request(N8N + workflow_id, headers={'X-N8N-API-KEY': key})
        workflow = json.load(urllib.request.urlopen(request, timeout=60))
        text = digest(workflow)
        open(os.path.join(HERE, 'facts', name + '.txt'), 'w').write(text)
        print(f"{name}: {len(workflow['nodes'])} nodes, {len(text):,} characters")


if __name__ == '__main__':
    main()
