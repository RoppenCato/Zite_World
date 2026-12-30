import json,glob,os
M={os.path.basename(p)[6:-5]:json.load(open(p,encoding='utf-8')) for p in glob.glob('work/meta/music_*.json')}
W={"title":"D, 78. The four-note call on celesta, then the tune on flute, then violins, horns and choir: it grows to the full band",
"sunblossom":"G, 104. A wooden flute walks over a harp; clarinet answers","hearthglade":"C, 96, in three. Tenor recorder, ocarina, kalimba: by the fire","moonwhisper":"E Dorian, six eighths. Ocarina and celesta sway, half in the dark",
"dragonspine":"C minor, 92. Horns over a cello that marches","crownlands":"B flat, in three. The city's tune out in the fields: oboe, flute, harp","aurenhal":"B flat, 88. The great theme: cellos, violins, horns, choir",
"goldsands":"D with a flat second and a sharp third, 108. Oboe, strumstick, hand drums: a caravan","mistveil":"B minor, in five. Low clarinet and kalimba, limping","frostfang":"F sharp minor, 80. Psaltery, chimes, rubbed glasses, a far horn",
"stormcoast":"A minor, six eighths, quick. A fiddle, then all under sail","evernight":"B flat minor, 66. A cello, a soft piano, a choir; the call of the Zite broken in two","hub":"F, in three. Clarinet, fiddle, strumstick: a small dance, for any place without a song of its own",
"millbrook":"G, six quick beats. Clarinet, then fiddle, a dulcimer turning like the mill","lanternroot":"E minor, in three. Tenor recorder and flute over harp and kalimba","anvilrest":"C minor, 104. Bassoon and a men's choir over a hammered dulcimer and drums","saffra":"D with a flat second, 92. Flute and oboe in the shade",
"stiltmere":"B minor, in three. Clarinet, bassoon, plucked strings: crooked and kind","emberhall":"A, in three. Fiddle and horn, a hall that sings","gullsrest":"C, six quick beats. Whistle and fiddle, a harbour","lastlight":"D flat, 76. Cello, recorder, piano; Zithrael's tune turned to major, for some still hope",
"boss_1":"D minor, 146. Beasts: horns, violins, war drums; the hunt","boss_2":"G minor, 116. Giants and stone: trombones, men's choir, anvil","boss_3":"E minor, 134. The dark ones: plucked psaltery, strings that tremble, choir",
"boss_zithrael":"C minor, 140. Act 1: choir and horns; his tune is the call of the Zite turned round and falling","boss_zithrael_2":"C minor, 100. Act 2: glass, celesta, a heart that beats, a choir","boss_zithrael_3":"C minor to C major, 152. Act 3: the title's tune breaks through his","ending":"D, 70. Piano, recorder, cello, then all: the title come home"}
def table(K):
    L=["| Name in the game | The piece | Length | What it is |","| --- | --- | --- | --- |"]
    for k in K:
        m=M.get(k)
        if m: s=m["secs"][0]; L.append("| `%s` | %s | %d:%02d | %s |"%(k,m["what"],s//60,round(s%60)%60,W[k]))
    return "\n".join(L)
ORIGIN="""**Origin and licence.** Every tune is written here for this game; none is taken from a real game or a known song. Played by recorded instruments that are free to use and pass on (Versilian Studios: VSCO 2 Community Edition and the Versilian Community Sample Library, CC0) and by a celesta, a choir and rubbed glasses reckoned here. All of it stands in `out/game/sounds/CREDITS.md`."""
lands=["title","sunblossom","hearthglade","moonwhisper","dragonspine","crownlands","aurenhal","goldsands","mistveil","frostfang","stormcoast","evernight","hub"]; homes=["millbrook","lanternroot","anvilrest","saffra","stiltmere","emberhall","gullsrest","lastlight"]; foes=["boss_1","boss_2","boss_3","boss_zithrael","boss_zithrael_2","boss_zithrael_3","ending"]
open('out/drop-4-songs/NOTES.md','w',encoding='utf-8',newline='\n').write("""# Drop 4: the songs of the title, the zones and the hubs

By Melvin, SD, 2026-12-30. **Nobody has heard any of this yet.** The pieces are written, played and measured by machine; the choices are mine. No rounds of three this time, for Robin wanted no questions asked.

**Hear it:** `lands.mp3` (6 min) in this folder: from each piece the start of its tune and its greatest place; `lands.txt` says what comes when. `hubs.mp3`: the same for the hubs. The whole pieces came to Robin in the chat, and lie in `out/game/sounds/music_<name>_0.ogg`.

**Why it sounds so.** "Wonder. Harp, wooden flute, strings, soft choir, celesta, hand drums; each zone has an instrument of its own and a tune one can hum; the same four-note call of the Zite is hidden in every piece" (Roland, GD). The call is D A E F#, and it lies on celesta or harp in each.

**How the game uses them.** The key in `index.json` under `music` is the zone's or the hub's id; `rest` says how many seconds of quiet follow. The title goes round (`loop`). A hub asks its own song first, then `hub`, then its zone's.

"""+table(lands)+"\n\n**The hubs' own songs**, smaller, played by the few who sit there of an evening:\n\n"+table(homes)+"""

**Measured:** each piece equally loud (about -20 before its row's `g`), nothing over full, left and right within 1.3 dB, no click at the join, the leading voice 5 to 8 dB over the rest.
**Open:** whether the tunes are good. That only Robin's ear can tell: a name and "too slow", "too sad", "another instrument" is enough.
**Not tested:** in the game.

"""+ORIGIN+"\n")
open('out/drop-5-boss-songs/NOTES.md','w',encoding='utf-8',newline='\n').write("""# Drop 5: the songs of the bosses, Zithrael and the ending

By Melvin, SD, 2026-12-30. **Nobody has heard any of this yet.** Written, played and measured by machine; the choices are mine.

**Hear it:** `bosses.mp3` (3:43) in this folder: from each piece the start of its tune and its greatest place; `bosses.txt` says what comes when.

**How the game uses them.** `boss_1` beasts, `boss_2` giants and stone, `boss_3` the dark ones: which boss gets which is Roland, GD's row. A boss with a piece of its own is asked for first (`boss_<id>`), and its later acts as `boss_<id>_2`, `_3`: Zithrael has all three. They go round without a gap (`loop`). `ending` waits for the end of the story: it plays once.

"""+table(foes)+"""

**Measured:** as drop 4. Real drums only.
**Not tested:** in a fight, under the spells. If the music drowns them, turn the row's `g` down.

"""+ORIGIN+"\n")
print(sum(k in M for k in lands+homes+foes),"of",len(lands+homes+foes))
