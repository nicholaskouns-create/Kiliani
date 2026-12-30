#!/usr/bin/env python3
"""verbum.py - one word followed through languages, places and witnesses.

A thread is a word and its entries. An entry has a date, a language, the form it was
written in, a citation, a short quotation with a translation made for this archive, the
reading it gives the word, its relation to earlier entries, a place where one can be
given, a source, and how the source was read ("checked").

Threads written here:       nephilim (Hebrew, Aramaic, Greek, Latin, Irish)
Threads made from the archive's own files:
    ruah        docs/linguae, docs/ruha, the reading text of the Passio minor, maior-closing.json
    wirziburg   docs/data/name-locator.json
    publicitus  docs/data/maior-closing.json

Writes docs/data/verbum.json, docs/nephilim/index.html, a section in Geographia Sacra and
one in Linguae Kiliani, and the map records (docs/geographia/local-places.json, layer "sacra").

    python3 -I tools/verbum.py                     # run after skins.py
    python3 tools/surface_cards.py nephilim        # then the share card and the page's tags
"""
import html, json, re
from pathlib import Path
R = Path(__file__).resolve().parent.parent; D = R/"docs"
LP, GEO, LIN, PAGE, OUT = D/"geographia/local-places.json", D/"geographia/index.html", D/"linguae/index.html", D/"nephilim/index.html", D/"data/verbum.json"
SITE = "https://nicholaskouns-create.github.io/Kiliani/"; GH = "https://github.com/nicholaskouns-create/Kiliani/blob/main/"
SEF = "https://www.sefaria.org/"
LANG = {"he": "Hebrew", "arc": "Aramaic", "grc": "Greek", "la": "Latin", "mga": "Middle Irish"}
READ = {"unexplained": ("Unexplained", "#5b6b6b"), "witness": ("A witness to the text", "#77867f"), "warriors": ("Fallen warriors", "#445858"), "giants": ("Giants, the mighty", "#246b9a"),
        "angels": ("Fallen from heaven", "#7a4a96"), "falling": ("They fell, and brought down the world", "#934526"), "hearts": ("The onlooker falls", "#8a5a1c"), "lesser": ("They fell short", "#527533")}
CHECK = {"original": "Read in the original language", "translation": "Read in translation", "catalogue": "From a catalogue or scholarly description", "archive": "From this archive's own files"}

# places: gazetteer id, latitude and longitude come from the archive's own Pleiades index
PL = {"alexandria": ("727070", "Alexandria", "Traditional home of the Greek Torah"), "qumran": ("688011", "Qumran", "Where the Aramaic copies were found"),
      "tiberias": ("678431", "Tiberias", "Stands for the Galilee, where the midrash was gathered"), "bethlehem": ("687856", "Bethlehem", "Where Jerome worked"),
      "hippo": ("305090", "Hippo Regius", "Augustine's see"), "seville": ("256210", "Seville", "Isidore's see"), "troyes": ("108775", "Troyes", "Rashi's city"),
      "narbonne": ("246347", "Narbonne", "Radak's city"), "girona": ("246406", "Girona", "Ramban's city"),
      "wuerzburg": ("geonames-2805615", "Würzburg", "Where the codex is kept"), "stgallen": ("geonames-2658822", "St. Gallen", "Where the copy was probably written")}

def E(id, work, date, when, lang, form, tr, cite, reading, note, source, checked, quote="", en="", place=None, rel=()):
    return dict(id=id, work=work, date=date, when=when, language=lang, form=form, transliteration=tr, citation=cite, quotation=quote, translation=en,
                reading=reading, note=note, place=place, relations=[dict(type=t, to=o) for t, o in rel], source=source, checked=checked)
