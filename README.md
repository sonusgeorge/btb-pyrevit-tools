# BTB Tools (pyRevit)

Free Revit tools from Bridge to BIM. They run in [pyRevit](https://github.com/pyrevitlabs/pyRevit) and appear on their own **BTB Tools** tab in the ribbon.

## Tools

### Auto Number Views

**Where to find it:** BTB Tools tab, Sheets panel

<img src="docs/auto-number-views/window.png" alt="The Auto Number Views window, with a choice between numbering by row and by column" width="440">

**The problem.** Revit does not let two views on a sheet have the same number. To swap two numbers by hand, you first have to give one of the views a temporary number.

**What the tool does.** It numbers all the views on the open sheet 1, 2, 3... in order, starting at the top left. Numbers that are already used are swapped safely.

**How to use it**

1. Open a sheet.
2. Click **Auto Number Views**.
3. Choose **By row** (left to right, then down) or **By column** (top to bottom, then right).
4. Click **Number views**.

**Good to know**

- It replaces the numbers the views have now.
- Legends and schedules are skipped.
- Views do not move, and their titles stay the same.
- One Undo (Ctrl+Z) reverses everything.
- If Revit refuses a number, the tool puts all the old numbers back and tells you.

**Tested in:** Revit 2024 and 2027, with pyRevit 7.1.0. It is written to work in Revit 2025 and 2026 too, but has not been run in them. It has not been tested on a workshared model where someone else owns the sheet.

## Install

1. Install [pyRevit](https://github.com/pyrevitlabs/pyRevit).
2. On this page, click **Code**, then **Download ZIP**, and extract it to a folder you will keep.
3. In Revit, open the **pyRevit** tab and click **Settings**.
4. Under **Custom Extension Directories**, click **Add folder** and choose the folder that contains `BTB Tools.extension`. Do not choose `BTB Tools.extension` itself.
5. Click **Save Settings and Reload**. The **BTB Tools** tab appears in the ribbon.

## How these tools are made

I plan each tool, decide how it should work and test it in Revit. An AI assistant (Claude) helps with the research, writes the code and explains it to me.

## Licence

The code is free to use, change and share under the [MIT licence](LICENSE). The Bridge to BIM name and logo are not part of that licence.
