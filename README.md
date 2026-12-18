# Documentation

Guides for Trajekt Operations. Each guide is one page that you open in your browser.

| Guide | What it covers |
|---|---|
| `Work_Order_Flow_Guide.html` | A work order, from the customer ticket to the technician's invoice |
| `Installation_Flow_Guide.html` | An install, from the signed contract to the machine on site |
| `Inventory_Flow_Guide.html` | Every way a part moves in or out of stock |
| `Fillout_Retool_Setup_Guide.html` | How to connect your AI to Fillout and Retool, and what to ask it. With videos. |

## How to open a guide

1. Click the file name in the list above.
2. Click the download button at the top right of the file (the arrow that points down).
3. Open the downloaded file. It opens in your browser.

GitHub shows the code of the page, not the page itself. That is why you download it.

## How to use a flow guide

- Click a box to see the steps, the tools, the owner, and what to do by hand if an automation breaks.
- Click a red box (an automation) to see how it decides.
- Pick a start at the top of the page, then press **Walk through it**.
- A line marked **Inferred: confirm** is a best guess. A line marked **Needs info** is an open question.

## Rules

- The guides describe the automations. They do not change them.
- If a guide is wrong, tell Elliot.

## For the AI

- **Installation and Inventory guides:** edit `source/<guide>.data.js`. Then run `python3 source/build.py` and `node source/check.js`. Do not edit the built `.html` of these two guides.
- **Work Order guide:** edit `Work_Order_Flow_Guide.html` directly. It is also the page engine: `build.py` copies its styles and scripts into the other two guides. After you change it, run the build and the check again.
- **Setup guide:** edit `source/setup/page.html`. Then run `python3 source/build_setup.py`, which puts the videos and screenshots inside the page. To record a terminal video again, run `source/setup/record.sh <name>`: it runs the commands of `source/setup/<name>.cmds` for real.
- **Facts:** check each sentence against the live n8n workflow before you write it. `source/digest.py` writes a text digest of each workflow in `source/facts/` (read only, needs `N8N_API_KEY` in the environment). Do not commit `source/facts/`.
- **Markers:** start a sentence with `~` for a guess and with `?` for an open question.
- **Wording:** short words, short sentences, one instruction in each sentence. No long dashes.
- **Look at the page:** open the built guide in a browser after each change. No line may cross a box.