N = [
 E("gen-6-4", "Torah", "Traditionally from Moses; modern scholars place the writing within the first millennium BCE", [-1000, -400], "he", "הַנְּפִלִים", "ha-nefilim", "Genesis 6:4", "unexplained",
   "The word arrives without an explanation, as something already known. The verse closes with two more names: the mighty men (gibborim) and the men of the name (anshei ha-shem).",
   SEF+"Genesis.6.4", "original", "הַנְּפִלִים הָיוּ בָאָרֶץ בַּיָּמִים הָהֵם", "The Nephilim were on the earth in those days."),
 E("num-13-33", "Torah", "As Genesis", [-1000, -400], "he", "הַנְּפִילִים · הַנְּפִלִים", "ha-nefilim", "Numbers 13:33", "giants",
   "The scouts back from Canaan use the word for the sons of Anak. It is written twice in the one verse, first with a yod after the pe and then without it, as in Genesis.",
   SEF+"Numbers.13.33", "original", "וַנְּהִי בְעֵינֵינוּ כַּחֲגָבִים וְכֵן הָיִינוּ בְּעֵינֵיהֶם", "We were like grasshoppers in our own eyes, and so we were in theirs.", rel=[("reuses the word of", "gen-6-4")]),
 E("ezek-32-27", "The Prophets", "6th century BCE", [-593, -570], "he", "נֹפְלִים", "noflim", "Ezekiel 32:27", "warriors",
   "Fallen warriors who went down to Sheol with their weapons, their swords laid under their heads. The consonants נפלים are those of Genesis 6:4; the vowels make it the plain participle, falling or fallen. Beside it stands gibborim, as in Genesis.",
   SEF+"Ezekiel.32.27", "original", "וְלֹא יִשְׁכְּבוּ אֶת־גִּבּוֹרִים נֹפְלִים מֵעֲרֵלִים", "And they do not lie with the warriors, the fallen of the uncircumcised.", rel=[("shares the root with", "gen-6-4")]),
 E("lxx-gen", "Septuagint", "3rd century BCE", [-280, -200], "grc", "γίγαντες", "gigantes", "Genesis 6:4", "giants",
   "The Greek leaves the root behind. It uses the same word, gigantes, for the Nephilim at the start of the verse and for the mighty men at the end.",
   "https://www.ellopos.net/Elpenor/physis/septuagint-genesis/6.asp", "original", "οἱ δὲ γίγαντες ἦσαν ἐπὶ τῆς γῆς ἐν ταῖς ἡμέραις ἐκείναις", "Now the giants were on the earth in those days.", "alexandria", [("translates", "gen-6-4")]),
 E("lxx-num", "Septuagint", "3rd century BCE", [-280, -200], "grc", "τοὺς γίγαντας", "tous gigantas", "Numbers 13:33", "giants",
   "The scouts' word is given the same Greek name.",
   "https://studybible.info/compare/Numbers%2013:33", "original", "Καὶ ἐκεῖ ἑωράκαμεν τοὺς γίγαντας, καὶ ἦμεν ἐνώπιον αὐτῶν ὡσεὶ ἀκρίδες", "And there we saw the giants, and before them we were like locusts.", "alexandria", [("translates", "num-13-33")]),
 E("lxx-ezek", "Septuagint", "2nd century BCE", [-200, -100], "grc", "", "", "Ezekiel 32:27", "warriors",
   "Here the Greek joins the two ideas: the dead lie with giants who fell long ago. It has “of old” where the Hebrew has “of the uncircumcised”.",
   "https://www.biblestudytools.com/lxx/jezekiel/32-27.html", "translation", "", "And they are laid with the giants that fell of old. (Brenton, 1851)", "alexandria", [("translates", "ezek-32-27")]),
 E("giants-qumran", "Book of Giants", "Second Temple period; copies from Qumran", [-200, 68], "arc", "", "gabbarin, nefilin", "4Q203, 4Q530, 4Q531 and other fragments", "angels",
   "Nine or ten copies were found among the scrolls. The giants, children of the Watchers, have names and bad dreams, and Enoch interprets them. The fragments speak of giants and Nephilim side by side.",
   "https://bibleinterp.arizona.edu/sites/bibleinterp.arizona.edu/files/2025-04/Davila-BauckhamExcerptGiants_0.pdf", "translation", place="qumran", rel=[("retells", "gen-6-4")]),
 E("onkelos", "Targum Onkelos", "Early centuries CE", [100, 400], "arc", "גִּבָּרַיָּא", "gibbarayya", "Genesis 6:4", "giants",
   "The synagogue's Aramaic says “the mighty ones”, and keeps silent about any fall.",
   SEF+"Onkelos_Genesis.6.4", "original", "גִּבָּרַיָּא הֲווֹ בְאַרְעָא", "The mighty ones were on the earth.", rel=[("translates", "gen-6-4")]),
 E("jerome-qhg", "Jerome, Hebrew Questions on Genesis", "About 392", [389, 394], "la", "Annaphilim", "annaphilim", "On Genesis 6:4", "falling",
   "Jerome writes the Hebrew word out for Latin readers and tells them that it means “the falling ones”. He adds that the name suits both the angels and the children of the holy ones, and that Symmachus had put “the violent”.",
   "https://azbyka.ru/otechnik/Ieronim_Stridonskij/evrejskie-voprosy-na-knigu-bytija/6", "translation", place="bethlehem", rel=[("explains", "gen-6-4")]),
 E("vulgate-gen", "Jerome, Vulgate", "About 400", [398, 405], "la", "gigantes", "", "Genesis 6:4", "giants",
   "In his own translation Jerome keeps the Greek word that Latin readers already had.",
   "https://vulgate.org/ot/genesis_6.htm", "original", "gigantes autem erant super terram in diebus illis", "Now there were giants on the earth in those days.", "bethlehem", [("translates", "gen-6-4"), ("keeps the word of", "lxx-gen")]),
 E("vulgate-num", "Jerome, Vulgate", "About 400", [398, 405], "la", "monstra", "", "Numbers 13:33 (13:34 in the Clementine numbering)", "giants",
   "The scouts' first Nephilim become monstra, and the second “the race of giants”. Only the giants still tie this verse to Genesis; the sound of falling is lost.",
   "https://vulgate.org/ot/numbers_13.htm", "original", "ibi vidimus monstra quaedam filiorum Enach de genere giganteo", "There we saw certain monstrous beings, sons of Enach, of the race of giants.", "bethlehem", [("translates", "num-13-33")]),
 E("augustine", "Augustine, City of God", "413–426", [413, 426], "la", "gigantes", "", "15.23", "giants",
   "Augustine quotes the older Latin Bible, and there too the word is gigantes. He allows that Enoch wrote some divine things, reads the sons of God as Seth's line and not as angels, and has no doubt that there were many giants before the Flood.",
   "https://bkv.unifr.ch/works/cpl-313/compare/the-city-of-god/442/de-civitate-dei-ccsl", "original", "multos gigantes ante diluuium fuisse non dubium est", "That there were many giants before the flood is not in doubt.", "hippo", [("interprets", "gen-6-4"), ("inherits the word of", "lxx-gen")]),
 E("wuerzburg-64a", "Old Latin Bible, Würzburg, M.p.th.f. 64a", "5th century, written in Italy", [400, 499], "la", "", "", "Palimpsest: Genesis, Exodus, Leviticus, Deuteronomy and prophets, among them Ezekiel", "witness",
   "Kilian's city keeps leaves of a Bible older than Kilian, in the Latin of before Jerome. In the second half of the eighth century Augustine on the Psalms was written over them at Luxeuil, the house founded by the Irishman Columbanus. The record names Genesis and Ezekiel but not the chapters that survive.",
   "https://papyri.info/dclp/67560", "catalogue", place="wuerzburg", rel=[("belongs with the Bible quoted by", "augustine")]),
 E("genesis-rabbah", "Genesis Rabbah", "About the 5th century", [400, 500], "he", "נְפִלִים", "nefilim", "26:7", "falling",
   "The midrash gives the giants seven names and finds a meaning in each. For Nephilim it hears the root three ways: they made the world fall, they fell from the world, and through their unchastity they filled the world with nefalim, the stillborn, written with the same letters.",
   SEF+"Bereshit_Rabbah.26.7", "original", "נְפִלִים, שֶׁהִפִּילוּ אֶת הָעוֹלָם, וְשֶׁנָּפְלוּ מִן הָעוֹלָם", "Nephilim: because they made the world fall, and because they fell from the world.", "tiberias", [("explains", "gen-6-4")]),
 E("sotah-35a", "Babylonian Talmud", "About the 6th century", [500, 600], "arc", "לְקַמְצֵי", "le-kamtzei, “like grasshoppers”", "Sotah 35a", "witness",
   "The verse is quoted in Hebrew and argued over in Aramaic. Rav Mesharshiya calls the scouts liars: they could speak for their own eyes, but who told them what the others saw? The Talmud answers him with a scene. The people of the land were giving mourners their meal under the cedars. The scouts saw them, climbed the trees and sat there, and heard it said below that people like grasshoppers were in the trees.",
   SEF+"Sotah.35a", "original", "מְנָא הֲווֹ יָדְעִי?", "How did they know?", rel=[("questions", "num-13-33")]),
 E("isidore", "Isidore of Seville, Etymologies", "Before 636", [615, 636], "la", "Gigantes", "", "11.3.13–14", "giants",
   "Isidore explains the word from Greek, as “earth-born”. He then rejects the story that angels fathered the giants, as the opinion of people unskilled in the Scriptures.",
   "https://penelope.uchicago.edu/Thayer/L/Roman/Texts/Isidore/11*.html", "original", "Gigantes dictos iuxta Graeci sermonis etymologiam", "Giants are so called after the etymology of the Greek word.", "seville", [("explains the word of", "vulgate-gen")]),
 E("commemoratio", "Commemoratio Geneseos", "About 650–750", [650, 750], "la", "", "", "On Genesis 1:1–9:7", "witness",
   "A Latin commentary from the century of Kilian and Burchard. It has a section on Genesis 6:1–16 and draws on Jerome's Hebrew Questions, the one Latin book on this page that lets a reader hear the fall in the name. One of its copies seems to go back to a book in insular script, the script of Irish and English scribes; where it was composed is debated.",
   "https://air.uniud.it/retrieve/5b743b32-a615-437e-946a-e952e0c90881/CLH%2039_COMMEMORATIO%20GENESEOS.pdf", "catalogue", rel=[("draws on", "jerome-qhg")]),
 E("pseudo-jonathan", "Targum Pseudo-Jonathan", "Final form after the 7th century", [650, 900], "arc", "נְפִילִין", "nefilin", "Genesis 6:4", "angels",
   "This Targum puts names to them, Shamhazai and Uzziel, and says outright that they fell from heaven.",
   SEF+"Targum_Jonathan_on_Genesis.6.4", "original", "שַׁמְחַזָאֵי וְעוּזִיאֵל הִינוּן נְפִילִין מִן שְׁמַיָא", "Shamhazai and Uzziel, these fell from heaven.", rel=[("translates and expands", "gen-6-4")]),
 E("pre-22", "Pirkei deRabbi Eliezer", "8th–9th century", [750, 850], "he", "שֶׁנָּפְלוּ", "she-naflu", "Chapter 22", "angels",
   "The angels fell from the place of their holiness in heaven. Rabbi Zadok says that from them were born the Anakim, who walk tall, and he brings the verse about the Nephilim as his proof. Genesis and Numbers become one family history.",
   SEF+"Pirkei_DeRabbi_Eliezer.22", "original", "מֵהֶם נוֹלְדוּ הָעֲנָקִים הַמְהַלְּכִים בְּגֹבַהּ קוֹמָה", "From them were born the Anakim, who walk tall.", rel=[("explains", "gen-6-4"), ("explains", "num-13-33")]),
 E("zofingen", "Isidore's Etymologies, Zofingen, Pa. 32", "Early to middle 9th century", [800, 850], "la", "Gigantes", "", "A nearly complete copy, Book 11 included", "giants",
   "Probably written at St. Gall, the house whose library also keeps the shorter Passion of Kilian in Cod. Sang. 566. It stayed at St. Gall until 1712.",
   "https://journals.lib.sfu.ca/index.php/asmmf/article/download/5859/5085/20370", "catalogue", place="stgallen", rel=[("copies", "isidore")]),
 E("cain-irish", "The descendants of Cain, in Middle Irish", "10th–12th century, in a 15th-century legal book", [900, 1200], "mga", "Fomoir", "", "Rodway, Cambrian Medieval Celtic Studies 59 (2010)", "giants",
   "The Irish made a place for their own giants in the Bible's first family. In this account Cain's daughter Ambia has twenty-two children, two of them of great size, and among the names is Fomoir, which recalls the Fomorians.",
   "https://www.medievalists.net/2011/03/17/leprechauns-mermaids-were-the-descendants-of-cain-according-to-medieval-irish-text/", "catalogue"),
 E("rashi-gen", "Rashi", "Died 1105", [1070, 1105], "he", "נָפְלוּ וְהִפִּילוּ", "naflu ve-hippilu", "On Genesis 6:4", "falling",
   "Rashi gives the midrash in a few words and changes its order: first they fell, then they brought the world down. He adds that in Hebrew the word means giants.",
   SEF+"Rashi_on_Genesis.6.4", "original", "עַל שֵׁם שֶׁנָּפְלוּ וְהִפִּילוּ אֶת הָעוֹלָם", "Because they fell, and made the world fall.", "troyes", [("follows", "genesis-rabbah")]),
 E("rashi-num", "Rashi", "Died 1105", [1070, 1105], "he", "הַנְּפִילִים", "ha-nefilim", "On Numbers 13:33", "angels",
   "On the scouts' verse Rashi turns to the older story and names the ancestors. On its last words he retells the Talmud's answer with a smaller creature: “We heard them say to one another, there are ants in the vineyards that look like people.”",
   SEF+"Rashi_on_Numbers.13.33", "original", "מִבְּנֵי שַׁמְחָזַאי וַעֲזָאֵל שֶׁנָּפְלוּ מִן הַשָּׁמַיִם", "Of the children of Shamhazai and Azael, who fell from heaven.", "troyes", [("explains", "num-13-33")]),
 E("ibn-ezra", "Abraham ibn Ezra", "12th century, died about 1167", [1140, 1167], "he", "שיפול לב", "she-yippol lev", "On Genesis 6:4", "hearts",
   "Here the fall moves to the onlooker. Ibn Ezra is the earliest of the three commentators on this page who read it so.",
   SEF+"Ibn_Ezra_on_Genesis.6.4", "original", "שיפול לב הרואה אותם, שיתמה מגובה קומתם", "The heart of whoever sees them falls, amazed at how tall they stand.", rel=[("explains", "gen-6-4")]),
 E("radak", "Radak (David Kimhi)", "Died about 1235", [1190, 1235], "he", "שֶׁיִּפֹּל הָרוֹאֶה", "she-yippol ha-ro'eh", "On Genesis 6:4", "hearts",
   "For Radak it is the whole person who goes down, not only the heart.",
   SEF+"Radak_on_Genesis.6.4", "original", "שֶׁיִּפֹּל הָרוֹאֶה אוֹתָם מֵרֹב תִּמָּהוֹן וּבֶהָלָה", "Whoever sees them falls, from sheer wonder and alarm.", "narbonne", [("develops", "ibn-ezra")]),
 E("ramban", "Ramban (Nahmanides)", "13th century, died 1270", [1230, 1270], "he", "הַנָּאוֹת בִּלְשׁוֹן הַכָּתוּב", "", "On Genesis 6:4", "lesser",
   "Ramban lays the readings side by side: Rashi's, and the falling heart, which he credits to Ibn Ezra and Radak. The midrash of Rabbi Eliezer, he says, fits the verse best of all, but its secret would need long explaining. In the reading he prefers, the Nephilim were very great, and yet fell short of their fathers in height and strength.",
   SEF+"Ramban_on_Genesis.6.4", "original", "הוּא הַנָּאוֹת בִּלְשׁוֹן הַכָּתוּב יוֹתֵר מִן הַכֹּל", "It fits the language of the verse more than anything else.", "girona", [("weighs", "rashi-gen"), ("cites", "ibn-ezra"), ("cites", "radak"), ("commends", "pre-22")]),
 E("zohar", "Zohar", "Late 13th century", [1280, 1300], "arc", "", "", "Bereshit A, 464–468 in the zohar.com numbering", "angels",
   "Rabbi Yitzchak tells of Aza and Azael, who fell from the place of their holiness, saw the daughters of men, and fathered the Nephilim. Another voice in the same passage calls the Nephilim the children of Aza, Azael and Naamah.",
   "https://www.zohar.com/zohar/Bereshit%20A/verses/464-469", "translation", rel=[("retells", "pre-22"), ("explains", "gen-6-4")]),
]
# Sotah 35a in its own Aramaic, a line at a time, and the verse's grasshopper from tongue to tongue
SOTAH = dict(text="The William Davidson Talmud (Koren), vocalized by Dicta, on Sefaria, CC BY-NC", lines=[
 dict(form="מְרַגְּלִים שַׁקָּרֵי הֲווֹ", transliteration="meraggelim shakkarei havo", translation="The scouts were liars.",
   note="Rav Mesharshiya begins with the verdict. The word for scouts is Hebrew; the charge, shakkarei, is Aramaic."),
 dict(form="בִּשְׁלָמָא ״וַנְּהִי בְּעֵינֵינוּ כַּחֲגָבִים״ — לְחַיֵּי, אֶלָּא ״וְכֵן הָיִינוּ בְּעֵינֵיהֶם״, מְנָא הֲווֹ יָדְעִי?", transliteration="bishlama … le-chayyei, ella … mena havo yad'ei?", translation="Granted, “we were like grasshoppers in our own eyes”: very well. But “so we were in their eyes”: how did they know?",
   note="Bishlama, “granted”, and ella, “but”, are the Talmud's working words: one half of a claim is let through so that the other can be stopped. A man is a witness to his own fear. He is not a witness to what a stranger sees."),
 dict(form="וְלָא הִיא, כִּי הֲווֹ מַבְרִי אֲבֵילֵי — תּוּתֵי אַרְזֵי הֲווֹ מַבְרִי", transliteration="ve-la hi, ki havo mavrei avelei, tutei arzei havo mavrei", translation="But it is not so. When they gave mourners their meal, they gave it under the cedars.",
   note="Ve-la hi, three short syllables, overturns the charge. The verb means giving a mourner the meal of comfort. Rashi explains that the Amorites did this for their mourners on the way back from the grave."),
 dict(form="וְכִי חֲזִינְהוּ, סְלִקוּ יָתְבִי בְּאִילָנֵי", transliteration="ve-khi chazinhu, seliku yatvei be-ilanei", translation="And when they saw them, they went up and sat in the trees.",
   note="The subject changes without a word. Rashi supplies it: the scouts were afraid to stand before them."),
 dict(form="שָׁמְעִי דְּקָאָמְרִי: קָחָזֵינַן אִינָשֵׁי דְּדָמוּ לְקַמְצֵי בְּאִילָנֵי", transliteration="sham'ei de-ka'amrei: ka-chazeinan inashei de-damu le-kamtzei be-ilanei", translation="They heard them saying: We see people who look like grasshoppers in the trees.",
   note="So they knew, because they heard it. The people of the land are given a voice here, and it is Aramaic. They say “look like”, where the Hebrew verse says “were”."),
 dict(form="דְּכׇל הֵיכָא דִּמְטוֹ, מִת חֲשִׁיבָא דִּידְהוּ, כִּי הֵיכִי דְּנִיטַּרְדוּ וְלָא לְשַׁאֲלוּ אַבָּתְרַיְיהוּ", transliteration="de-khol heikha dimto, mit chashiva didhu, ki heikhi de-nittardu ve-la lish'alu abbatraihu", translation="Wherever they came, a notable of that place died, so that the people would be busy and not ask about them.",
   note="This stands a few lines earlier, where Rava speaks for God: “I meant it for good, and they took it for evil.” It is why there were mourners under the cedars. The deaths the scouts reported as “a land that eats its inhabitants” had been their cover. Others there say that Job had died, and everyone was busy mourning him.")],
 words=[
 dict(form="כַּחֲגָבִים", language="he", name="ka-chagavim", where="Numbers 13:33", sense="like grasshoppers", source=SEF+"Numbers.13.33"),
 dict(form="כְּקַמְצִין", language="arc", name="ke-kamtzin", where="Targum Onkelos", sense="like grasshoppers", source=SEF+"Onkelos_Numbers.13.33"),
 dict(form="כְקַמְצָן", language="arc", name="khe-kamtzan", where="Targum Pseudo-Jonathan", sense="we looked like grasshoppers", source=SEF+"Targum_Jonathan_on_Numbers.13.33"),
 dict(form="לְקַמְצֵי", language="arc", name="le-kamtzei", where="Sotah 35a", sense="people who look like grasshoppers", source=SEF+"Sotah.35a"),
 dict(form="נְמָלִים", language="he", name="nemalim", where="Rashi on the verse", sense="ants", source=SEF+"Rashi_on_Numbers.13.33")],
 words_note="Aramaic has its own grasshopper, and all three Aramaic witnesses share it. Onkelos keeps the plain “we were”. Pseudo-Jonathan already has “we looked like”, with the verb the Talmud gives to the people of the land, d-m-y, to resemble. Onkelos also calls the Nephilim of this verse the mighty ones, as he does in Genesis, so in his Aramaic, too, the scouts' report loses its sound of falling. Rashi, retelling the Talmud in Hebrew, makes the scouts smaller still.")
