# Document check: Ctrl+F and a screen reader on the 3D journal page (P1)

**What this checks.** §9 feature 9 and §18 ("screen reader pass on documents"): the journal page drawn on the 3D notebook is real HTML. The automated run (`tools/p1-documents.mjs`) already proves selection by mouse drag, `window.find`, and the text in Chrome's accessibility tree. Two things only a person can check: Chrome's own **find bar** (Ctrl+F), and a **screen reader** speaking the page.

**You need:** Windows with Chrome 157 or later, the project folder, Node.js, about 10 minutes. One tester is enough.

## Setup

1. In the project folder run `npm install` once, then `npm run dev`.
2. Open `http://localhost:5173/lab/ink.html` in Chrome. Wait until the tab title reads **ink lab ready** (the ward room with an open notebook on the bed).
3. The view starts on the room. Press F12, open the Console and run `__inkLab.set({ eye: [-2.06, 0.93, 0.33], yawDeg: 26.6, pitchDeg: -44.4 }); __inkLab.render()` to look down at the notebook. Close the developer tools.

## A. Find bar

1. Press **Ctrl+F** and type `Lake Hollow`.
2. Expected: the find bar says **1/1** and an amber highlight appears over the words *Lake Hollow* on the 3D page.
3. Type `thirty-nine years`. Expected: **1/1**, highlight on those words.
4. Type `basement`. Expected: **0/0** (the word is not on the page).

## B. Screen reader (Windows Narrator: Ctrl+Win+Enter)

1. With Narrator on, click once on the page, then press **Caps Lock+Right arrow** repeatedly (Narrator's "next item").
2. Expected: Narrator reads the heading **"Ashmoor"**, then **"October 2026"**, then the page's sentences in order, starting "The road up from Lake Hollow is gravel now."

## C. Drag to select

1. Drag the mouse across *flashlight, two batteries* on the 3D page.
2. Expected: those words turn amber; Ctrl+C then paste into Notepad gives `flashlight, two batteries`.

Fill in `RESULTS.csv`. Any "no" is a failure: note exactly what happened.
