import json
# US places you can't drive to (countdown, 18 Dec 2026). Facts: Wikipedia/NPS/USPS/CBS/NASA EO, see chat.
L = [
 (["You *can't drive* to", 'these *5 places* in America.'], ["You can't drive to", 'These five places in America.'],
  ['America की इन *5 जगहों* पर', 'आप *car से नहीं* जा सकते।'], ['America की इन five जगहों पर', 'आप car से नहीं जा सकते।']),
 (['Number 5:', 'the *Northwest Angle*, Minnesota.'], ['Number five:', 'The Northwest Angle, Minnesota.'],
  ['Number 5:', '*Northwest Angle*, Minnesota.'], ['Number five:', 'Northwest Angle, Minnesota.']),
 (['A *1783* map mistake cut it off.', 'Want to drive in?', '*Through Canada.*'], ['A seventeen eighty-three map mistake cut it off.', 'Want to drive in?', 'Through Canada.'],
  ['*1783* की एक map गलती ने इसे काट दिया।', 'car से जाना है?', '*Canada* से होकर।'], ['seventeen eighty-three की एक map गलती ने इसे काट दिया।', 'car से जाना है?', 'Canada से होकर।']),
 (['Number 4:', '*Supai*, deep in the Grand Canyon.'], ['Number four:', 'Supai, deep in the Grand Canyon.'],
  ['Number 4:', '*Supai*, Grand Canyon के अंदर।'], ['Number four:', 'Supai, Grand Canyon के अंदर।']),
 (['No road at all.', '*8 miles* of trail...', 'and the mail? It comes by *mule.*'], ['No road at all.', 'Eight miles of trail...', 'And the mail? It comes by mule.'],
  ['कोई सड़क ही नहीं।', '*8 miles* का पैदल रास्ता...', 'और डाक? *खच्चर* से आती है।'], ['कोई सड़क ही नहीं।', 'eight miles का पैदल रास्ता...', 'और डाक? खच्चर से आती है।']),
 (['Number 3:', '*Point Roberts*, Washington.'], ['Number three:', 'Point Roberts, Washington.'],
  ['Number 3:', '*Point Roberts*, Washington.'], ['Number three:', 'Point Roberts, Washington.']),
 (['Kids here cross the border', '*4 times* a day...', 'just to get to school.'], ['Kids here cross the border', 'Four times a day...', 'Just to get to school.'],
  ['यहाँ के बच्चे border पार करते हैं', 'दिन में *4 बार*...', 'सिर्फ़ school जाने के लिए।'], ['यहाँ के बच्चे border पार करते हैं', 'दिन में four बार...', 'सिर्फ़ school जाने के लिए।']),
 (['And the top 2?', 'Even *crazier.*'], ['And the top two?', 'Even crazier.'],
  ['और top 2?', 'और भी *crazy!*'], ['और top two?', 'और भी crazy!']),
 (['Number 2: *Utqiagvik*,', 'the northernmost city in America.'], ['Number two: Utqiagvik,', 'The northernmost city in America.'],
  ['Number 2: *Utqiagvik*,', 'America का सबसे उत्तरी शहर।'], ['Number two: Utqiagvik,', 'America का सबसे उत्तरी शहर।']),
 (['No road leads there.', 'You have to *fly in.*'], ['No road leads there.', 'You have to fly in.'],
  ['वहाँ कोई सड़क नहीं जाती।', 'जाना है तो *plane* से।'], ['वहाँ कोई सड़क नहीं जाती।', 'जाना है तो plane से।']),
 (['And number 1...', 'is a *state capital!*'], ['And number one...', 'Is a state capital!'],
  ['और number 1...', 'एक *state की capital* है!'], ['और number one...', 'एक state की capital है!']),
 (['*Juneau*, Alaska.', 'Mountains and a giant *icefield* wall it in.'], ['Juneau, Alaska.', 'Mountains and a giant icefield wall it in.'],
  ['*Juneau*, Alaska.', 'पहाड़ और *बर्फ़ के मैदान* इसे घेरे हुए हैं।'], ['Juneau, Alaska.', 'पहाड़ और बर्फ़ के मैदान इसे घेरे हुए हैं।']),
 (['The city is bigger than *Rhode Island*...', 'and *no road* leads out.'], ['The city is bigger than Rhode Island...', 'And no road leads out.'],
  ['ये शहर *Rhode Island* से भी बड़ा है...', 'और बाहर जाने की *कोई सड़क नहीं।*'], ['ये शहर Rhode Island से भी बड़ा है...', 'और बाहर जाने की कोई सड़क नहीं।']),
 (['So if you live here...', 'good luck driving home.', 'Because...'], ['So if you live here...', 'Good luck driving home.', 'Because...'],
  ['तो अगर आप यहाँ रहते हो...', 'car से घर जाना भूल जाओ।', 'क्योंकि...'], ['तो अगर आप यहाँ रहते हो...', 'car से घर जाना भूल जाओ।', 'क्योंकि...']),
]
HI2 = [
 (['America की इन *5 जगहों* पर', '*car से नहीं* जा सकते।'], ['America की इन five जगहों पर', 'car से नहीं जा सकते।']),
 (['Number 5:', '*Northwest Angle!*'], ['Number five:', 'Northwest Angle!']),
 (['*1783* की map गलती ने इसे काट दिया।', 'car से जाना है?', '*Canada* से होकर!'], ['seventeen eighty-three की map गलती ने इसे काट दिया।', 'car से जाना है?', 'Canada से होकर!']),
 (['Number 4:', '*Supai*, Grand Canyon में।'], ['Number four:', 'Supai, Grand Canyon में।']),
 (['सड़क ही नहीं।', '*8 miles* पैदल...', 'डाक भी *खच्चर* से आती है!'], ['सड़क ही नहीं।', 'eight miles पैदल...', 'डाक भी खच्चर से आती है!']),
 (['Number 3:', '*Point Roberts!*'], ['Number three:', 'Point Roberts!']),
 (['बच्चे border पार करते हैं', 'दिन में *4 बार*...', 'school के लिए!'], ['बच्चे border पार करते हैं', 'दिन में four बार...', 'school के लिए!']),
 (['और top 2?', 'और भी *crazy!*'], ['और top two?', 'और भी crazy!']),
 (['Number 2: *Utqiagvik*,', 'America का सबसे उत्तरी शहर।'], ['Number two: Utqiagvik,', 'America का सबसे उत्तरी शहर।']),
 (['कोई सड़क नहीं।', 'सिर्फ़ *plane* से!'], ['कोई सड़क नहीं।', 'सिर्फ़ plane से!']),
 (['और number 1...', 'एक *state की capital* है!'], ['और number one...', 'एक state की capital है!']),
 (['*Juneau*, Alaska.', 'चारों तरफ़ *पहाड़ और बर्फ़।*'], ['Juneau, Alaska.', 'चारों तरफ़ पहाड़ और बर्फ़।']),
 (['ये शहर *Rhode Island* से बड़ा है...', 'पर बाहर की *कोई सड़क नहीं!*'], ['ये शहर Rhode Island से बड़ा है...', 'पर बाहर की कोई सड़क नहीं!']),
 (['तो यहाँ रहते हो...', 'car से घर? भूल जाओ।', 'क्योंकि...'], ['तो यहाँ रहते हो...', 'car से घर? भूल जाओ।', 'क्योंकि...']),
]
L = [(a, b, c2, d2) for (a, b, c, d), (c2, d2) in zip(L, HI2)]
en = {'lines': [{'who': 'Narrator', 'chunks': a, 'tc': b, 'tts': ' '.join(b)} for a, b, c, d in L]}
hi = {'lines': [{'who': 'Narrator', 'chunks': c, 'tc': d, 'tts': ' '.join(d), 'chunks_en': a} for a, b, c, d in L]}
for a, b, c, d in L: assert len(a) == len(b) == len(c) == len(d), a
json.dump(en, open('script.json', 'w'), ensure_ascii=False, indent=1); json.dump(hi, open('script_hi.json', 'w'), ensure_ascii=False, indent=1)
print('EN words', sum(len(l['tts'].split()) for l in en['lines']), 'HI words', sum(len(l['tts'].split()) for l in hi['lines']), 'lines', len(L))
CORE = ("The Narrator is SUPER excited, practically bursting with energy: a hyped-up, thrilled YouTube host who can't believe how cool this story is and can't wait to tell you. Huge smile in the voice the whole way, bright and punchy, loud-ish and lively. Wide, dramatic pitch movement: rise with real wonder on every question, hit every number with genuine amazement ('WOW' energy), build excitement through each line, and land each punchline with a grin after a tiny comic pause. ")
COUNT = "This is a countdown: every 'Number five / four / three / two' is announced like a game-show host revealing the next rank, short and punchy, with a tiny beat before the place name. 'And number one...' is the biggest moment: a dramatic beat, then 'is a state capital!' in pure disbelief. "
PRON = "Pronounce 'Supai' as soo-PIE, 'Utqiagvik' as oot-KYAH-vik, 'Juneau' as JOO-noh, and say 'Northwest Angle', 'Point Roberts' and 'Rhode Island' naturally. Read ONLY the text provided, word for word, every line in order; never add words of your own."
PRON_HI = "Pronounce 'Supai' as soo-PIE, 'Utqiagvik' as oot-KYAH-vik, 'Juneau' as JOO-noh, and say 'Northwest Angle', 'Point Roberts', 'Grand Canyon' and 'Rhode Island' naturally, the way Indian creators say them. Read ONLY the text provided, word for word, every line in order; never add words of your own."
DIR_EN = ("Narrate this as a high-energy countdown geography Short for BHUGOL, a popular geography fun-facts YouTube channel. " + CORE + COUNT + "'Through Canada.' lands as a punchy reveal with a grin. 'And the mail? It comes by mule.' is delighted disbelief. 'And the top two? Even crazier.' leans in, whispered-excited, like a secret. Keep the whole read brisk and energetic, never slow. The last line trails off unfinished on 'Because...', voice staying up, so it loops straight back into the first line. Pace is quick and bouncy, about 175 words per minute, short crisp pauses; never slow, flat, calm, sleepy, bored or documentary-serious. VOICE IDENTITY: always the same warm baritone host, same person and same high energy level throughout. Accent: native General American English narrator, neutral American accent from the first word to the last. " + PRON)
DIR_HI = ("Narrate this as a high-energy countdown geography Short for BHUGOL, a popular geography fun-facts YouTube channel, in natural spoken Hindi like a top Indian geography explainer channel. " + CORE + COUNT + "'Canada से होकर।' lands as a punchy reveal with a grin. 'और डाक? खच्चर से आती है।' is delighted disbelief. 'और top two? और भी crazy!' leans in, whispered-excited, like a secret. Keep the whole read brisk and energetic, never slow; this Hindi read must be TIGHT and fast-moving. Numbers and English words (America, car, Number five, four, three, two, one, Northwest Angle, Minnesota, seventeen eighty-three, map, Canada, Supai, Grand Canyon, eight miles, Point Roberts, Washington, border, school, top two, crazy, Utqiagvik, plane, state, capital, Juneau, Alaska, Rhode Island) are spoken in English, naturally, the way Indian creators mix them. The last line trails off unfinished on 'क्योंकि...', voice staying up, so it loops straight back into the first line. Pace is quick and bouncy with short crisp pauses; never slow, flat, calm, sleepy, bored or documentary-serious. VOICE IDENTITY: always the same warm baritone host, same person and same high energy level throughout. " + PRON_HI)
for lang, S, D in (('en', en, DIR_EN), ('hi', hi, DIR_HI)):
    job = {'id': f'nodr-{lang}-g38', 'models': ['gemini-3.8-flash-tts'], 'items': [{'name': f'narration_{lang}', 'direction': D, 'speakers': {'Narrator': 'Sadaltager', 'Chars': 'Puck'}, 'lines': [['Narrator', l['tts']] for l in S['lines']]}]}
    json.dump(job, open(f'job-{lang}.json', 'w'), ensure_ascii=False, indent=1)
