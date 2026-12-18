"""Build Fillout_Retool_Setup_Guide.html: one page that works alone, with its videos and screenshots inside.

A person downloads one file from GitHub and opens it, so the media cannot sit in a folder next to it.

1. Read setup/page.html (the words and the layout).
2. Replace each {{media:<file>}} with the file from setup/media/, written into the page as base64.
3. Write ../Fillout_Retool_Setup_Guide.html.

To make a video again: setup/record.sh <name>   (it runs the commands of setup/<name>.cmds for real)
Run: python3 source/build_setup.py
"""
import base64
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
SETUP = os.path.join(HERE, 'setup')
OUT = os.path.join(HERE, '..', 'Fillout_Retool_Setup_Guide.html')
KIND = {'.mp4': 'video/mp4', '.jpg': 'image/jpeg', '.png': 'image/png'}


def inline(match):
    """One media file as a data address that the browser reads from the page itself."""
    name = match.group(1)
    data = open(os.path.join(SETUP, 'media', name), 'rb').read()
    return f"data:{KIND[os.path.splitext(name)[1]]};base64,{base64.b64encode(data).decode()}"


def main():
    page = open(os.path.join(SETUP, 'page.html'), encoding='utf-8').read()
    # ! house rule: no long dash in any page we write
    assert '—' not in page, 'the page holds a long dash'
    used = re.findall(r'\{\{media:([^}]+)\}\}', page)
    page = re.sub(r'\{\{media:([^}]+)\}\}', inline, page)
    open(OUT, 'w', encoding='utf-8').write(page)
    print(f'Fillout_Retool_Setup_Guide.html: {len(page) / 1e6:.2f} MB, {len(used)} media files inside ({", ".join(sorted(set(used)))})')


if __name__ == '__main__':
    main()
