# "What Country Is This?" 3D globe quiz Short (7 Dec 2026): EN + HI script and both Gemini 3.8 TTS jobs.
# Line kinds: hook (0), then per country a cue line ("Number one.") and an answer line, then the loop line.
import json
# (kind, display EN, tts EN, display HI, tts HI)
L = [
 ('hook', ["It's *only* the shape.", "*Three seconds* each.", "How many can you *name?*"], ["It's only the shape.", "Three seconds each.", "How many can you name?"],
  ["बस *shape* दिखेगी।", "हर एक के *तीन seconds।*", "कितने *पहचानोगे?*"], ["बस shape दिखेगी।", "हर एक के तीन seconds।", "कितने पहचानोगे?"]),
 ('cue', ["Number *one.*"], ["Number one."], ["नंबर *वन।*"], ["नंबर वन।"]),
 ('ans', ["*Brazil!*", "Almost *half*", "of South America."], ["Brazil!", "Almost half", "of South America."],
  ["*Brazil!*", "पूरे South America का", "करीब *आधा* हिस्सा।"], ["Brazil!", "पूरे South America का", "करीब आधा हिस्सा।"]),
 ('cue', ["Number *two.*"], ["Number two."], ["नंबर *टू।*"], ["नंबर टू।"]),
 ('ans', ["*France!*", "Thanks to its islands,", "*12 time zones.*", "A *world record.*"], ["France!", "Thanks to its islands,", "twelve time zones.", "A world record."],
  ["*France!*", "अपने islands की वजह से", "*12 time zones।*", "*World record!*"], ["France!", "अपने islands की वजह से", "twelve time zones।", "World record!"]),
 ('cue', ["Number *three.*"], ["Number three."], ["नंबर *थ्री।*"], ["नंबर थ्री।"]),
 ('ans', ["*Norway!*", "With every fjord and island,", "its coast runs over", "*100,000 km.*"], ["Norway!", "With every fjord and island,", "its coast runs over", "one hundred thousand kilometres."],
  ["*Norway!*", "हर fjord और island मिलाकर,", "इसका coast", "*100,000 km* से ज़्यादा है।"], ["Norway!", "हर fjord और island मिलाकर,", "इसका coast", "one hundred thousand kilometre से ज़्यादा है।"]),
 ('cue', ["Number *four.*"], ["Number four."], ["नंबर *फ़ोर।*"], ["नंबर फ़ोर।"]),
 ('ans', ["*South Africa!*", "See that *hole?*", "That's a whole other country:", "*Lesotho.*"], ["South Africa!", "See that hole?", "That's a whole other country:", "Lesotho."],
  ["*South Africa!*", "ये *छेद* देखा?", "ये पूरा एक अलग देश है:", "*Lesotho।*"], ["South Africa!", "ये छेद देखा?", "ये पूरा एक अलग देश है:", "Lesotho।"]),
 ('cue', ["*Halfway.*", "Number *five.*"], ["Halfway.", "Number five."], ["*आधे* हो गए।", "नंबर *फ़ाइव।*"], ["आधे हो गए।", "नंबर फ़ाइव।"]),
 ('ans', ["*Portugal!*", "Its border with Spain", "has barely moved", "since *1297.*"], ["Portugal!", "Its border with Spain", "has barely moved", "since twelve ninety-seven."],
  ["*Portugal!*", "Spain के साथ इसका border", "*1297* से", "लगभग बदला ही नहीं।"], ["Portugal!", "Spain के साथ इसका border", "twelve ninety-seven से", "लगभग बदला ही नहीं।"]),
 ('cue', ["Number *six.*"], ["Number six."], ["नंबर *सिक्स।*"], ["नंबर सिक्स।"]),
 ('ans', ["*Japan!*", "Not *four* islands...", "over *14,000.*"], ["Japan!", "Not four islands...", "over fourteen thousand."],
  ["*Japan!*", "चार islands नहीं...", "*14,000* से ज़्यादा!"], ["Japan!", "चार islands नहीं...", "fourteen thousand से ज़्यादा!"]),
 ('cue', ["Number *seven.*"], ["Number seven."], ["नंबर *सेवन।*"], ["नंबर सेवन।"]),
 ('ans', ["*Argentina!*", "Home of *Aconcagua,*", "the highest peak", "outside *Asia.*"], ["Argentina!", "Home of Aconcagua,", "the highest peak", "outside Asia."],
  ["*Argentina!*", "यहाँ है *Aconcagua,*", "*Asia* के बाहर", "सबसे ऊँची चोटी।"], ["Argentina!", "यहाँ है Aconcagua,", "Asia के बाहर", "सबसे ऊँची चोटी।"]),
 ('cue', ["*Last one!*", "Number *eight.*"], ["Last one!", "Number eight."], ["*आख़िरी!*", "नंबर *एट।*"], ["आख़िरी!", "नंबर एट।"]),
 ('ans', ["*Chile!*", "Over *4,000 km* long...", "but on average", "just *177 wide.*"], ["Chile!", "Over four thousand kilometres long...", "but on average", "just one hundred seventy-seven wide."],
  ["*Chile!*", "*4,000 km* से ज़्यादा लंबा...", "पर औसतन", "सिर्फ़ *177* चौड़ा।"], ["Chile!", "four thousand kilometre से ज़्यादा लंबा...", "पर औसतन", "सिर्फ़ one seventy-seven चौड़ा।"]),
 ('loop', ["Got all *eight?*", "You're a *geography pro.*", "Missed one?", "Try again, because..."], ["Got all eight?", "You're a geography pro.", "Missed one?", "Try again, because..."],
  ["आठों *सही?*", "आप *geography pro* हो।", "एक भी miss हुआ?", "फिर से देखो, क्योंकि..."], ["आठों सही?", "आप geography pro हो।", "एक भी miss हुआ?", "फिर से देखो, क्योंकि..."]),
]
en = {'lines': [{'who': 'Narrator', 'kind': k, 'chunks': a, 'tc': b, 'tts': ' '.join(b)} for k, a, b, c, d in L]}
hi = {'lines': [{'who': 'Narrator', 'kind': k, 'chunks': c, 'tc': d, 'tts': ' '.join(d), 'chunks_en': a} for k, a, b, c, d in L]}
for k, a, b, c, d in L: assert len(a) == len(b) == len(c) == len(d), a
json.dump(en, open('script.json', 'w'), ensure_ascii=False, indent=1); json.dump(hi, open('script_hi.json', 'w'), ensure_ascii=False, indent=1)
print('EN words', sum(len(l['tts'].split()) for l in en['lines']), 'HI words', sum(len(l['tts'].split()) for l in hi['lines']), 'lines', len(L))
DIR_EN = ("Narrate this as a high-energy, feel-good geography quiz for BHUGOL, a popular geography fun-facts YouTube channel: the viewer sees a country's shape and has three seconds to guess it. "
  "The Narrator is thrilled to be playing along: enthusiastic, upbeat, bright and very expressive, like an excited game-show host who can't wait to reveal the answer. Big smile in the voice the whole way. "
  "Announce each 'Number one.', 'Number two.' and so on as a bright, punchy game-show call, then stop. Shout every country name ('Brazil!', 'France!' ...) as a joyful reveal, then give its fact with genuine amazement, saying every number as if it surprises you too. "
  "Wide, lively pitch movement; rise with real curiosity on every question. 'Halfway.' and 'Last one!' are teasing and playful. "
  "The last line trails off unfinished on 'Try again, because...', voice staying up, so it loops straight back into the first line. "
  "Pace is quick and bouncy, about 170 words per minute, short crisp pauses; never slow, flat, calm, sleepy or documentary-serious. "
  "Accent: native General American English narrator, neutral American accent from the first word to the last. VOICE IDENTITY: always the same warm baritone host, same person and same energy level throughout. "
  "Pronounce 'Lesotho' as 'leh-SOO-too', 'Aconcagua' as 'ah-kon-KAH-gwah', 'Chile' as 'CHIH-lee'.")
