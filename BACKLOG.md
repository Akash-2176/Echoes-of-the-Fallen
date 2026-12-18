# Backlog

Work the design document asks for that is deliberately scheduled for a later phase. Each entry says where in the document it comes from, why it is waiting, and the phase that closes it. An entry is struck through, with the commit, once done.

| # | Item | Source | Why it waits | Phase |
|---|---|---|---|---|
| 1 | Consent form reopenable from Settings | §9 | The Settings screen does not exist until P5. The form must not promise a menu that is not there (DECISIONS #9). | P5 |
| ~~2~~ | ~~Mesh characters in a worker~~ | §10 start-up ("generation runs in workers") | Tess (about 19 s) and Maren's hands (about 16 s) mesh on the GPU from the main thread on a first visit, so the opening drive stutters meanwhile (DECISIONS 82). Cached visits are smooth. | ~~P3~~ done in the P3 commit (DECISIONS 97) |
| ~~3~~ | ~~Buildings' and vegetation's own evidence stills~~ | §17 P2 | Those workstreams stopped before saving `evidence/p2/buildings` and `evidence/p2/vegetation`. Both appear in the play-through stills (`evidence/p2/stills`). | ~~P3~~ done: `evidence/p3/buildings`, `evidence/p3/vegetation` |
