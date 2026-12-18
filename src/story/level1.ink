// Level 1: The Gate (§13). One knot per level, one stitch per choice (§14).
// Story state lives only in these variables; the save system reads and writes them directly.
//
// Tags on every line:
//   #id:<line id>    stable id (voice cache, subtitles, tests)
//   #who:<speaker>   maren, tess, vorne, presenter
//   #via:<source>    radio, person, page: every line has a source in the world (§14)
// Choices are never shown as menus. The game picks a choice by its label when Maren acts on
// the physical object that carries it (§4 "Choices are objects, not menus").

EXTERNAL tally_delta(choice, option)

VAR level = "gate"
VAR checkpoint = "drive"
VAR tally = 0

// Level 1 flags (§2, §3, §11)
VAR tess_helped = false
VAR tess_left = false
VAR tess_taken = false
VAR journal_read = false
VAR has_keycard = false
VAR tower_1 = false
VAR tower_2 = false
VAR tower_3 = false
VAR tower_4 = false
VAR signal_complete = false
VAR pip_offered = false
VAR door_reached = false

// Ridge side quests reached in P3 (§2): shared with the facility story by name.
VAR hum_found = false
VAR cassette_found = false
VAR carl_known = false
VAR badge_found = false

-> gate

=== gate ===
// The game enters this knot through its stitches (bridge.run('gate.<stitch>')). Starting the
// story plainly lands here and stops: nothing is said until the world asks for it.
-> DONE

= broadcast
// Vorne's warning, looping on the old relay for three days (§3 D-07). The Echo copies the last
// thing he recorded. Repairing the four relay towers restores the fifth line (SQ-02).
...repeat. This is Ashmoor Research Facility. #id:bc-1 #who:vorne #via:radio
If anyone receives this signal, do not approach. #id:bc-2 #who:vorne #via:radio
They remember us. #id:bc-3 #who:vorne #via:radio
Don't let them remember you. #id:bc-4 #who:vorne #via:radio
{ signal_complete:
    If Maren Cole hears this... I chose this mountain because of you. #id:bc-5 #who:vorne #via:radio
}
-> DONE

= presenter
// Another station on the dial names the date (§3 D-01).
Hollow County Radio. Six forty, Friday, the twenty-third of October, twenty twenty-six. #id:pr-1 #who:presenter #via:radio
Rain on the ridge tonight, and fog by nine. Drive careful. #id:pr-2 #who:presenter #via:radio
Thirty-nine years. #id:dr-1 #who:maren #via:person
-> DONE

= arrive
// The road ends at the open gate in dusk rain.
~ checkpoint = "gate"
Still open. #id:ar-1 #who:maren #via:person
-> DONE

= hut
// The guard hut is a save point (§4).
~ checkpoint = "guard_hut"
-> DONE

= journal
~ journal_read = true
-> DONE

= keycard
// Under a dead radio (§13 Level 1, beat 3).
~ has_keycard = true
There you are. #id:kc-1 #who:maren #via:person
-> DONE

= tess_meet
// Tess at the gate, bleeding, with a full pack. Blunt and practical (§14).
Hey. You. With the light. #id:te-1 #who:tess #via:person
Radio brought you too. #id:te-2 #who:tess #via:person
I did nights up here. Two years. I know the way in. #id:te-3 #who:tess #via:person
Leg's no good. Can't walk it alone. #id:te-4 #who:tess #via:person
-> tess_choice

= tess_choice
// Choice 1 (§13): what Maren does with Tess's outstretched hand and her pack.
* [help] -> tess_help
* [take] -> tess_take
* [leave] -> tess_leave

= tess_help
~ tess_helped = true
~ tally += tally_delta("tess", "help")
~ checkpoint = "tess"
Thanks. #id:th-1 #who:tess #via:person
Keep your light low. They follow it. #id:th-2 #who:tess #via:person
Go on. I'll find you inside. #id:th-3 #who:tess #via:person
-> DONE

= tess_take
~ tess_taken = true
~ tally += tally_delta("tess", "take")
~ checkpoint = "tess"
Hey. That's mine. #id:tt-1 #who:tess #via:person
That's all the water I've got. #id:tt-2 #who:tess #via:person
-> DONE

= tess_leave
~ tess_left = true
~ tally += tally_delta("tess", "leave")
~ checkpoint = "tess"
Don't leave me out here. #id:tl-1 #who:tess #via:person
Please... #id:tl-2 #who:tess #via:person
-> DONE

= tess_warn
// Spoken once when Maren starts to walk away before choosing: leaving is a choice too. The
// choice stays open afterwards.
Hey! Where are you going? #id:tw-1 #who:tess #via:person
-> tess_choice

= tower(n)
// SQ-02 Signal Hunt: four relay towers complete the three-day broadcast loop.
{ n:
- 1: ~ tower_1 = true
- 2: ~ tower_2 = true
- 3: ~ tower_3 = true
- 4: ~ tower_4 = true
}
{ towers_repaired() >= 4 && not signal_complete:
    ~ signal_complete = true
    -> signal
}
-> DONE

= signal
// The loop is whole again. The next pass of the broadcast carries the fifth line.
That's all of them. #id:sg-1 #who:maren #via:person
-> DONE

= pip_offer
// §9 feature 1: offered once, in the story. The game shows the one-click offer.
~ pip_offered = true
-> DONE

= door
// §13 Level 1, beat 6.
~ door_reached = true
~ checkpoint = "facility_door"
The facility is dark... and something is wrong with the air. #id:dr-2 #who:maren #via:person
-> DONE

= lake_cassette
// SQ-01: Thomas Cole's cassette in the lake house. The song he hummed is missing its last note.
~ cassette_found = true
Dad's tape. #id:lc-1 #who:maren #via:person
He never finished it. #id:lc-2 #who:maren #via:person
-> DONE

= lake_piano
// SQ-01: the six notes played on his piano, or hummed (the microphone, if allowed).
~ hum_found = true
There. That's the last note. #id:lp-1 #who:maren #via:person
-> DONE

= ruth
// SQ-04: Ruth Hale, 81, at the closed diner. She talks to Maren as if she is still 26 (§14).
Maren Cole. Twenty-six and still too thin. Sit down. #id:ru-1 #who:ruth #via:person
They shut the hill in eighty-seven. Everybody knows that. #id:ru-2 #who:ruth #via:person
The county man never came home. Carl Reedish. #id:ru-3 #who:ruth #via:person
Fixed our freezer once. Missing, they wrote. Not dead. Missing. #id:ru-4 #who:ruth #via:person
Here. The old gas station, on the map. He kept his truck there. #id:ru-5 #who:ruth #via:person
~ carl_known = true
-> DONE

= badge
// SQ-03: Tess's badge in the motor pool shed.
~ badge_found = true
Harlan. Night shift. #id:bg-1 #who:maren #via:person
-> DONE

=== function towers_repaired() ===
~ return tower_1 + tower_2 + tower_3 + tower_4