DIR_HI = ("Narrate this as a high-energy, feel-good geography quiz for BHUGOL, a popular geography fun-facts YouTube channel, in natural spoken Hindi like a top Indian geography explainer channel: the viewer sees a country's shape and has three seconds to guess it. "
  "The Narrator is thrilled to be playing along: enthusiastic, upbeat, bright and very expressive, like an excited game-show host who can't wait to reveal the answer. Big smile in the voice the whole way. "
  "Announce each 'नंबर वन।', 'नंबर टू।' and so on as a bright, punchy game-show call, then stop. Shout every country name ('Brazil!', 'France!' ...) as a joyful reveal, then give its fact with genuine amazement. "
  "Numbers and English words (country names, islands, time zones, world record, fjord, coast, border, geography pro, miss) are spoken in English, naturally, the way Indian creators mix them. "
  "The last line trails off unfinished on 'फिर से देखो, क्योंकि...', voice staying up, so it loops straight back into the first line. "
  "Pace is quick and bouncy with short crisp pauses; never slow, flat, calm, sleepy or documentary-serious. VOICE IDENTITY: always the same warm baritone host, same person and same energy level throughout. "
  "Pronounce 'Lesotho' as 'leh-SOO-too', 'Aconcagua' as 'ah-kon-KAH-gwah', 'Chile' as 'चिली'.")
for lang, S, D in (('en', en, DIR_EN), ('hi', hi, DIR_HI)):
    job = {'id': f'quiz8-{lang}-g38', 'models': ['gemini-3.8-flash-tts'], 'items': [{'name': f'narration_{lang}', 'direction': D, 'speakers': {'Narrator': 'Sadaltager', 'Chars': 'Puck'}, 'lines': [['Narrator', l['tts']] for l in S['lines']]}]}
    json.dump(job, open(f'/home/claude/media-engine/jobs/tts/quiz8-{lang}-g38.json', 'w'), ensure_ascii=False, indent=1)