next(e for e in N if e["id"] == "sotah-35a")["aramaic"] = SOTAH
NAMES = [("אֵימִים", "Eimim", "Terror", "Whoever saw them, terror fell on him."), ("רְפָאִים", "Refa'im", "Weakness", "Whoever saw them, his heart went weak as wax."),
 ("גִּבּוֹרִים", "Gibborim", "Strength", "Rabbi Abba bar Kahana, in Rabbi Yohanan's name: the skull of one of them measured eighteen cubits."),
 ("זַמְזֻמִּים", "Zamzummim", "War", "Rabbi Yose bar Hanina: they were masters of war."), ("עֲנָקִים", "Anakim", "Necklaces", "They wore necklace upon necklace. Rabbi Aha: they caught the sun's orb at their necks and called for rain."),
 ("עַוִּים", "Avim", "Ruin", "They hunted the world down and were hunted out of it. Rabbi Eleazar bar Shimon: they knew the ways of snakes."), ("נְפִלִים", "Nephilim", "Falling", "They made the world fall, they fell from the world, and they filled it with nefalim, the stillborn.")]
NAMES[4] = NAMES[4][:3] + ("They wore necklace upon necklace. Rabbi Aha: they seized the sun's orb and called out for rain.",)

# ---- threads made from the archive's own files -------------------------------------------
nl = json.loads((D/"data/name-locator.json").read_text(encoding="utf-8")); mc = json.loads((D/"data/maior-closing.json").read_text(encoding="utf-8"))
minor = (R/"texts/passio-minor/reading-text-la-en.md").read_text(encoding="utf-8")
lin0 = LIN.read_text(encoding="utf-8")
for w in ("רוּחַ", "ܪܘܚܐ", "πνεῦμα", "spiritus", "Geist", "spiorad", "spirito"): assert w in lin0, w
for w in ("corporaliter, non spiritaliter", "filii mei spiritales", "spiritale certamen", "Geilanam spiritus invasit malignus"): assert w in minor, w
assert "cum patre et spiritu sancto vivit et regnat" in mc["more_manuscripts"]["Wi"]["text"]
latin_only = " ".join(l.split("|")[1] for l in minor.splitlines() if l.startswith("| ("))
assert len(re.findall(r"\bspirit(?:us|um|u|ui)\b", latin_only)) == 1   # the noun stands once in the shorter Passion
assert "gigant" not in latin_only and "monstr" not in latin_only
row = lambda form, lang, where, note, href: dict(form=form, language=lang, citation=where, note=note, href=href)
ruah = [row("רוּחַ", "he", "Genesis 1:2", "The Spirit of God over the face of the waters: wind, breath, spirit.", "ruha/"),
 row("ܪܘܚܐ", "syr", "Classical Syriac", "The sister word of the Hebrew, grammatically feminine in the early texts.", "ruha/"), row("πνεῦμα", "grc", "Greek", "Another root, the same three meanings; neuter.", "linguae/"),
 row("spiritus", "la", "Latin", "Masculine now. This is the word the authors of the Passions had.", "linguae/"),
 row("spiritaliter", "la", "Passio minor, c. 6", "The companions part “in body, not in spirit”.", "reader.html"), row("filii mei spiritales", "la", "Passio minor, c. 10", "Kilian to his companions on the last night: “my spiritual sons”.", "reader.html"),
 row("spiritus malignus", "la", "Passio minor, c. 14", "The noun itself stands once in the shorter Passion, and there it is the evil spirit that seizes Geilana.", "reader.html"),
 row("cum patre et spiritu sancto", "la", "Passio maior, the last line, Windberg, f. 29r", "The longer Passion closes with the Holy Spirit.", "passio-maior.html"),
 row("spiorad · Geist · spirito", "ga", "Irish, German, Italian", "Irish and Italian kept the Latin word; German has its own.", "linguae/")]
