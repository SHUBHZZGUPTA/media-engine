import json
# "5 MORE capitals everyone gets wrong" countdown (24 Dec 2026). Facts: Wikipedia (Ankara, Istanbul pop 2025 TurkStat), NZ History (Wellington 1865),
# Interfax/Wikipedia (Akmola 1997 -> Astana 1998 -> Nur-Sultan 2019 -> Astana 2022), Wikipedia (Kotte legislative, Colombo executive/judicial),
# The National / Atlas Obscura / CBS (Naypyidaw 2005, a day's notice, 20-lane highway, empty).
L = [
 (['*5 more* capitals', 'almost everyone gets *wrong.*'], ['Five more capitals', 'Almost everyone gets wrong.'],
  ['*5 और* capitals', 'जो लगभग सब *गलत* बताते हैं।'], ['five और capitals', 'जो लगभग सब गलत बताते हैं।']),
 (['Number 5: Turkey.', 'Not Istanbul...', "it's *Ankara!*"], ['Number five: Turkey.', 'Not Istanbul...', "It's Ankara!"],
  ['Number 5: Turkey.', 'Istanbul नहीं...', '*Ankara!*'], ['Number five: Turkey.', 'Istanbul नहीं...', 'Ankara!']),
 (['Istanbul is almost *3 times* bigger,', 'but Atatürk picked Ankara in *1923.*'], ['Istanbul is almost three times bigger,', 'But Ataturk picked Ankara in nineteen twenty-three.'],
  ['Istanbul लगभग *3 गुना* बड़ा है,', 'पर *1923* में Atatürk ने Ankara चुना।'], ['Istanbul लगभग three गुना बड़ा है,', 'पर nineteen twenty-three में Ataturk ने Ankara चुना।']),
 (['Number 4: New Zealand.', 'Not Auckland...', "it's *Wellington!*"], ['Number four: New Zealand.', 'Not Auckland...', "It's Wellington!"],
  ['Number 4: New Zealand.', 'Auckland नहीं...', '*Wellington!*'], ['Number four: New Zealand.', 'Auckland नहीं...', 'Wellington!']),
 (['In *1865* they moved it to the middle,', 'so nobody had to sail too far.'], ['In eighteen sixty-five they moved it to the middle,', 'So nobody had to sail too far.'],
  ['*1865* में capital बीच में ले आए,', 'ताकि किसी को दूर न जाना पड़े।'], ['eighteen sixty-five में capital बीच में ले आए,', 'ताकि किसी को दूर न जाना पड़े।']),
 (['Number 3: Kazakhstan.', 'Not Almaty...', "it's *Astana!*"], ['Number three: Kazakhstan.', 'Not Almaty...', "It's Astana!"],
  ['Number 3: Kazakhstan.', 'Almaty नहीं...', '*Astana!*'], ['Number three: Kazakhstan.', 'Almaty नहीं...', 'Astana!']),
 (["Since *1997* it's been Akmola,", 'Astana, *Nur-Sultan...*', 'and Astana *again!*'], ["Since nineteen ninety-seven it's been Akmola,", 'Astana, Nur-Sultan...', 'And Astana again!'],
  ['*1997* से इसके नाम: Akmola,', 'Astana, *Nur-Sultan...*', 'और फिर से *Astana!*'], ['nineteen ninety-seven से इसके नाम: Akmola,', 'Astana, Nur-Sultan...', 'और फिर से Astana!']),
 (['But the top 2?', 'Even *weirder.*'], ['But the top two?', 'Even weirder.'],
  ['और top 2?', 'और भी *अजीब!*'], ['और top two?', 'और भी अजीब!']),
 (['Number 2: Sri Lanka.', 'Colombo? *Half* right...', 'the official one is', '*Sri Jayawardenepura Kotte!*'], ['Number two: Sri Lanka.', 'Colombo? Half right...', 'The official one is', 'Sri Jayawardenepura Kotte!'],
  ['Number 2: Sri Lanka.', 'Colombo? *आधा* सही...', 'Official capital है', '*Sri Jayawardenepura Kotte!*'], ['Number two: Sri Lanka.', 'Colombo? आधा सही...', 'Official capital है', 'Sri Jayawardenepura Kotte!']),
 (['Try saying that', '*3 times* fast.'], ['Try saying that', 'Three times fast.'],
  ['ये नाम', '*3 बार* जल्दी बोलकर दिखाओ!'], ['ये नाम', 'three बार जल्दी बोलकर दिखाओ!']),
 (['And number 1: Myanmar.', 'Not Yangon...', "it's *Naypyidaw!*"], ['And number one: Myanmar.', 'Not Yangon...', "It's Naypyidaw!"],
  ['और number 1: Myanmar.', 'Yangon नहीं...', '*Naypyidaw!*'], ['और number one: Myanmar.', 'Yangon नहीं...', 'Naypyidaw!']),
 (['In *2005* the government moved there', 'with a *day\'s* notice.'], ['In two thousand five the government moved there', "With a day's notice."],
  ['*2005* में सरकार वहाँ shift हुई,', 'सिर्फ़ *एक दिन* के notice पर!'], ['two thousand five में सरकार वहाँ shift हुई,', 'सिर्फ़ एक दिन के notice पर!']),
 (['Now it has a *20-lane* highway...', 'and almost *no cars.*'], ['Now it has a twenty-lane highway...', 'And almost no cars.'],
  ['आज वहाँ *20-lane* highway है...', 'पर गाड़ियाँ लगभग *नहीं!*'], ['आज वहाँ twenty-lane highway है...', 'पर गाड़ियाँ लगभग नहीं!']),
 (['So next time someone asks for a capital...', 'careful.', 'Because there are...'], ['So next time someone asks for a capital...', 'Careful.', 'Because there are...'],
  ['तो अगली बार कोई capital पूछे...', 'सावधान!', 'क्योंकि ऐसे...'], ['तो अगली बार कोई capital पूछे...', 'सावधान!', 'क्योंकि ऐसे...']),
]
en = {'lines': [{'who': 'Narrator', 'chunks': a, 'tc': b, 'tts': ' '.join(b)} for a, b, c, d in L]}
hi = {'lines': [{'who': 'Narrator', 'chunks': c, 'tc': d, 'tts': ' '.join(d), 'chunks_en': a} for a, b, c, d in L]}
for a, b, c, d in L: assert len(a) == len(b) == len(c) == len(d), a
json.dump(en, open('script.json', 'w'), ensure_ascii=False, indent=1); json.dump(hi, open('script_hi.json', 'w'), ensure_ascii=False, indent=1)
print('EN words', sum(len(l['tts'].split()) for l in en['lines']), 'HI words', sum(len(l['tts'].split()) for l in hi['lines']), 'lines', len(L))
CORE = ("The Narrator is SUPER excited, practically bursting with energy: a hyped-up, thrilled YouTube host who can't believe how cool this story is and can't wait to tell you. Huge smile in the voice the whole way, bright and punchy, loud-ish and lively. Wide, dramatic pitch movement: rise with real wonder on every question, hit every number with genuine amazement ('WOW' energy), build excitement through each line, and land each punchline with a grin after a tiny comic pause. ")
DIR_EN = ("Narrate this as a high-energy geography Short for BHUGOL, a popular geography fun-facts YouTube channel. " + CORE +
 "Each 'Number five / four / three / two' is a quick, excited tease with a grin, voice up, never announcer-like. "
 "Every 'Not ...' is playful, and every 'It's ...!' lands as a bright, delighted reveal. 'Akmola, Astana, Nur-Sultan... and Astana again!' builds into laughing disbelief. "
 "'But the top two? Even weirder.' leans in, whispered-excited, like a secret. 'Try saying that three times fast' comes with a grin. "
 "The last line trails off unfinished on 'Because there are...', voice staying up, so it loops straight back into the first line. "
 "Pace is fast and bouncy, about 190 words per minute, with only tiny pauses between lines; never slow, flat, calm, sleepy, bored or documentary-serious. Same bright host in a lifted mid-high register, never deep. Accent: native General American English narrator, neutral American accent from the first word to the last. "
 "Pronounce 'Ataturk' as AT-uh-turk, 'Almaty' as al-MAH-tee, 'Astana' as as-TAH-nah, 'Akmola' as ak-MOH-lah, 'Nur-Sultan' as noor-sool-TAHN, 'Sri Jayawardenepura Kotte' as shree jah-yah-war-deh-neh-POO-rah KOHT-teh, 'Naypyidaw' as nay-pyee-DAW. Read ONLY the text provided, word for word, every line in order; never add words of your own.")
