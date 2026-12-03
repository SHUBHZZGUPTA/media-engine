import json
N, C = 'Narrator', 'Chars'
# (who, display chunks EN, tts chunks EN, display chunks HI, tts chunks HI)
L = [
 (N, ["How do you *escape*", "the most *powerful emperor*", "on *Earth?*"], ["How do you escape", "the most powerful emperor", "on Earth?"],
     ["दुनिया के सबसे *ताकतवर बादशाह*", "की कैद से", "कैसे *भागोगे?*"], ["दुनिया के सबसे ताकतवर बादशाह", "की कैद से", "कैसे भागोगे?"]),
 (N, ["*Step one:*", "get invited", "to his *birthday.*"], ["Step one:", "get invited", "to his birthday."],
     ["*Step one:*", "उसके *birthday* पर", "invite हो जाओ।"], ["Step one:", "उसके birthday पर", "invite हो जाओ।"]),
 (N, ["It's *1666.*", "The Mughal emperor *Aurangzeb*", "rules *most of India.*"], ["It's sixteen sixty-six.", "The Mughal emperor Aurangzeb", "rules most of India."],
     ["साल *1666.*", "Mughal बादशाह *Aurangzeb* का राज", "*लगभग पूरे India* पर है।"], ["साल sixteen sixty-six.", "Mughal बादशाह Aurangzeb का राज", "लगभग पूरे India पर है।"]),
 (N, ["Kings everywhere", "*bow* to him."], ["Kings everywhere", "bow to him."],
     ["हर राजा", "उसके आगे *झुकता* है।"], ["हर राजा", "उसके आगे झुकता है।"]),
 (N, ["But near today's *Pune,*", "one Maratha leader *won't.*", "*Shivaji Maharaj.*"], ["But near today's Pune,", "one Maratha leader won't.", "Shivaji Maharaj."],
     ["लेकिन आज के *Pune* के पास,", "एक Maratha राजा *नहीं झुकता।*", "*Shivaji Maharaj.*"], ["लेकिन आज के Pune के पास,", "एक Maratha राजा नहीं झुकता।", "Shivaji Maharaj."]),
 (N, ["So the emperor", "sends a *giant army.*"], ["So the emperor", "sends a giant army."],
     ["तो बादशाह", "एक *बड़ी फ़ौज* भेजता है।"], ["तो बादशाह", "एक बड़ी फ़ौज भेजता है।"]),
 (N, ["Shivaji Maharaj is *cornered*", "at *Purandar* fort...", "and signs a *peace deal.*"], ["Shivaji Maharaj is cornered", "at Purandar fort...", "and signs a peace deal."],
     ["Shivaji Maharaj", "*Purandar* किले में घिर जाते हैं...", "और *संधि* करनी पड़ती है।"], ["Shivaji Maharaj", "Purandar किले में घिर जाते हैं...", "और संधि करनी पड़ती है।"]),
 (N, ["The *price?*", "*23* of his forts.", "He keeps just *12.*"], ["The price?", "Twenty-three of his forts.", "He keeps just twelve."],
     ["*कीमत?*", "उनके *23* किले।", "बचे सिर्फ *12.*"], ["कीमत?", "उनके twenty-three किले।", "बचे सिर्फ twelve."]),
 (N, ["And *one more thing:*", "he must travel to *Agra,*", "to the *emperor's court.*"], ["And one more thing:", "he must travel to Agra,", "to the emperor's court."],
     ["और *एक शर्त:*", "उन्हें *Agra* जाना होगा,", "*बादशाह के दरबार* में।"], ["और एक शर्त:", "उन्हें Agra जाना होगा,", "बादशाह के दरबार में।"]),
 (N, ["That's over", "*1,000 kilometres*", "from *home.*"], ["That's over", "a thousand kilometres", "from home."],
     ["घर से", "*1,000 kilometre*", "से भी *दूर।*"], ["घर से", "one thousand kilometre", "से भी दूर।"]),
 (N, ["He arrives on *May 12th...*", "the emperor's", "*50th birthday.*"], ["He arrives on May twelfth...", "the emperor's", "fiftieth birthday."],
     ["वो *12 May* को पहुंचते हैं...", "बादशाह का", "*50th birthday.*"], ["वो twelve May को पहुंचते हैं...", "बादशाह का", "fiftieth birthday."]),
 (N, ["So *where* does the court", "make him *stand?*"], ["So where does the court", "make him stand?"],
     ["तो दरबार में उन्हें", "*कहां* खड़ा किया गया?"], ["तो दरबार में उन्हें", "कहां खड़ा किया गया?"]),
 (N, ["At the *back.*", "With officers", "of his *young son's rank.*"], ["At the back.", "With officers", "of his young son's rank."],
     ["सबसे *पीछे।*", "उनके *छोटे बेटे* के", "*rank* वालों के साथ।"], ["सबसे पीछे।", "उनके छोटे बेटे के", "rank वालों के साथ।"]),
 (C, ["\"That's my *son's* rank!\""], ["That's my son's rank!"],
     ["\"ये तो मेरे *बेटे* का rank है!\""], ["ये तो मेरे बेटे का rank है!"]),
 (N, ["The story goes,", "he *turned his back* on the emperor", "and *walked out.*"], ["The story goes,", "he turned his back on the emperor", "and walked out."],
     ["कहते हैं,", "उन्होंने बादशाह को *पीठ दिखाई*", "और *बाहर चले गए।*"], ["कहते हैं,", "उन्होंने बादशाह को पीठ दिखाई", "और बाहर चले गए।"]),
 (N, ["*Nobody*", "does that."], ["Nobody", "does that."],
     ["ऐसा *कोई*", "नहीं करता।"], ["ऐसा कोई", "नहीं करता।"]),
 (N, ["So the emperor", "*locks him* in a house.", "*Guards* on every side."], ["So the emperor", "locks him in a house.", "Guards on every side."],
     ["तो बादशाह उन्हें", "एक घर में *बंद* कर देता है।", "चारों तरफ *पहरा।*"], ["तो बादशाह उन्हें", "एक घर में बंद कर देता है।", "चारों तरफ पहरा।"]),
 (N, ["*No army.*", "*No forts.*", "*No way out.*"], ["No army.", "No forts.", "No way out."],
     ["*न फ़ौज।*", "*न किले।*", "*न कोई रास्ता।*"], ["न फ़ौज।", "न किले।", "न कोई रास्ता।"]),
 (N, ["So Shivaji Maharaj", "gets *sick.*", "Or at least... he *says* he does."], ["So Shivaji Maharaj", "gets sick.", "Or at least... he says he does."],
     ["तो Shivaji Maharaj", "*बीमार* पड़ जाते हैं।", "या कम से कम... *कहते* तो यही हैं।"], ["तो Shivaji Maharaj", "बीमार पड़ जाते हैं।", "या कम से कम... कहते तो यही हैं।"]),
 (N, ["And *every day,*", "he sends out huge *baskets of sweets,*", "for holy men and the poor."], ["And every day,", "he sends out huge baskets of sweets,", "for holy men and the poor."],
     ["और *रोज़,*", "वो *मिठाई की बड़ी टोकरियां* बाहर भेजते हैं,", "साधुओं और गरीबों के लिए।"], ["और रोज़,", "वो मिठाई की बड़ी टोकरियां बाहर भेजते हैं,", "साधुओं और गरीबों के लिए।"]),
 (N, ["At first,", "the guards check", "*every single basket.*"], ["At first,", "the guards check", "every single basket."],
     ["शुरू में,", "पहरेदार", "*हर टोकरी* check करते हैं।"], ["शुरू में,", "पहरेदार", "हर टोकरी check करते हैं।"]),
 (C, ["\"Sweets. *Again.*\""], ["Sweets. Again."],
     ["\"मिठाई। *फिर से।*\""], ["मिठाई। फिर से।"]),
 (N, ["*Weeks* pass.", "And the guards", "*stop checking.*"], ["Weeks pass.", "And the guards", "stop checking."],
     ["*हफ्ते* बीतते हैं।", "और पहरेदार", "*check करना छोड़* देते हैं।"], ["हफ्ते बीतते हैं।", "और पहरेदार", "check करना छोड़ देते हैं।"]),
 (N, ["But that's still not", "the *clever* part."], ["But that's still not", "the clever part."],
     ["लेकिन असली", "*चालाकी* अभी बाकी है।"], ["लेकिन असली", "चालाकी अभी बाकी है।"]),
 (N, ["One *August evening,*", "*two baskets*", "leave the house."], ["One August evening,", "two baskets", "leave the house."],
     ["*August की एक शाम,*", "*दो टोकरियां*", "घर से निकलती हैं।"], ["August की एक शाम,", "दो टोकरियां", "घर से निकलती हैं।"]),
 (N, ["Inside one:", "*Shivaji Maharaj.*", "Inside the other: *his son.*"], ["Inside one:", "Shivaji Maharaj.", "Inside the other: his son."],
     ["एक में:", "*Shivaji Maharaj.*", "दूसरी में: *उनका बेटा।*"], ["एक में:", "Shivaji Maharaj.", "दूसरी में: उनका बेटा।"]),
 (N, ["Back in his bed", "lies a *lookalike,*", "wearing his *gold bracelet.*"], ["Back in his bed", "lies a lookalike,", "wearing his gold bracelet."],
     ["और उनके बिस्तर पर", "लेटा है एक *हमशक्ल,*", "उनका *सोने का कड़ा* पहने।"], ["और उनके बिस्तर पर", "लेटा है एक हमशक्ल,", "उनका सोने का कड़ा पहने।"]),
 (N, ["So the guards think", "he's *still asleep.*"], ["So the guards think", "he's still asleep."],
     ["तो पहरेदारों को लगता है,", "वो *अभी सो रहे हैं।*"], ["तो पहरेदारों को लगता है,", "वो अभी सो रहे हैं।"]),
 (N, ["By the time they find out,", "he's *gone...*", "dressed as a *holy man.*"], ["By the time they find out,", "he's gone...", "dressed as a holy man."],
     ["जब तक पता चलता है,", "वो *जा चुके हैं...*", "*साधु के भेस* में।"], ["जब तक पता चलता है,", "वो जा चुके हैं...", "साधु के भेस में।"]),
 (N, ["And the classic account says", "he didn't run *south.*", "He went *east,*", "the *long way* around India."], ["And the classic account says", "he didn't run south.", "He went east,", "the long way around India."],
     ["और मशहूर किस्से के मुताबिक,", "वो *south* नहीं भागे।", "वो *east* गए,", "पूरे India का *लंबा चक्कर* लगाकर।"], ["और मशहूर किस्से के मुताबिक,", "वो south नहीं भागे।", "वो east गए,", "पूरे India का लंबा चक्कर लगाकर।"]),
 (N, ["Back home,", "he takes his *forts back.*", "*One by one.*"], ["Back home,", "he takes his forts back.", "One by one."],
     ["घर लौटकर,", "उन्होंने अपने *किले वापस* लिए।", "*एक-एक करके।*"], ["घर लौटकर,", "उन्होंने अपने किले वापस लिए।", "एक-एक करके।"]),
 (N, ["And *eight years later,*", "the man in the basket", "is *crowned king.*"], ["And eight years later,", "the man in the basket", "is crowned king."],
     ["और *आठ साल बाद,*", "टोकरी वाला वो इंसान", "*राजा* बना।"], ["और आठ साल बाद,", "टोकरी वाला वो इंसान", "राजा बना।"]),
 (N, ["Which makes you", "*wonder...*"], ["Which makes you", "wonder..."],
     ["तो *सोचो ज़रा...*", "आखिर"], ["तो सोचो ज़रा...", "आखिर"]),
]
en = {'lines': [{'who': w, 'chunks': a, 'tc': b, 'tts': ' '.join(b)} for w, a, b, c, d in L]}
hi = {'lines': [{'who': w, 'chunks': c, 'tc': d, 'tts': ' '.join(d), 'chunks_en': a} for w, a, b, c, d in L]}
for w, a, b, c, d in L: assert len(a) == len(b) == len(c) == len(d), a
json.dump(en, open('script.json', 'w'), ensure_ascii=False, indent=1); json.dump(hi, open('script_hi.json', 'w'), ensure_ascii=False, indent=1)
print('EN words', sum(len(l['tts'].split()) for l in en['lines']), 'lines', len(L))
BASE = ("Narrate this as a gripping true escape story for BHUGOL, a popular geography and history fun-facts YouTube channel. The Narrator is an excited storyteller who loves this story: bright, warm and very expressive, with real suspense. Open with a big curious hook, playful on 'Step one'. Stay lively and quick through the setup. From 'locks him in a house' to 'stop checking', drop into a hushed, tense, leaning-in tone, slightly slower, as if sharing a secret plan. Lift again with rising excitement from 'One August evening', and make 'crowned king' the triumphant peak. Say every number with genuine amazement and land each short punch line ('Nobody does that.', 'No way out.') after a tiny pause. Always say the name 'Shivaji Maharaj' with warmth and respect, never jokingly. The two Chars lines are short character voices: the first is a proud, indignant king; the second is a bored, deadpan guard. The last line trails off unfinished, voice staying up, so it loops straight back into the first line. Pace about 165 words per minute with short crisp pauses; never flat, sleepy or documentary-serious. VOICE IDENTITY: always the same warm baritone host, same person throughout. Pronounce 'Shivaji' as 'shi-VAA-jee', 'Maharaj' as 'muh-haa-RAAJ', 'Aurangzeb' as 'OW-rung-zeb', 'Purandar' as 'poo-RUN-dur', 'Pune' as 'POO-nay', 'Agra' as 'AAG-raa'.")
DIR_EN = BASE + " Accent: native General American English narrator, neutral American accent from the first word to the last."
DIR_HI = BASE + " Language: natural spoken Hindi like a top Indian explainer channel. Numbers and English words (Step one, birthday, invite, rank, check, August, south, east, kilometre, India) are spoken in English, naturally, the way Indian creators mix them."
for lang, S, D in (('en', en, DIR_EN), ('hi', hi, DIR_HI)):
    job = {'id': f'agra-{lang}-g38', 'models': ['gemini-3.8-flash-tts'], 'items': [{'name': f'narration_{lang}', 'direction': D, 'speakers': {'Narrator': 'Sadaltager', 'Chars': 'Puck'}, 'lines': [[l['who'], l['tts']] for l in S['lines']]}]}
    json.dump(job, open(f'/home/claude/media-engine/jobs/tts/agra-{lang}-g38.json', 'w'), ensure_ascii=False, indent=1)