END = {"g": "-burg", "c": "-burc", "ch": "-burch"}
wirz = [row(" · ".join(dict.fromkeys(r["spelling"] for r in w["readings"])), "la", w["manuscript"], f'{w["origin"]}; the ending is '+", ".join(END[k] for k in dict.fromkeys(r["ending"] for r in w["readings"]))+".", "geographia/#name") for w in nl["witnesses"]]
publ = [row({0: "publicitus", 1: "[…]", 2: "publicitus", 3: "pollicitus", 4: "—", 5: "—"}[i], "la", s["witness"], s["says"], "passio-maior.html") for i, s in enumerate(mc["seam"][:6])]
for i, s in enumerate(mc["seam"][:6]): assert (publ[i]["form"] in s["latin"]) or publ[i]["form"] == "—" and "publicitus" not in s["latin"], s
THREADS = [dict(id="ruah", word="rūaḥ", title="Breath", line="From the Hebrew of Genesis to the last line of the longer Passion.", made_from=["docs/linguae/index.html", "docs/ruha/memorial_invocation.xml", "texts/passio-minor/reading-text-la-en.md", "docs/data/maior-closing.json"], entries=ruah),
 dict(id="wirziburg", word="Wirziburg", title="The city's name", line=f"{len(wirz)} manuscripts, and the ways their scribes spelled it.", made_from=["docs/data/name-locator.json"], entries=wirz),
 dict(id="publicitus", word="publicitus", title="A word rubbed out", line="One adverb in the last sentence of the longer Passion, and what happened to it.", made_from=["docs/data/maior-closing.json"], entries=publ),
 dict(id="filioque", word="Filioque", title="And from the Son", line="A Greek verb, the Latin that carried it, and the word that was added.", made_from=["E47-Kartekeya/website/interfaces/ars-sacra/filioque.html"], entries=[
  row("ἐκπορεύεται", "grc", "John 15:26", "The Spirit goes out from the Father.", "../E47-Kartekeya/interfaces/ars-sacra/filioque.html"), row("procedit", "la", "John 15:26, Vulgate", "The broader Latin verb: to come forth, from any point.", "../E47-Kartekeya/interfaces/ars-sacra/filioque.html"),
  row("ἐκπορευόμενον", "grc", "Creed of 381", "In Greek theology, the coming forth that belongs to the Father alone as source.", "../E47-Kartekeya/interfaces/ars-sacra/filioque.html"), row("procedentem", "la", "Creed of 381, in Latin", "The same broader verb, now in the creed.", "../E47-Kartekeya/interfaces/ars-sacra/filioque.html"),
  row("ex Patre et Filio", "la", "Hatfield, 680", "From the Father and the Son, confessed in England under a Greek archbishop, six years before the Passion brings Kilian to Conon.", "../E47-Kartekeya/interfaces/ars-sacra/filioque.html"),
  row("Filioque", "la", "The creed sung in Rome, 1014", "One word added, where the giants had been one word lost.", "../E47-Kartekeya/interfaces/ars-sacra/filioque.html")]),
 dict(id="enoch", word="Enoch", title="The book a translation kept", line="Lost in Aramaic, broken in Greek, whole in Ethiopic.", made_from=["Genesis 5:24", "4Q201, 4Q204", "Jude 14–15", "P. Chester Beatty XII", "Vatican Library, Aeth. 71"], entries=[
  row("חֲנוֹךְ", "he", "Genesis 5:24", "He walks with God, and then he is not there, for God took him. The giants enter one chapter later.", "https://www.sefaria.org/Genesis.5.24"),
  row("חנוך", "arc", "Qumran, 4Q201 and 4Q204", "The Aramaic book, found in fragments. It tells of the Watchers and their children, the giants. Radiocarbon most likely puts 4Q201 between 165 and 40 BCE.", "https://doi.org/10.1371/journal.pone.0323185"),
  row("Ἑνώχ", "grc", "Jude 14–15", "The New Testament quotes the book and names him, “the seventh from Adam”. Part of the same sentence survives in Aramaic in 4Q204.", "https://library.biblicalarchaeology.org/?p=9306"),
  row("Ἑνώχ", "grc", "Greek papyrus, 4th century", "The last chapters, in Egypt. The leaves are now divided between Dublin and Michigan, as are the leaves of the oldest copy of Paul’s letters.", "https://papyri.info/dclp/61462"),
  row("Enoch", "la", "Augustine", "He allows that Enoch wrote some divine things. The Latin West let the book go.", "#augustine"),
  row("ሄኖክ", "gez", "Ethiopia", "Made from the Greek, between the fourth and sixth centuries. This is the only language that kept the whole book.", "https://bibleinterp.arizona.edu/node/92"),
  row("መጽሐፈ ሄኖክ", "gez", "Rome, Vatican Library, Aeth. 71", "James Bruce brought copies out of Ethiopia and gave this one to Pope Clement XIV, probably in December 1773.", "https://betamasaheft.eu/BAVet71"),
  row("Enoch", "en", "Oxford, 1821", "Richard Laurence’s English, from another of Bruce’s copies. Filioque was a word added and the Nephilim a word lost. Here a translation of a translation saved the book.", "https://eprints-gro.gold.ac.uk/33264/3/09_Hessayon_Enoch_01_copyedited.pdf")])]
