# Phase 2 human tests: The Ridge (PENDING HUMAN)

Build and serve the game: `npm run build`, then `npx vite preview --port 4173`. Open
`http://localhost:4173/?power=low-power` in Chrome. Use headphones. Record each answer in
`RESULTS.csv`: one row per tester and test, `yes` or `no`, with a note for every `no`.

## 1. The walk, on the reference laptop (§17 P2 gate, §10 frame time)
Use an Intel Iris Xe-class laptop (an integrated GPU, no discrete GPU) at 1920 × 1080.
1. Sign the form. Let the drive play without touching anything until the car stops.
2. Walk, with no teleporting, to the guard hut. Lift the radio, take the keycard, and read the log book.
3. Walk to Tess and take her hand.
4. Walk to each of the four relay towers: from the gate they stand north-east, west, south-west and south-east, on hilltops, each a lattice mast with a dish. Hold interact at the junction box at each tower's foot.
5. Decline or accept the radio offer, as you like.
6. Wait for night, then walk to the facility door and swipe the keycard.
7. Before the door, open the console (F12) and run `__echoesBoot.frameStats()`. Write the `p95Ms` value in the notes.

Pass: you reach the end card without getting stuck, and `p95Ms` is under 16.7.

## 2. The three Choice 1 outcomes change the world
Play to Tess three times, starting fresh each time: clear the site data with F12, Application, Storage, Clear site data.
- Take her hand.
- Take her pack instead.
- Walk away after she calls out.

Pass: each run, Tess's pose and her pack afterwards differ, and someone who did not play can tell from a screenshot which choice was made.

## 3. Controller (§9 feature 6)
Use a controller with dual rumble, for example an Xbox controller. Sprint until Maren's heart races, then stand near a Shadow Walker at night.

Pass: you feel a two-beat heartbeat (strong, then weak) that speeds up with her heart. Where the controller has trigger rumble, the triggers pulse too. Turning haptics off on the consent form stops all of it.

## 4. The desktop radio (SQ-02, §9 honesty rules)
Repair all four towers and accept the offer.

Pass, all of these:
- A small radio window opens and stays on top of other windows.
- It plays Ashmoor's broadcast and shows the line on air.
- Its Off button closes it and the sound stops.
- Closing it with the window's own close box also stops the sound.
- Nothing else ever opens without being asked.

## 5. The date on the car radio (§13 beat 1)
During the drive, turn the dial (A and D, or the left stick) to the presenter's station.

Pass: with subtitles off (Settings are not built yet, so cover the bottom of the screen), you can write down the date the presenter says.