DIR_HI = ("Narrate this as a high-energy geography Short for BHUGOL, a popular geography fun-facts YouTube channel, in natural spoken Hindi like a top Indian geography explainer channel. " + CORE +
 "Each 'Number five / four / three / two' is a quick, excited tease, said with a grin like you're letting a friend in on a secret, voice up, never deep or announcer-like. "
 "Every 'nahin...' is playful and every capital name lands as a bright, delighted reveal. The 'top two' tease is whispered-excited, like a secret. "
 "Numbers, place names and English words are spoken in English, naturally, the way Indian creators mix them. Pronounce Ataturk as AT-uh-turk, Almaty as al-MAH-tee, Astana as as-TAH-nah, Sri Jayawardenepura Kotte as shree jah-yah-war-deh-neh-POO-rah KOHT-teh, Naypyidaw as nay-pyee-DAW. "
 "Quick and bouncy with short crisp pauses; never slow, flat, calm, sleepy or documentary-serious. The last line trails off on the last word, voice staying up, so it loops into the first line. "
 "VOICE IDENTITY: always the same warm baritone host, same person and same high energy level throughout. Read ONLY the text provided, word for word, every line in order.")
for lang, S, Dd in (('en', en, DIR_EN), ('hi', hi, DIR_HI)):
    job = {'id': f'cap2-{lang}-g38', 'models': ['gemini-3.8-flash-tts'], 'items': [{'name': f'narration_{lang}', 'direction': Dd, 'speakers': {'Narrator': 'Sadaltager', 'Chars': 'Puck'}, 'lines': [['Narrator', l['tts']] for l in S['lines']]}]}
    json.dump(job, open(f'job-{lang}.json', 'w'), ensure_ascii=False, indent=1); print(lang, 'direction', len(Dd))
