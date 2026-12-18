"""Build the Inventory and Installation flow guides from the approved Work Order Flow Guide page.

The page engine (styles, chart, side panel, logic view) is copied unchanged from
../Work_Order_Flow_Guide.html. Only the words and the flow data change, so the three guides look and
work the same. A change to the engine of the Work Order guide reaches the other two on the next build.

1. Read ../Work_Order_Flow_Guide.html.
2. Swap the page words (title, header, footnote, source link) for the guide's own.
3. Swap the data block (links, templates, boxes, phases, arrows, paths, conflicts, systems) for
   <guide>.data.js, plus <guide>.templates.json when the guide has email templates.
4. Write ../<Guide>_Flow_Guide.html.

Run: python3 -I build.py        then: node check.js     (checks the data of both guides)
"""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, '..')
MUTED = 'style="font-size:14px;color:var(--mut)'
GUIDES = {
    'installation': dict(
        file='Installation_Flow_Guide.html',
        title='Installation Flow Guide',
        about='An interactive flow chart of the Trajekt installation process, from a signed contract to a machine installed on site.',
        heading='The Installation flow, step by step',
        intro='From a signed contract to a machine installed on site, with reassemblies and disassemblies. Click any box to see what happens, '
              'which tools are involved, who owns the data, and what to do by hand if an automation breaks.',
        question='1. What kind of install is it?',
        footnote='Built from the Installation Tools Doc, the 4 live n8n workflows and the Airtable base (Installs, Contracts, Work Orders, '
                 'Machines, Facility), read on 2026-12-17. Install statuses are a multi-select: they can be set by hand and do not have to be in order.',
        source=('Installation Tools Doc', 'https://docs.google.com/document/d/1NO4ZPxRNDfqMkTTIHm6ZxkwbRPSjqcnoJFx9kjXpgAI/edit'),
    ),
    'inventory': dict(
        file='Inventory_Flow_Guide.html',
        title='Inventory Flow Guide',
        about='An interactive flow chart of how parts move in and out of Trajekt stock: purchase orders, returns, work orders, warehouse moves and ball orders.',
        heading='The Inventory flow, step by step',
        intro='Every way a part moves in or out of stock: purchase orders, returns to a vendor, work orders, warehouse moves and ball orders. '
              'Click any box to see what happens, which tools are involved, who owns the data, and what to do by hand if an automation breaks.',
        question='1. What kind of movement is it?',
        footnote='Built from the Inventory Tools Doc, the 7 live n8n workflows and the Airtable base (Inventory, Moving Parts, Movement Logs, '
                 'Warehouse, Purchase Orders), read on 2026-12-17.',
        source=('Inventory Tools Doc', 'https://docs.google.com/document/d/1Ct7HuwehAhVTkL8Wyq2rnOO5BtN9d1kdjLPJZ8_1RSg/edit'),
    ),
}
INFERRED = ' Anything marked <span class="chip c-inf">Inferred: confirm</span> is my best guess, not a documented fact.'
CONFLICTS = ('<h2>Where the doc and the live setup disagree</h2><p style="color:var(--mut);margin-top:0">Checked against the live automations '
             'and Airtable on 2026-12-17. Some are exact names an automation depends on, so fix them first.</p>')


def swap(page, pattern, new, flags=0):
    """Replace the one place in the page that matches. ! stops when the reference page no longer has it"""
    found = re.findall(pattern, page, flags)
    assert len(found) == 1, f'{len(found)} matches for {pattern[:60]}'
    return re.sub(pattern, lambda _: new, page, flags=flags)


def build(name, guide):
    page = open(os.path.join(ROOT, 'Work_Order_Flow_Guide.html'), encoding='utf-8').read()
    data = open(os.path.join(HERE, name + '.data.js'), encoding='utf-8').read()
    templates_file = os.path.join(HERE, name + '.templates.json')
    templates = json.load(open(templates_file, encoding='utf-8')) if os.path.exists(templates_file) else {}

    # the reference has one long dash, in a style comment. House rule: none in any page we write.
    page = swap(page, 'safety card \u2014 numbered', 'safety card: numbered')
    # the reference legend still shows automations in blue. The boxes are light red since 2026-12-09.
    page = swap(page, re.escape('<i style="background:var(--lb)"></i>Automation (n8n)'), '<i style="background:#f2b8b8"></i>Automation (n8n)')
    page = swap(page, r'<title>.*?</title>', f"<title>{guide['title']}</title>")
    page = swap(page, r'<meta name="claude:search" content=".*?">', f'<meta name="description" content="{guide["about"]}">')
    page = swap(page, r'<h1>.*?</h1>\s*<p>.*?</p>', f"<h1>{guide['heading']}</h1>\n  <p>{guide['intro']}</p>", re.S)
    page = swap(page, r'<span class="l">.*?</span>', f'<span class="l">{guide["question"]}</span>')
    # MUTED holds "var(--mut)": the brackets must be read as plain text, not as a pattern group
    page = swap(page, rf'<p {re.escape(MUTED)};margin-top:22px">.*?</p>', f'<p {MUTED};margin-top:22px">{guide["footnote"]}{INFERRED}</p>')
    page = swap(page, r'<h2>Conflicts in the source doc</h2><p [^>]*>.*?</p>', CONFLICTS)
    label, url = guide['source']
    page = swap(page, rf'<p {re.escape(MUTED)}">Source: .*?</p>', f'<p {MUTED}">Source: <a href="{url}">{label}</a></p>')

    # ! the reference's own C and S lists go first: once the new data is in, "const C=[" would match the new list
    page = swap(page, r"const C=\[.*?\];\n(?=document\.getElementById\('cfl'\))", '', re.S)
    page = swap(page, r"const S=\[.*?\];\n(?=document\.getElementById\('sys'\))", '', re.S)
    # the reference names its 6 templates inside the panel code. Each guide names its own in TN.
    page = swap(page, r"\$\{\{asana:'Asana task'.*?\}\[k\]\}", '${TN[k]}')
    # * the data file defines L, TN, N, PH, E, P, C and S. T (the email templates) comes from the JSON file.
    block = f'const T={json.dumps(templates, ensure_ascii=False, indent=1)};\n{data.strip()}\n'
    page = swap(page, r'const L=\{.*?\n(?=const KIND=)', block, re.S)

    open(os.path.join(ROOT, guide['file']), 'w', encoding='utf-8').write(page)
    print(f"{guide['file']}: {len(page):,} characters")


def main():
    for name, guide in GUIDES.items():
        if os.path.exists(os.path.join(HERE, name + '.data.js')):
            build(name, guide)


if __name__ == '__main__':
    main()
