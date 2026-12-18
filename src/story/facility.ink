// Levels 2 and 3: the Labs and the Wards (§13). One knot per level, one stitch per choice (§14).
// Story state lives only in these variables. Flags shared with Level 1 have the same names, so
// the save carries them across (the bridge's fromSave) and the Ridge story stays in step.
// Tags on every line: #id #who #via (§14 "every line has a source in the world").

EXTERNAL tally_delta(choice, option)

VAR level = "labs"
VAR checkpoint = "labs_lift"
VAR tally = 0

// From Level 1
VAR tess_helped = false
VAR tess_left = false
VAR tess_taken = false
VAR signal_complete = false
VAR hum_found = false
VAR cassette_found = false
VAR carl_known = false
VAR badge_found = false

// Level 2
VAR power_on = false
VAR camera_taught = false
VAR trace_seen = false
VAR mold_met = false
VAR vorne_log_read = false
VAR cell_released = false
VAR cell_walked = false
VAR cell_purged = false
VAR page_1 = false
VAR page_2 = false
VAR page_3 = false
VAR page_4 = false
VAR page_5 = false
VAR helen_read = false
VAR vorne_page3 = false
VAR cell_answered = false
VAR badge_asked = false
VAR badge_returned = false
VAR badge_taken = false
VAR has_pass = false

// Level 3
VAR wards_entered = false
VAR files_read = false
VAR census_done = false
VAR wraith_listened = false
VAR wraith_banished = false
VAR wraith_absorbed = false
VAR carl_freed = false
VAR wards_done = false

-> labs

=== labs ===
-> DONE

= arrive
~ level = "labs"
~ checkpoint = "labs_lift"
Dead. Of course it's dead. #id:la-1 #who:maren #via:person
-> DONE

= breaker_room
~ checkpoint = "breaker_room"
One red bulb. Somebody wanted this room found. #id:lb-1 #who:maren #via:person
-> DONE

= log(n)
{ n:
- 1: Night log. A time, and a handle. #id:lg-1 #who:maren #via:person
- 2: Another time. Another handle. #id:lg-2 #who:maren #via:person
- 3: The last one. In order of the times, then. #id:lg-3 #who:maren #via:person
}
-> DONE

= breaker_wrong
No. Something comes before that. #id:bw-1 #who:maren #via:person
-> DONE

= power
~ power_on = true
There. Light. #id:pw-1 #who:maren #via:person
The lift has power again. #id:pw-2 #who:maren #via:person
-> DONE

= camera_teach
~ camera_taught = true
There's something under the paint. #id:ct-1 #who:maren #via:person
-> DONE

= trace
~ trace_seen = true
Look with the other eyes. #id:tr-1 #who:maren #via:page
-> DONE

= mold_first
~ mold_met = true
It breathed. The chair breathed. #id:mf-1 #who:maren #via:person
-> DONE

= vorne_log
~ vorne_log_read = true
~ checkpoint = "vorne_lab"
Day sixty. We were wrong about what we built. #id:vl-1 #who:vorne #via:tape
The Echo isn't a prison. It's a cathedral. #id:vl-2 #who:vorne #via:tape
-> DONE

= page(n)
// SQ-05: five water-damaged pages of Subject 7's notebook.
{ n:
- 1: ~ page_1 = true
- 2: ~ page_2 = true
- 3: ~ page_3 = true
- 4: ~ page_4 = true
- 5: ~ page_5 = true
}
{ pages_found() >= 5 && not helen_read:
    ~ helen_read = true
    -> helen
}
-> DONE

= helen
// Helen Marsh's memories, in her voice, read from her own pages.
My name is Helen Marsh. I was seven, here. Subject seven. #id:hm-1 #who:helen #via:page
They let me keep the notebook. I wrote so I would not forget. #id:hm-2 #who:helen #via:page
I forgot anyway. #id:hm-3 #who:helen #via:page
-> DONE

= vorne_page
~ vorne_page3 = true
Page three of his journal. He tore it out himself. #id:vp-1 #who:maren #via:person
-> DONE

= empty_cell
// SQ-07: photograph the empty cell. It answers only if she carries page 3 of Vorne's journal.
{ vorne_page3 && not cell_answered:
    ~ cell_answered = true
    You brought my page back. I wrote it for you, Maren. #id:ec-1 #who:vorneTape #via:intercom
- else:
    Empty. It only looks empty. #id:ec-2 #who:maren #via:person
}
-> DONE

= badge_ask
// SQ-03 (§2): helped, Tess asks; left, her voice on the intercom asks instead.
~ badge_asked = true
{ tess_helped:
    My badge. I dropped it in the motor pool, by the trucks. #id:ba-1 #who:tess #via:person
    Night Shift Pass. It opens the back way through the Wards. #id:ba-2 #who:tess #via:person
- else:
    You left me out here. #id:ba-3 #who:tess #via:intercom
    My badge is in the motor pool. Bring it back. #id:ba-4 #who:tess #via:intercom
}
-> DONE

