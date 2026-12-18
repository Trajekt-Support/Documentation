"""Turn the email text of four live n8n steps into the copy-paste templates of the Installation guide.

Read only: one GET per workflow. The email body in n8n is HTML with merge tags. A person who writes the
email by hand needs the same words with blanks, so each merge tag becomes "[ ]".

Run: N8N_API_KEY=... python3 templates.py        (writes installation.templates.json next to this file)
"""
import html
import json
import os
import re
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
N8N = 'https://trajektsports.app.n8n.cloud/api/v1/workflows/'
# template key -> (workflow id, name of the step that holds the email text)
SOURCES = {
    'logistics': ('ZzTE9ElGK2w7fQ4g', '7. Create Email Draft Support'),
    'booking': ('N06weQMKSGNSNynr', '12. Draft the booking email, no paperwork uploaded'),
    'finance': ('buu1BoUXxHJcocyF', '3. Email finance'),
    'customer': ('buu1BoUXxHJcocyF', '4. Sends Draft email to CS Ops'),
}
# "isReassembly ? 'Reassembled' : 'Installed'": two quoted texts picked by a yes/no test
EITHER_OR = re.compile(r"""\?\s*(['"])(.*?)\1\s*:\s*(['"])(.*?)\3\s*$""", re.S)


def blank(tag):
    """What a merge tag reads as in the template."""
    choice = EITHER_OR.search(tag)
    # * the "no" side is the plain install wording (not a reassembly, not an Asia league)
    return choice.group(4) if choice else '[ ]'


def as_text(body):
    """The email as plain text: merge tags become blanks, HTML line breaks become new lines."""
    text = body[1:] if body.startswith('=') else body
    text = re.sub(r'\{\{(.*?)\}\}', lambda tag: blank(tag.group(1)), text, flags=re.S)
    # a line break typed in the n8n field shows nothing in the email: only the HTML tags break lines
    text = re.sub(r'\s*\n\s*', ' ', text)
    text = re.sub(r'<(p|h\d|ul)[^>]*>|</(p|h\d|ul)>', '\n\n', text)
    text = re.sub(r'<br\s*/?>|</li>|</div>', '\n', text)
    text = re.sub(r'<li[^>]*>', '- ', text)
    text = html.unescape(re.sub(r'<[^>]+>', '', text))
    # * house rule: no long dash in any Trajekt writing, so the template uses a plain hyphen
    text = text.replace(' \u2014 ', ' - ').replace('\u2014', '-')
    lines = [re.sub(r'[ \t]+', ' ', line).strip() for line in text.split('\n')]
    return re.sub(r'\n{3,}', '\n\n', '\n'.join(lines)).strip()


def main():
    key = os.environ['N8N_API_KEY']
    workflows, templates = {}, {}
    for name, (workflow_id, step) in SOURCES.items():
        if workflow_id not in workflows:
            request = urllib.request.Request(N8N + workflow_id, headers={'X-N8N-API-KEY': key})
            workflows[workflow_id] = json.load(urllib.request.urlopen(request, timeout=60))
        node = next(node for node in workflows[workflow_id]['nodes'] if node['name'] == step)
        subject = as_text(node['parameters'].get('subject', ''))
        templates[name] = f"Subject: {subject}\n\n{as_text(node['parameters']['message'])}"
        print(f'{name}: {len(templates[name]):,} characters')
    json.dump(templates, open(os.path.join(HERE, 'installation.templates.json'), 'w'), indent=1, ensure_ascii=False)


if __name__ == '__main__':
    main()