var = (D/"data/variants.csv").read_text(encoding="utf-8"); assert "folium librorum" in var and "servire magnae Dianae" in minor and "nec unum folium" in minor
NEXT = [dict(word="folium", line="Not one leaf decayed (Passio minor, c. 11). Admont leaves out unum and writes folium librorum.", files=["docs/data/variants.csv", "docs/not-one-leaf.html"], href="not-one-leaf.html"),
        dict(word="Diana", line="“We will serve the great Diana” (Passio minor, c. 13), where Levison's margin points to Acts 19:28. The thread runs back to Artemis of Ephesus.", files=["texts/passio-minor/reading-text-la-en.md"], href="reader.html")]
LEADS = ["Würzburg, M.p.th.f. 64a: which chapters of Genesis and Ezekiel survive under the Psalms (Ranke, 1871; CLA IX 1420–1421).", "Commemoratio Geneseos, on Genesis 6:1–16: Paris, BnF lat. 10457, and Verona, Biblioteca Capitolare XXVII (25).",
         "The Irish Sex Aetates Mundi and Lebor Gabála on the giants and the descendants of Ham, in the Irish.", "The Aramaic Enoch and Jubilees, the Peshitta, and the page of the Zohar cited as Bereshit 100."]

# ---- places ------------------------------------------------------------------------------
gaz = {}
for f in sorted((D/"data/geographia").glob("places-*.json")):
    for r in json.loads(f.read_text(encoding="utf-8")): gaz[str(r["id"])] = r
L = json.loads(LP.read_text(encoding="utf-8")); local = {p["id"]: p for v in L.values() for p in v}
place = {}
for k, (i, lab, why) in PL.items():
    r = local[i] if i in local else gaz[i]
    place[k] = dict(id=i if i in local else "pleiades-"+i, label=lab, latitude=r["latitude"], longitude=r["longitude"], basis=why, uri=r.get("coordinateSource") or r["uri"])
ids = [e["id"] for e in N]; assert len(set(ids)) == len(ids)
for e in N:
    assert all(x["to"] in ids for x in e["relations"]) and e["reading"] in READ and e["checked"] in CHECK and (e["place"] is None or e["place"] in place)
OUT.write_text(json.dumps({"note": "One word followed through languages, places and witnesses. Generated by tools/verbum.py.",
  "dates": "Biblical and rabbinic works carry their conventional scholarly dates. Years before the common era are negative.",
  "translations": "Made for this archive from the quoted originals, unless a translator is named.",
  "readings": {k: v[0] for k, v in READ.items()}, "checked": CHECK, "places": place,
  "threads": [dict(id="nephilim", word="נפלים", title="Nephilim", root="נ־פ־ל", entries=N, seven_names=[dict(zip(("hebrew", "name", "sense", "midrash"), n)) for n in NAMES], next_to_read=LEADS)]+THREADS,
  "ready_for_the_same_schema": NEXT}, ensure_ascii=False, indent=1)+"\n", encoding="utf-8")

# ---- map records -------------------------------------------------------------------------
TAG = " · Verbum: "
L["sacra"] = [p for p in L["sacra"] if not p.get("verbum_only")]
for p in L["sacra"]: p["description"] = p["description"].split(TAG)[0]; p.pop("verbum", None)
for k, p in place.items():
    es = [e for e in N if e["place"] == k]; t = "; ".join(f'{e["work"].split(",")[0]}, {e["date"]}' + (f', {e["form"]}' if e["form"] else "") for e in es)
    v = {"thread": "nephilim", "entries": [e["id"] for e in es], "readings": list(dict.fromkeys(e["reading"] for e in es))}; when = [min(e["when"][0] for e in es), max(e["when"][1] for e in es)]
    old = next((q for q in L["sacra"] if q["id"] == p["id"]), None)
    if old: old["description"] += TAG+"Nephilim, "+t; old["verbum"] = {**v, "when": when}; continue
    L["sacra"].append(dict(id=p["id"], label=f'{p["label"]} · Nephilim', description=f'{p["basis"]}{TAG}{t}', latitude=p["latitude"], longitude=p["longitude"], uri=f"{SITE}nephilim/#{es[0]['id']}", coordinateSource=p["uri"],
        source="Kiliani, Nephilim · "+("GeoNames CC BY 4.0" if "geonames" in p["id"] else "Pleiades CC BY 3.0"), precision="city-level reference; not exact building or residence", when=when, verbum=v, verbum_only=True))
LP.write_text(json.dumps(L, indent=2, ensure_ascii=False)+"\n", encoding="utf-8")

# ---- drawing -----------------------------------------------------------------------------
h = lambda s: html.escape(s, quote=True); RTL = {"he", "arc", "syr"}
def span(t, lang, cls=""):
    if not t: return ""
    if lang in RTL and not re.search("[\u0590-\u07ff]", t): return f'<i class="{cls}">{h(t)}</i>'
    return f'<bdi class="{cls}" lang="{lang}"' + (' dir="rtl"' if lang in RTL else "") + f'>{h(t)}</bdi>'
X = lambda lo: (lo+8)*7.55; Y = lambda la: (54.5-la)*10.4
def themap():
    seen = set()
    for r in gaz.values():
        la, lo = r["latitude"], r["longitude"]
        if la is None or not (-7.6 < lo < 43 and 29.8 < la < 54.5): continue
        seen.add((round(X(lo)/3.2), round(Y(la)/3.2)))
    dots = "".join(f"M{x*3.2:.1f} {y*3.2:.1f}h0" for x, y in sorted(seen))
    P = {k: (X(p["longitude"]), Y(p["latitude"])) for k, p in place.items()}
    off = {"tiberias": (8, 0, "start"), "qumran": (8, 11, "start"), "bethlehem": (-8, -3, "end"), "alexandria": (0, 18, "middle"), "hippo": (0, 18, "middle"), "seville": (-6, 18, "start"), "girona": (9, 14, "start"), "narbonne": (9, 0, "start"),
           "troyes": (-8, 4, "end"), "wuerzburg": (9, 0, "start"), "stgallen": (9, 5, "start")}
    arcs = "".join(f'<path d="M{P[a][0]:.0f} {P[a][1]:.0f}Q{(P[a][0]+P[b][0])/2+dx:.0f} {(P[a][1]+P[b][1])/2+dy:.0f} {P[b][0]:.0f} {P[b][1]:.0f}" stroke="{c}"/>' for a, b, dx, dy, c in
        [("alexandria", "hippo", 0, -26, "#246b9a"), ("alexandria", "bethlehem", 4, 12, "#246b9a"), ("seville", "stgallen", 34, 26, "#246b9a"), ("tiberias", "troyes", 50, -96, "#934526"), ("troyes", "girona", -22, 0, "#934526"), ("narbonne", "girona", 7, 0, "#934526")])
    c = {"alexandria": 1, "bethlehem": 1, "hippo": 1, "seville": 1, "stgallen": 1, "wuerzburg": 1}
    pts = "".join(f'<circle cx="{P[k][0]:.1f}" cy="{P[k][1]:.1f}" r="4.6" fill="{"#246b9a" if k in c else "#7a4a96" if k == "qumran" else "#934526"}"/><text x="{P[k][0]+off[k][0]:.0f}" y="{P[k][1]+off[k][1]:.0f}" text-anchor="{off[k][2]}">{place[k]["label"]}</text>' for k in place)
    return (f'<svg class="vb-map" viewBox="0 0 390 262" role="img" aria-label="Eleven places of the word. Blue, the giants of Greek and Latin: Alexandria, Bethlehem, Hippo, Seville, St. Gallen, Würzburg. Red, the falling of the Hebrew commentators: Tiberias, Troyes, Narbonne, Girona. Purple: Qumran.">'
            f'<path d="{dots}" stroke="#b9c4ba" stroke-width="1.7" stroke-linecap="round"/><g fill="none" stroke-width="1.5" stroke-opacity=".75">{arcs}</g>{pts}</svg>')