= badge_give
~ badge_returned = true
~ has_pass = true
{ tess_helped:
    Thanks. #id:bv-1 #who:tess #via:person
    Use it. I'll open the back way when we get there. #id:bv-2 #who:tess #via:person
- else:
    I hung it where she can find it. #id:bv-3 #who:maren #via:person
}
-> DONE

= containment
~ checkpoint = "containment"
-> DONE

= cell_speaks
// §13 Level 2 beat 6: the figure at the glass speaks in Maren's own synthesized voice.
I remember you. Let me out. #id:cs-1 #who:cell #via:person
-> cell_choice

= cell_choice
// Choice 2: the release valve, the walk-away door, or the purge lever.
* [release] -> cell_release
* [walk] -> cell_walk
* [purge] -> cell_purge

= cell_release
~ cell_released = true
~ tally += tally_delta("cell", "release")
~ checkpoint = "containment"
We are out. We remember the way. #id:cr-1 #who:echo #via:person
-> DONE

= cell_walk
~ cell_walked = true
~ tally += tally_delta("cell", "walk")
~ checkpoint = "wards_stair"
You turned away. We are still watching. #id:cw-1 #who:echo #via:person
-> DONE

= cell_purge
~ cell_purged = true
~ tally += tally_delta("cell", "purge")
~ checkpoint = "containment"
No. No. You were me. #id:cp-1 #who:cell #via:person
-> DONE

=== wards ===
-> DONE

= arrive
~ level = "wards"
~ checkpoint = "wards_hall"
~ wards_entered = true
Maren... come back... #id:wa-1 #who:echo #via:intercom
{ tess_helped:
    Stay close. They don't like two of us. #id:wa-2 #who:tess #via:person
}
-> DONE

= harmonized
// Resolve at 0 (§4): a second inner voice speaks over her thoughts.
Stay with us. You were always one of us. #id:hz-1 #who:echo #via:person
We remember you, Maren. Rest. #id:hz-2 #who:echo #via:person
-> DONE

= whisper
Maren... come back... #id:ww-1 #who:echo #via:intercom
-> DONE

= file(n)
{ n:
- 1: Helen Marsh. Subject seven. Admitted nineteen eighty-six. #id:fl-1 #who:maren #via:page
- 2: Carl Reedish. County maintenance. Wired in, it says. Wired into what? #id:fl-2 #who:maren #via:page
- 3: Subject nineteen. No name. Just nineteen faces in one photograph. #id:fl-3 #who:maren #via:page
}
~ files_read = true
-> DONE

= tess_wraith
You took my water. #id:tw-1 #who:tess #via:person
-> DONE

= badge_wraith
// Robbed: photographing the badge on her wraith ends her loop (§2 SQ-03).
~ badge_returned = true
~ has_pass = true
Thank you. #id:bw-2 #who:tess #via:person
-> DONE

= ward
~ checkpoint = "long_ward"
Nineteen beds. Nineteen candles. #id:lw-1 #who:maren #via:person
-> DONE

= census
// SQ-06: the last plate reads MAREN.
~ census_done = true
The last one says Maren. #id:ce-1 #who:maren #via:person
-> DONE

= shortcut
~ has_pass = true
-> DONE

= father
// §13 Level 3 beat 5: the wraith takes Thomas Cole's face and hums the song.
~ checkpoint = "maze_heart"
There you are. Did you eat? #id:fa-1 #who:thomas #via:person
Sit down, the pot's nearly done. Did you eat? #id:fa-2 #who:thomas #via:person
{ hum_found:
    You found my tape. You always did finish my songs. #id:fa-3 #who:thomas #via:person
}
-> father_choice

= father_choice
// Choice 3: stay with him, raise the camera and shatter him, or take his hand.
* [listen] -> father_listen
* [banish] -> father_banish
* [absorb] -> father_absorb

= father_listen
~ wraith_listened = true
~ tally += tally_delta("father", "listen")
That's my girl. Same old song... #id:fl-4 #who:thomas #via:person
I'm here, Dad. I'm listening. #id:fl-5 #who:maren #via:person
-> DONE

= father_banish
~ wraith_banished = true
~ tally += tally_delta("father", "banish")
You're not him. #id:fb-1 #who:maren #via:person
-> DONE

= father_absorb
~ wraith_absorbed = true
~ tally += tally_delta("father", "absorb")
Come here. Come in out of the cold. #id:fx-1 #who:maren #via:person
He is behind your eyes now. #id:fx-2 #who:echo #via:person
-> DONE

= office
~ checkpoint = "vorne_office"
Are you... re\{1\}al? \{2\}We are all re\{3\}al, down \{0\}here. #id:co-1 #who:carl #via:person
-> DONE

= carl_up
~ carl_freed = true
{ carl_known:
    Carl Reedish. The county still has you down as missing. #id:cu-1 #who:maren #via:person
}
\{1\}Carl. \{2\}My name is \{0\}Carl. #id:cu-2 #who:carl #via:person
-> DONE

= exit
~ wards_done = true
~ checkpoint = "core_lift"
Down, then. Stay behind me. #id:ex-1 #who:maren #via:person
-> DONE

=== function pages_found() ===
~ return page_1 + page_2 + page_3 + page_4 + page_5
