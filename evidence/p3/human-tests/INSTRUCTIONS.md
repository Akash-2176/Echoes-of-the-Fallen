# Phase 3 human tests: the facility (PENDING HUMAN)

Build and serve the game: `npm run build`, then `npx vite preview --port 4173`. Open
`http://localhost:4173/?power=low-power` in Chrome. Use headphones. Record each answer in
`RESULTS.csv`: one row per tester and test, `yes` or `no`, with a note for every `no`.

## 1. The Labs on foot, on the reference laptop (§10 frame time)
Use an Intel Iris Xe-class laptop at 1920 × 1080. Play Level 1 to the facility door, then:
1. Read the three breaker logs and set the breakers in the order they give.
2. Walk corridor A with the camera raised (right mouse) and find the writing on the wall.
3. Walk past the furniture in lab B and the cold room. Something in there is not furniture.
4. In the Vorne lab, play the tape and pick up Helen's pages.
5. Before containment, open the console (F12) and run `__echoesBoot.frameStats()`. Write `p95Ms` in the notes.

Pass: you reach containment without getting stuck, and `p95Ms` is under 16.7.

## 2. Choice 2 changes the world
Start from containment three times. Use the same save: copy it with F12, Application, IndexedDB before choosing, or replay.
- Turn the valve and let the figure out.
- Walk away through the side door.
- Pull the lever and purge the cell.

Pass: each time, the cell looks different afterwards, and so does the first Wards hall. Someone who did not play can tell from a screenshot of the hall which choice was made.

## 3. The Wards, Resolve and the father
1. Listen to the whispers in the ward hall. Do they seem to come from places in the room?
2. Stand near a voice until Resolve runs out. Do the controls drift, and do you hear your own voice?
3. In the heart of the maze, hold the chair to sit with him. Replay: photograph him. Replay: hold his hand.

Pass: the three outcomes look clearly different, both in the heart and in Vorne's office, and the absorb outcome leaves flour on Maren's sleeves.

## 4. The wraith tell (§7)
Play with Tess taken by the Angel in Level 1. In the Wards, listen to the thing that talks like her.

Pass: you can hear that one word in each sentence is slightly flat, and that it is not Tess.

## 5. The haunted tab (§9)
With the haunted-tab row on in the consent form, switch to another tab for ten seconds while in the Labs, then come back.

Pass: the tab's title and icon changed only while you were away. Something nearby has turned. With the row off, nothing changes.

## 6. Fear, not confusion
After tests 1 to 3, answer: did you always know what you could do next? Was anything frightening because it was unclear rather than because it was meant to be?