def strip():
    rows = ["he", "arc", "grc", "la", "mga"]; x = lambda y: 66+(y+1000)*(312/2300); s = ""
    for i, l in enumerate(rows):
        y = 28+i*38; s += f'<text x="0" y="{y+4}" class="k">{LANG[l].replace("Middle ", "")}</text><path d="M66 {y}H378" stroke="#d9dfd6"/>'; used = []
        for e in sorted((e for e in N if e["language"] == l), key=lambda e: e["when"]):
            m = sum(e["when"])/2; o = next(o for o in (0, -9, 9, -18, 18, -27) if all(abs(x(m)-a) > 8.5 or o != b for a, b in used)); used.append((x(m), o)); yy = y+o
            s += f'<a href="#{e["id"]}"><title>{h(e["work"])}, {h(e["citation"])}</title><path d="M{x(e["when"][0]):.1f} {yy}H{x(e["when"][1]):.1f}" stroke="{READ[e["reading"]][1]}" stroke-opacity=".35" stroke-width="3"/><circle cx="{x(m):.1f}" cy="{yy}" r="4.2" fill="{READ[e["reading"]][1]}"/></a>'
    ax = "".join(f'<text x="{x(v):.0f}" y="214" text-anchor="middle">{t}</text><path d="M{x(v):.0f} 10V198" stroke="#d9dfd6" stroke-dasharray="2 4"/>' for v, t in ((-1000, "1000 BCE"), (-500, "500"), (1, "1 CE"), (500, "500"), (1000, "1000")))
    return f'<svg class="vb-map" viewBox="0 0 390 220" role="img" aria-label="{len(N)} places in the record of the word, by language and date.">{ax}{s}</svg>'
KEY = '<ul class="vb-key">'+"".join(f'<li><i style="background:{c}"></i>{t}</li>' for k, (t, c) in READ.items())+"</ul>"
title = {e["id"]: (e["work"].split(",")[0]+", "+e["citation"] if e["work"] in ("Torah", "Septuagint") else e["work"]) for e in N}
for k in ("gen-6-4", "num-13-33", "ezek-32-27"): title[k] = next(e["citation"] for e in N if e["id"] == k)
def beside(a):
    li = "".join(f'<li><div>{span(x["form"], "arc")}<i class="vb-tr">{h(x["transliteration"])}</i></div><div><p class="vb-en">{h(x["translation"])}</p><p>{h(x["note"])}</p></div></li>' for x in a["lines"])
    w = "".join(f'<li><a href="{h(x["source"])}">{span(x["form"], x["language"])}<i>{h(x["name"])}</i><b>{h(x["where"])}</b><span>{h(x["sense"])}</span></a></li>' for x in a["words"])
    return f'<div class="vb-arc"><h4>The Aramaic, line by line</h4><ol class="vb-lines">{li}</ol><h4>From grasshopper to ant</h4><ul class="vb-forms">{w}</ul><p>{h(a["words_note"])}</p><p class="vb-meta">Aramaic text: {h(a["text"])}</p></div>'
def entry(e):
    trad = {"he": "jewish", "arc": "jewish", "grc": "greek", "la": "latin", "mga": "irish"}[e["language"]]; rd = READ[e["reading"]]
    q = f'<blockquote class="vb-q">{span(e["quotation"], e["language"])}</blockquote>' if e["quotation"] else ""
    en = f'<p class="vb-en">{h(e["translation"])}</p>' if e["translation"] else ""
    rel = "; ".join(f'{x["type"]} <a href="#{x["to"]}">{h(title[x["to"]])}</a>' for x in e["relations"])
    f = (span(e["form"], e["language"], "vb-form") if e["form"] else "") + (f' <i class="vb-tr">{h(e["transliteration"])}</i>' if e["transliteration"] and e["language"] != "la" else "")
    pl = f' · <a href="{SITE}geographia/?place={place[e["place"]]["label"].replace(" ", "%20")}">{place[e["place"]]["label"]}</a>' if e["place"] else ""
    pl = pl.replace(SITE, "../")
    return (f'<li id="{e["id"]}" data-t="{trad}" style="--c:{rd[1]}"><p class="vb-date">{h(e["date"])} · {LANG[e["language"]]}{pl}</p><h3>{h(e["work"])} <span>{h(e["citation"])}</span></h3>'
            + (f'<p class="vb-word">{f}</p>' if f else "") + f'{q}{en}<p>{h(e["note"])}</p>' + (beside(e["aramaic"]) if "aramaic" in e else "") + f'<p class="vb-meta"><b>{rd[0]}</b>' + (f' · {rel[0].upper()+rel[1:]}' if rel else "") + f' · {CHECK[e["checked"]]}: <a href="{h(e["source"])}">source</a></p></li>')
FORM = lambda r: span(r["form"], r["language"])
def thread(t, pre="../", tag="details"):
    li = "".join(f'<li><a href="{"" if r["href"].startswith(("http", "#")) else pre}{r["href"]}">{FORM(r)}</a><span><b>{h(r["citation"])}</b> {h(r["note"])}</span></li>' for r in t["entries"])
    return f'<details class="vb-th" id="thread-{t["id"]}"><summary><b><i>{h(t["word"])}</i> {h(t["title"])}</b><span>{h(t["line"])}</span></summary><ol class="vb-rows">{li}</ol></details>'
# Enoch: the book a translation kept. Chapters with at least a few words in each language, from the tables in
# H. Drawnel, "An Introductory Bibliography for the Study of 1 Enoch", The Biblical Annals 9/1 (2019).
def _span(*r): return {c for a, b in r for c in range(a, b+1)}
ENOCH_ARC = _span((1, 10), (12, 15), (18, 18), (21, 36), (76, 82), (86, 86), (88, 89), (91, 94), (104, 107))
ENOCH_GRC = _span((1, 32), (75, 79), (85, 87), (89, 89), (97, 104), (106, 107))
ENOCH_GEZ = _span((1, 108))
def _strip(name, lang, kept, c):
    cells = "".join(f'<i{" class=on" if n in kept else ""}></i>' for n in range(1, 109))
    return f'<div class="en-row" style="--c:{c}"><p><b>{name}</b> <span>{lang}</span><em>{len(kept)}</em></p><div class="en-bar" role="img" aria-label="{name}: words survive in {len(kept)} of 108 chapters">{cells}</div></div>'
