# Picture test: what is it made with? (P1 gate)

**What this decides.** The P1 gate in the design document (§17) requires that **image 1** "reads as pen and ink in a blind test": at least **4 of 5 people**, seeing it alone, say it is a **drawing, ink, sketch or comic** (or a plain synonym, such as "pen drawing", "illustration in ink", "graphic novel panel"). Images 2 to 4 are extra information for tuning and do not decide the gate.

**You need:** 5 people who have not seen the game or this folder, a screen that shows each image full screen, and a copy of `RESULTS.csv`.

**Do not prime them.** Do not say "game", "3D", "render", "drawing", "ink" or "computer" before or during the test. Do not show them the folder name or any other file here.

## Steps for each person (about 3 minutes)

1. Open `image-1.png` full screen, with nothing else visible. Ask exactly: *"What do you think this picture was made with?"*
2. Write down their first answer word for word. Do not ask follow-up questions that suggest an answer. If they ask what you mean, repeat the question once.
3. Repeat for `image-2.png`, `image-3.png` and `image-4.png`, one at a time, same question.
4. Copy the answers into `RESULTS.csv`, one row per image.

## Scoring (after all five people)

- An image-1 answer **passes** if it names a drawn or inked medium: drawing, ink, pen, sketch, comic, graphic novel, illustration by hand, etching, woodcut, cartoon. It **fails** if it names a computer, 3D, render, video game, CGI, photo or "filter", even alongside a passing word ("a 3D render made to look like a sketch" fails).
- The scoring list is repeated in `ANSWER-KEY.md` with what each image shows. Open it only after all five people are done.
- **Gate: PASS** if 4 or 5 of the 5 image-1 answers pass. Otherwise **FAIL**: record what people said; the look is tuned in `src/core/tuning.ts` (section "Ink"), not in code.

Record the outcome at the bottom of `RESULTS.csv` and in `PHASE-1-REPORT.md`, "Human gates".