ENOCH = f'''<section id="enoch" class="en"><div class="en-hero"><figure><a href="https://commons.wikimedia.org/wiki/File:BL_Or_485_f._102r.png"><img src="../assets/enoch/bl-or-485-f102r.jpg" width="596" height="772" loading="lazy" alt="A parchment page in two columns of Ge'ez, the opening lines alternating in red and black."></a></figure>
<div><p class="en-word"><bdi lang="gez">ሄኖክ</bdi></p><h2>Enoch: the book a translation kept</h2><p class="en-lead">Lost in Aramaic, broken in Greek, whole in Ethiopic.</p><p>In the Book of Giants it is Enoch who reads the giants their dreams. This is the first page of his own book, copied in Ethiopia between about 1500 and 1525. It opens with a blessing. The red line begins <bdi lang="gez">ዘሄኖክ</bdi>, “of Enoch”, and goes on: as he blessed the chosen and the righteous.</p><p class="en-src">London, British Library, Or. 485, f. 102r. Catalogued among the manuscripts taken from Maqdala. Public domain.</p></div></div>
<h3>What each language kept</h3><p>One mark for each of the 108 chapters. A filled mark means that at least a few words of the chapter survive.</p>
<figure class="en-keep">{_strip("Aramaic", "Qumran, 11 manuscripts", ENOCH_ARC, "#5b4a86")}{_strip("Greek", "four manuscripts and a chronicle", ENOCH_GRC, "#2f6592")}{_strip("Ge’ez", "Ethiopia", ENOCH_GEZ, "#934526")}
<div class="en-parts" aria-hidden="true"><span style="grid-column:1/37">I</span><span style="grid-column:37/72">II</span><span style="grid-column:72/83">III</span><span style="grid-column:83/91">IV</span><span style="grid-column:91/109">V</span></div>
<figcaption>I The Watchers, 1–36, where the giants are. II The Parables, 37–71, known only in Ge’ez. III The Luminaries, 72–82. IV The Dreams, 83–90. V The Letter of Enoch and the closing chapters, 91–108. Chapters from <a href="https://doi.org/10.31743/biban.3244">Henryk Drawnel’s survey (2019)</a>; a few identifications in III are uncertain. One Greek witness, Vat. gr. 1809, is in the Vatican Library.</figcaption></figure>
<div class="en-pair"><figure><a href="https://commons.wikimedia.org/wiki/File:P._Chester_Beatty_XII,_leaf_3,_verso.jpg"><img src="../assets/enoch/p-chester-beatty-xii-leaf-3v.jpg" width="538" height="864" loading="lazy" alt="A brown papyrus leaf with frayed edges, written in one column of Greek capitals."></a><figcaption><b>Egypt, 4th century</b> Enoch in Greek. On this leaf the righteous are told that they will shine <bdi lang="grc">ὡς φωστῆρες τοῦ οὐρανοῦ</bdi>, as the lights of heaven. <span>P. Chester Beatty XII, leaf 3 verso; University of Michigan, inv. 5552. Public domain.</span></figcaption></figure>
<figure><a href="https://www.nga.gov/artworks/30675-enoch-great-glory"><img src="../assets/enoch/blake-enoch-great-glory.jpg" width="580" height="830" loading="lazy" alt="A pencil drawing: a crowned figure enthroned above steps, with robed attendants on either side."></a><figcaption><b>London, about 1824 to 1827</b> A few years after the first English translation, William Blake took up his pencil: Enoch before the Great Glory. <span>National Gallery of Art, Washington, Rosenwald Collection, 1944.14.8. Public domain. The pencil is darkened here so that it can be seen.</span></figcaption></figure></div>
<h3>One scroll, dated twice</h3><p>4Q201 is the Aramaic Enoch. In 2025 a team in Groningen measured its radiocarbon. Most of the scrolls they tested came out older than their handwriting had suggested. This one leaned younger. They named the computer model that grew out of the work Enoch.</p>
<figure class="en-date"><div role="img" aria-label="4Q201: handwriting 200 to 150 BCE, radiocarbon 165 to 40 BCE."><p style="--a:20%;--w:20%;--c:#7d8a83"><i></i><span>Handwriting · 200–150 BCE</span></p><p style="--a:34%;--w:50%;--c:#5b4a86"><i></i><span>Radiocarbon · 165–40 BCE</span></p><ol><li>250 BCE</li><li>125</li><li>1</li></ol></div><figcaption>Popović and others, <a href="https://doi.org/10.1371/journal.pone.0323185">PLOS One, 2025</a>, appendix S4: 93.6% probability for the range shown.</figcaption></figure>
<p class="en-next"><a href="#thread-enoch">Follow his name through eight witnesses, from Genesis to the Vatican Library</a></p></section>
'''
def seven(): return '<ol class="vb-seven">'+"".join(f'<li><bdi lang="he" dir="rtl">{a}</bdi><b>{h(b)}</b><span>{h(c)}</span><p>{h(d)}</p></li>' for a, b, c, d in NAMES)+"</ol>"
BR = [("נָפְלוּ", "naflu", "they fell", "falling", "genesis-rabbah", "Genesis Rabbah, Rashi"), ("הִפִּילוּ", "hippilu", "they made fall", "falling", "rashi-gen", "Genesis Rabbah, Rashi"), ("נְפָלִים", "nefalim", "the stillborn", "falling", "genesis-rabbah", "Genesis Rabbah"), ("נֹפְלִים", "noflim", "the fallen", "warriors", "ezek-32-27", "Ezekiel"),
      ("נְפִילִין מִן שְׁמַיָא", "nefilin min shemayya", "fallen from heaven", "angels", "pseudo-jonathan", "Targum, Rabbi Eliezer, Zohar"), ("יִפֹּל לֵב", "yippol lev", "the heart falls", "hearts", "ibn-ezra", "Ibn Ezra, Radak"), ("", "", "shorter than their fathers", "lesser", "ramban", "Ramban")]
root = ('<div class="vb-root"><p class="vb-stem"><bdi lang="he" dir="rtl">נ־פ־ל</bdi><span>n-f-l, to fall</span></p><ul>'
        + "".join(f'<li style="--c:{READ[r][1]}"><a href="#{i}">'+(f'<bdi lang="he" dir="rtl">{a}</bdi><i>{b}</i>' if a else "")+f'<b>{c}</b><span>{w}</span></a></li>' for a, b, c, r, i, w in BR)+"</ul></div>")
early, late = "".join(entry(e) for e in N), ""
FONTS = '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Literata&family=IBM+Plex+Mono&family=Noto+Serif+Hebrew&family=Noto+Sans+Syriac&display=swap">'
head_tags = ""
if PAGE.exists():
    m = re.search(r"</title>\n(.*?)<!-- /tags -->", PAGE.read_text(encoding="utf-8"), re.S); head_tags = m[1] if m else ""
page = f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Nephilim — One word through the ages</title>
{head_tags}<!-- /tags --><meta name="author" content="Nicholas Shane Kouns"><meta name="theme-color" content="#f6f4ed">{FONTS}<link rel="stylesheet" href="../assets/kiliani.css"><link rel="stylesheet" href="../spectral-folio.css"><link rel="icon" href="../assets/vatican/favicon.svg"><link rel="stylesheet" href="../assets/surface.css"><link rel="stylesheet" href="../assets/verbum.css"><script defer src="../assets/surface.js"></script></head>
<body class="vb"><div class="sf-imprint"><span>Nicholas Kouns</span><a href="../bibliotheca.html">Bibliotheca</a></div><div class="wrap"><nav class="site"><a class="brand" href="../">Kiliani</a><a href="../geographia/#verbum">Geographia Sacra</a><a href="../linguae/#verbum">Linguae</a><a href="../reader.html">Reader</a></nav>
<header class="vb-hero"><p class="vb-big"><bdi lang="he" dir="rtl">נְפִלִים</bdi></p><div><h1>Nephilim</h1><p class="vb-sub">One word through the ages</p><p>A word stands in Genesis without an explanation, and for more than two thousand years people have tried to hear what it means. In Hebrew it sounds like falling. In Greek and Latin it became <i>giants</i>, and the fall went silent. This page follows the word from the Torah to the Latin and Irish world of Saint Kilian, one witness at a time.</p><p class="vb-by">Nicholas Shane Kouns</p></div></header>

<section id="root"><h2>Three letters, seven ways to fall</h2><p>Nicholas Kouns began here: each era re-reads the same letters through its own lens. The letters are three, nun, pe and lamed. Every reader below works from the same root and hears something else in it.</p>{root}</section>

<section id="journey"><h2>The journey</h2><p>{len(N)} witnesses in five languages. Each mark opens its entry; the colour is the reading it gives.</p><figure>{strip()}<figcaption>{KEY}</figcaption></figure>
<div class="vb-chips" role="group" aria-label="Show one tradition"><button type="button" class="chip" data-f="" aria-pressed="true">All</button><button type="button" class="chip" data-f="jewish" aria-pressed="false">Hebrew and Aramaic</button><button type="button" class="chip" data-f="greek" aria-pressed="false">Greek</button><button type="button" class="chip" data-f="latin" aria-pressed="false">Latin</button><button type="button" class="chip" data-f="irish" aria-pressed="false">Irish</button></div>
<ol class="vb-line">{early}</ol></section>

<section id="seven-names"><h2>Seven names</h2><p>Genesis Rabbah 26:7 says that seven names were given to them, and explains each by its sound. As Nicholas Kouns reads it, language itself becomes the data: every name holds a different quality of terror or power.</p>{seven()}</section>

<section id="scouts"><h2>The scouts and the word they chose</h2><blockquote class="vb-pass"><bdi lang="he" dir="rtl">וְשָׁם רָאִינוּ אֶת־<mark>הַנְּפִילִים</mark> בְּנֵי עֲנָק מִן־<mark>הַנְּפִלִים</mark> וַנְּהִי בְעֵינֵינוּ כַּחֲגָבִים וְכֵן הָיִינוּ בְּעֵינֵיהֶם</bdi></blockquote><p class="vb-en">And there we saw the Nephilim, sons of Anak, of the Nephilim; and we were like grasshoppers in our own eyes, and so we were in theirs. <span>Numbers 13:33</span></p>
<div class="vb-two"><div><h3>The Talmud's question</h3><p>Sotah 35a stops at the last words. That they were grasshoppers in their own eyes, they could know. But in the eyes of others? Rav Mesharshiya calls the scouts liars for it, and asks what is asked of any report: <i>mena havo yad'ei</i>, how did they know? Then the Talmud finds them a way to have known. They had climbed the trees above a mourners' meal, and overheard it. <a href="#sotah-35a">The Aramaic, line by line</a></p></div>
<div class="vb-his"><h3>Nicholas Kouns's reading</h3><p>Numbers 13:33 is the original “intelligence report”. The scouts' words work as “a strategic narrative, not a factual brief”. They take the overwhelming figure of Genesis and set it in front of a frightened people, and its effect is paralysis. He compares the way modern psychological operations use a mythic image to cut off sober judgement. In his words, Nephilim here is “the spies' chosen frame, not a neutral description”.</p></div></div></section>

{ENOCH}
<section id="kilian"><h2>What Kilian's world could hear</h2><p>An Irish pilgrim of the seventh or eighth century who opened Genesis in Latin met one word: <i lang="la">gigantes</i>. Jerome's new translation has it, and so does the older Latin that Augustine quotes. At Numbers 13 the Vulgate has something stranger, <i lang="la">monstra quaedam</i>, “certain monstrous beings”, and then “the race of giants”. The giants still tie the two verses together, but the scouts' first Nephilim have become something else, and the fall is gone.</p>
<p>One Latin book on this page kept it. In his <i>Hebrew Questions</i> Jerome spelled out <i lang="la">Annaphilim</i> and told his readers that it means the falling ones. A commentary on Genesis from about 650 to 750, the <a href="#commemoratio">Commemoratio Geneseos</a>, had that book on its desk, and one of its copies seems to go back to an exemplar in insular script. Along that road the Hebrew sound of the word could reach the readers of Kilian's century.</p>
<p>In Würzburg itself lies <a href="#wuerzburg-64a">M.p.th.f. 64a</a>, a fifth-century Old Latin Bible with parts of Genesis and Ezekiel, washed and written over at Luxeuil. St. Gall probably made the <a href="#zofingen">Zofingen copy of Isidore</a>, with his page on giants, and St. Gall also keeps the shorter Passion of Kilian, in Cod. Sang. 566. The shorter Passion has no giants in it. What joins the two stories is the shelf: the same languages, the same libraries, the same labour of copying.</p>
<figure>{themap()}<figcaption>Blue, the giants of Greek and Latin. Red, the falling of the Hebrew commentators. Purple, the Aramaic scrolls. The lines join a witness to the one it draws on. The ground is made of the atlas's own places. <a href="../geographia/#verbum">Open in Geographia Sacra</a></figcaption></figure></section>

<section id="spine"><h2>The spine: other words, followed the same way</h2><p>Take one word. Give each witness a date, a language, a place, its exact form and its relation to the one before. The archive already holds other words that can be followed so, and three of them are strung here from its own files. The fourth, <i lang="la">Filioque</i>, crossed the same border as the Nephilim, from Greek into Latin. The fifth is the name of a man who, in the Book of Giants, reads the giants their dreams.</p>{"".join(thread(t) for t in THREADS)}
<p>One page goes the other way, six words in one language: <a href="../men-d-rish/">From the Head</a>, a form that begins and ends with the same Syriac word.</p>
<h3>Ready to follow next</h3><ul class="vb-next">{"".join(f'<li><a href="../{n["href"]}"><i lang="la">{h(n["word"])}</i></a> {h(n["line"])}</li>' for n in NEXT)}</ul>
<h3>Next to read on the Nephilim</h3><ul class="vb-next">{"".join(f"<li>{h(x)}</li>" for x in LEADS)}</ul></section>
<footer><p>English renderings are made for this archive from the originals quoted, except Brenton's (1851). Biblical and rabbinic books carry their conventional dates. <a href="../data/verbum.json">The threads, as data</a> · <a href="{GH}tools/verbum.py">The method</a></p></footer></div>
<script>(()=>{{const b=[...document.querySelectorAll('.vb-chips button')],r=[...document.querySelectorAll('.vb-line>li')],show=f=>{{b.forEach(x=>x.setAttribute('aria-pressed',x.dataset.f===f));r.forEach(x=>x.hidden=!!f&&x.dataset.t!==f)}};b.forEach(x=>x.onclick=()=>show(x.dataset.f));document.addEventListener('click',e=>{{const a=e.target.closest('a');if(!a)return;const h=a.getAttribute('href')||'';if(h[0]==='#'&&document.querySelector(h)?.hidden)show('')}})}})()</script></body></html>
'''
PAGE.parent.mkdir(exist_ok=True); PAGE.write_text(page, encoding="utf-8")

def put(path, name, sec, before):
    s = path.read_text(encoding="utf-8"); s = re.sub(rf"<!-- BEGIN {name} .*?<!-- END {name} -->\n", "", s, flags=re.S); assert s.count(before) == 1, (path, before)
    path.write_text(s.replace(before, sec+before), encoding="utf-8")
css = '<link rel="stylesheet" href="../assets/verbum.css">'
put(GEO, "verbum", f'''<!-- BEGIN verbum (tools/verbum.py) -->
{css}<section class="atlas-panel vb-in" id="verbum"><h2>A word that travelled: Nephilim</h2>
<p>Places keep words as they keep books. This one, <bdi lang="he" dir="rtl">נפלים</bdi>, began in Hebrew, where it sounds like falling. In Alexandria it became <i>gigantes</i>, and under that name it went west, to Hippo, to Seville, and into the Latin books that Irish and Frankish readers opened. In the Galilee, in Troyes, Narbonne and Girona, the Hebrew readers went on listening to the fall.</p>
{themap()}
<p>Blue, the giants of Greek and Latin. Red, the falling of the Hebrew commentators. Purple, the Aramaic scrolls from Qumran. A line joins a witness to the one it draws on. In the historical atlas above, the same places stand in the layer Sacra.</p>
<ol class="vb-places">{"".join(f'<li><b>{p["label"]}</b><span>{"; ".join(f"""<a href="../nephilim/#{e["id"]}">{h(title[e["id"]])}</a>, {h(e["date"][0].lower()+e["date"][1:] if e["date"].startswith(("Early", "Before", "Died", "About")) else e["date"])}""" for e in N if e["place"] == k)}</span></li>' for k, p in place.items())}</ol>
<p><a href="../nephilim/">Follow the word, witness by witness</a> · <a href="../linguae/#verbum">Its languages</a> · <a href="../data/verbum.json">The data</a> · <a href="{GH}tools/verbum.py">The method</a></p></section>
<!-- END verbum -->
''', '<section class="atlas-panel"><h2>Sources</h2>')
forms = [("הַנְּפִלִים", "he", "Hebrew", "the falling ones, or the fallen", "gen-6-4"), ("גִּבָּרַיָּא", "arc", "Aramaic, Onkelos", "the mighty ones", "onkelos"), ("γίγαντες", "grc", "Greek", "giants", "lxx-gen"), ("gigantes", "la", "Latin, Genesis", "giants", "vulgate-gen"), ("monstra", "la", "Latin, Numbers", "monstrous beings", "vulgate-num"), ("Fomoir", "mga", "Middle Irish", "a name among Cain's descendants", "cain-irish")]
put(LIN, "verbum", f'''<!-- BEGIN verbum (tools/verbum.py) -->
{css}<section class="col vb-in" id="verbum"><h2>Two words followed</h2><p>One word keeps its meaning wherever it goes. Another loses it at the first border. <i>Rūaḥ</i> was breath and wind and spirit in Hebrew, and Greek and Latin each found a word that is all three. The Nephilim were not so lucky: Hebrew hears them fall, and Greek and Latin see only giants.</p>
<ul class="vb-forms">{"".join(f'<li><a href="../nephilim/#{i}">{span(f, l)}<b>{t}</b><span>{m}</span></a></li>' for f, l, t, m, i in forms)}</ul><p><a href="../nephilim/">Nephilim: one word through the ages</a> · <a href="../geographia/#verbum">Its places</a></p>{thread(THREADS[0])}<p><a href="../men-d-rish/">From the Head</a>: six Syriac words that make one form, and the phrase the Syriac Bible uses for being born again.</p></section>
<!-- END verbum -->
''', '<section class="col"><h2>Alphabet atlas</h2>')
print(len(N), "entries,", sum(e["place"] is not None for e in N), "placed;", {t["id"]: len(t["entries"]) for t in THREADS})
