# BHUGOL "We Drained the Sea Around India" — shot plan (exec'd by longform/drain/compose/make_drain.py)
# Times come from the narration alignment: st(n) = start of script line n, wt(n, word) = start of that word.
STOPS_T = []; END_STOPS = 0
E = lambda n: st(n + 1)                     # end of line n = start of the next line
LBL = lambda text, lon, lat, on=None, **k: dict(text=text, lon=lon, lat=lat, **({'on': on} if on else {}), **k)

# ---------------- chapter cards (Thar style) ----------------
CH = [(8, 'CHAPTER 1', 'The First Metres'), (14, 'CHAPTER 2', 'Stones Under the Sea'), (20, 'CHAPTER 3', 'The Ice Age Coast'),
      (33, 'CHAPTER 4', 'Off the Edge'), (46, 'CHAPTER 5', "India's Journey"), (62, 'CHAPTER 6', 'The Last Thing')]
for n, top, name in CH: beat(k='chap', at=st(n) + .05, until=st(n) + 2.3, top=top, txt=name)

# ---------------- HOOK ----------------
d3('h1', 0, E(1), 'india', cam=[[0, 79.5, 14.5, 78, 0, 6], [E(1), 79.2, 12.5, 64, 4, 18]], water=[[0, 0], [st(1) + 3.5, 0], [E(1), -2]],
   exag=60, comp=400, land_k=.25, foam=3, sat_gain=1.3, gmax=6500)
d3('h2', st(2), E(2), 'ramsetu', cam=[[st(2), 79.5, 9.13, 26, 98, 46], [E(2), 79.6, 9.115, 17, 106, 56]], water=[[st(2), -0.3], [wt(2, 'road') - .3, -3], [E(2), -3]],
   exag=250, comp=5, land_k=.12, foam=.35, sat_gain=1.45, gmax=6500)
d3('h3a', st(3), wt(3, 'Mumbai') - .2, 'south', cam=[[st(3), 79.5, 9.6, 28, 20, 40], [wt(3, 'Mumbai'), 79.4, 9.9, 24, 30, 46]], water=[[st(3), -3], [wt(3, 'Mumbai') - .4, -25]],
   exag=90, comp=40, land_k=.2, foam=1.5, sat_gain=1.3, gmax=6500)
d3('h3b', wt(3, 'Mumbai') - .2, E(3), 'west', cam=[[wt(3, 'Mumbai'), 71.4, 19.8, 40, 20, 30], [E(3), 71.0, 19.2, 34, 32, 40]], water=[[wt(3, 'Mumbai'), -25], [E(3) - 1, -120], [E(3), -120]],
   exag=40, comp=200, land_k=.2, foam=5, sat_gain=1.25, gmax=6500, labels=[LBL('MUMBAI', 72.88, 19.05, on=[wt(3, 'Mumbai'), E(3) - .3], dx=120)])
d3('h4', st(4), E(4), 'bengal', cam=[[st(4), 89.6, 19.6, 12, 10, 58], [E(4), 89.5, 20.4, 9, 20, 64]], water=[[st(4), -120], [wt(4, 'canyon'), -1200], [E(4), -1200]],
   exag=18, comp=0, land_k=.3, foam=20, sat_gain=1.2, gmax=6500)
d3('h5', st(5), E(5), 'ocean', cam=[[st(5), 84, 8, 50, 0, 30], [E(5), 78, -4, 82, 0, 10]], water=[[st(5), -1200], [E(5) - .8, -6500], [E(5), -6500]],
   exag=30, comp=0, land_k=.2, foam=60, sat_gain=1.25, gmax=6500)
d3('h6', st(6), E(6), 'ocean', cam=[[st(6), 78, -4, 82, 0, 10], [E(6), 79.5, 3.5, 66, 0, 18]], water=[[st(6), -6500], [E(6), -6500]],
   exag=30, comp=0, land_k=.2, foam=60, sat_gain=1.25, gmax=6500)
clip(st(7), wt(8, 'Dhanushkodi') + .6, 'C2lVSWBpvaU', ms=1.0)                 # the road to Dhanushkodi

# ---------------- 01 FIRST METRES ----------------
clip(wt(8, 'Dhanushkodi') + .6, E(8), 'C2lVSWBpvaU', ms=15.9)                  # the road ends in the waves (Arichal Munai)
photo(st(9), wt(9, 'sandbanks'), 'adams_bridge_aster.jpg', zoom=(1.0, 1.12))
d3('rs', wt(9, 'sandbanks'), E(13), 'ramsetu',
   cam=[[wt(9, 'sandbanks'), 79.58, 9.12, 40, 100, 20], [st(10), 79.56, 9.12, 30, 100, 38], [st(11), 79.52, 9.13, 24, 98, 46], [E(12), 79.6, 9.115, 15, 104, 58],
        [E(13) - 2, 79.62, 9.1, 30, 112, 40]],
   water=[[wt(9, 'sandbanks'), 0], [st(11) + .4, 0], [E(11) - .2, -3], [E(13), -3]],
   labels=[LBL('RAM SETU', 79.6, 9.125, on=[st(10) + .3, E(12)], rot=-4, rx=24), LBL('INDIA', 79.3, 9.28, on=[st(13), E(13) - .2]), LBL('SRI LANKA', 79.93, 8.98, on=[st(13), E(13) - .2])],
   exag=250, comp=5, land_k=.12, foam=.35, sat_gain=1.45, gmax=6500)

# ---------------- 02 STONES UNDER THE SEA ----------------
d3('mah', st(14), E(14), 'south', cam=[[st(14), 79.5, 9.8, 30, 10, 44], [E(14), 80.1, 12.2, 22, 0, 52]], water=[[st(14), -3], [E(14), -3]],
   labels=[LBL('MAHABALIPURAM', 80.19, 12.62, on=[wt(14, 'Mahabalipuram'), E(14)], rx=20)], exag=90, comp=40, land_k=.2, foam=1.5, sat_gain=1.3, gmax=6500)
photo(st(15), E(15), 'shore_temple_zwegers.jpg', zoom=(1.0, 1.08))
diag(st(16), E(16), 'diver')
photo(st(17), wt(17, 'exposed'), 'shore_temple_0.jpg', zoom=(1.08, 1.0))
clip(wt(17, 'exposed'), E(17), '5Qy7vrE91dE', ms=1.0)
d3('pins', st(18), E(19), 'india', cam=[[st(18), 77.5, 16.5, 62, 0, 8], [E(18), 77.5, 16.0, 60, 0, 10], [E(19), 79.4, 11.0, 36, 0, 22]],
   water=[[st(18), -3], [E(18), -9], [st(19) + 1, -9], [E(19), -25]],
   labels=[LBL('DWARKA', 68.97, 22.24, on=[wt(18, 'Dwarka') - .2, E(18) + 1]), LBL('MAHABALIPURAM', 80.19, 12.62, on=[st(18), E(18) + 1], dx=170),
           LBL('POOMPUHAR', 79.86, 11.14, on=[wt(18, 'Poompuhar') - .2, E(18) + 1], dx=140)],
   exag=60, comp=400, land_k=.25, foam=3, sat_gain=1.3, gmax=6500)

# ---------------- 03 THE ICE AGE COAST ----------------
DELHI = [[79.33, 9.95], [79.41, 9.97], [79.47, 9.92], [79.49, 9.84], [79.45, 9.76], [79.36, 9.74], [79.29, 9.79], [79.28, 9.88], [79.33, 9.95]]
d3('palk', st(20), E(22), 'south', cam=[[st(20), 79.6, 9.4, 26, 20, 46], [st(21), 79.45, 9.6, 20, 25, 50], [st(22), 79.5, 9.5, 26, 20, 44], [E(22), 79.5, 9.6, 30, 15, 40]],
   water=[[st(20), -25], [st(22) + .3, -25], [st(22) + 2.6, -110], [st(22) + 4.6, -8], [st(22) + 6.6, -113], [E(22), -25]],
   labels=[LBL('DELHI', 79.385, 9.86, on=[wt(21, 'Delhi') - .2, st(22)], fs=30)],
   lines=[dict(name='delhi', pts=DELHI, on=[wt(21, 'Delhi') - .3, st(22)], col='#FFFFFF', w=4)],
   exag=90, comp=40, land_k=.2, foam=1.5, sat_gain=1.3, gmax=6500)
d3('ice', st(23), E(24), 'india', cam=[[st(23), 79.4, 13.0, 50, 0, 14], [E(24), 76.5, 15.0, 66, 0, 10]], water=[[st(23), -25], [st(24) + 2, -120], [E(24), -120]],
   exag=60, comp=400, land_k=.25, foam=3, sat_gain=1.3, gmax=6500)
diag(st(25), E(25), 'iceglobe', p={'lon0': 100, 'lon1': -10})
clip(st(26), E(26), 'hPr4Z4TmCI4', ms=1.0)
clip(st(27), wt(27, 'drive') - .4, 'f2jqFJtbESI', ms=1.0)
d3('mumbai', wt(27, 'drive') - .4, E(27), 'west', cam=[[wt(27, 'drive'), 72.0, 18.6, 22, 300, 30], [E(27), 71.9, 18.5, 20, 296, 36]], water=[[wt(27, 'drive'), -120], [E(27), -120]],
   labels=[LBL('MUMBAI', 72.88, 19.05, dx=110), LBL('230 KM', 71.85, 18.55, on=[wt(27, 'drive'), E(27)], dy=-40)],
   lines=[dict(name='mum', pts=[[72.83, 18.94], [70.92, 17.89]], col='#FFFFFF', w=5, draw=[wt(27, 'drive'), wt(27, 'drive') + 1.2])],
   exag=40, comp=200, land_k=.2, foam=5, sat_gain=1.25, gmax=6500)
clip(st(28), wt(28, 'Kandam') + .9, 'CjwE2b57r2A', ms=1.0)
d3('kanya', wt(28, 'Kandam') + .9, E(28), 'south', cam=[[wt(28, 'Kandam'), 77.6, 7.4, 24, 0, 40], [E(28), 77.55, 7.6, 21, 4, 46]], water=[[wt(28, 'Kandam'), -120], [E(28), -120]],
   labels=[LBL('KANYAKUMARI', 77.54, 8.08, dy=-50)], exag=90, comp=40, land_k=.2, foam=1.5, sat_gain=1.3, gmax=6500)
diag(st(29), E(29), 'lemuria')
d3('kk', st(30), E(32), 'south', cam=[[st(30), 77.6, 7.7, 22, 0, 40], [E(30), 77.6, 7.8, 20, 0, 44], [st(31) + 1, 78.6, 8.8, 40, 20, 30], [E(32), 78.5, 9.5, 56, 10, 16]],
   water=[[st(30), -120], [E(32), -120]],
   labels=[LBL('72 KM', 77.75, 7.78, on=[wt(30, 'hundred') - .5, E(30)])],
   lines=[dict(name='kk', pts=[[77.54, 8.08], [77.54, 7.43]], on=[wt(30, 'hundred') - .6, E(30)], col='#FFFFFF', w=5, draw=[wt(30, 'hundred') - .6, wt(30, 'hundred') + .6])],
   exag=90, comp=40, land_k=.2, foam=1.5, sat_gain=1.3, gmax=6500)

# ---------------- 04 OFF THE EDGE ----------------
d3('edge', st(33), E(33), 'west', cam=[[st(33), 70.5, 17.5, 18, 60, 62], [E(33), 70.2, 17.4, 15, 70, 66]], water=[[st(33), -120], [E(33), -1000]],
   exag=40, comp=200, land_k=.2, foam=5, sat_gain=1.25, gmax=6500)
d3('swatch', st(34), E(35), 'bengal', cam=[[st(34), 89.5, 19.3, 13, 10, 60], [E(35), 89.55, 20.6, 8, 15, 66]], water=[[st(34), -1000], [st(34) + 3, -1200], [E(35), -1200]],
   labels=[LBL('SWATCH OF NO GROUND', 89.45, 20.4, on=[wt(34, 'Swatch') - .2, E(35)], rot=8, rx=30)], exag=18, comp=0, land_k=.3, foam=20, sat_gain=1.2, gmax=6500)
diag(st(36), E(36), 'qutub')
photo(st(37), wt(37, 'slide') - .3, 's2_sundarbans.jpg', zoom=(1.0, 1.1))
MUD = [[89.62, 21.75], [89.6, 21.3], [89.5, 20.8], [89.35, 20.3], [89.2, 19.7], [89.0, 19.0], [88.8, 18.2], [88.6, 17.2], [88.3, 15.8], [88.0, 14.0]]
d3('mud', wt(37, 'slide') - .3, E(38), 'bengal', cam=[[wt(37, 'slide'), 89.4, 19.6, 18, 0, 42], [E(38), 89.0, 18.4, 26, 0, 34]], water=[[wt(37, 'slide'), -1200], [E(38), -1200]],
   lines=[dict(name='mud', pts=MUD, col='#8B5A2B', w=12, draw=[wt(38, 'Mud'), wt(38, 'pours') + 1.5])],
   labels=[LBL('GANGA + BRAHMAPUTRA', 89.9, 21.9, on=[wt(38, 'Ganga') - .2, E(38)], fs=28)], exag=18, comp=0, land_k=.3, foam=20, sat_gain=1.2, gmax=6500)
d3('kg', st(39), E(39), 'bengal', cam=[[st(39), 83.2, 15.2, 16, 330, 50], [E(39), 82.9, 15.6, 13, 335, 56]], water=[[st(39), -1200], [E(39), -1200]],
   labels=[LBL('KRISHNA-GODAVARI', 82.6, 16.4, on=[wt(39, 'Godavari') - .4, E(39)], rx=20)], exag=18, comp=0, land_k=.3, foam=20, sat_gain=1.2, gmax=6500)
clip(st(40), E(41), 'hydrate_flame', ms=0, zoom=(1, 1.06))
d3('kg2', st(42), E(42), 'bengal', cam=[[st(42), 82.9, 15.6, 13, 335, 56], [E(42), 82.7, 15.9, 11, 340, 60]], water=[[st(42), -1200], [E(42), -1200]],
   exag=18, comp=0, land_k=.3, foam=20, sat_gain=1.2, gmax=6500)
photo(st(43), E(43), 's2_barren.jpg', zoom=(1.0, 1.15))
d3('barren', st(44), E(45), 'andaman', cam=[[st(44), 93.86, 12.20, 9, 0, 62], [E(45), 93.8, 12.22, 7, 330, 66]],
   water=[[st(44), -1200], [st(44) + 4.5, -2300], [E(45), -2300]], disc=dict(lon=93.86, lat=12.28, r_km=26, t_abs=[st(44) + 4.5, E(45)]),
   labels=[LBL('BARREN ISLAND', 93.86, 12.28, on=[st(44) + .3, E(45)], dy=-120), LBL("TODAY'S SEA LEVEL", 94.1, 12.36, on=[st(44) + 4.5, E(45)], fs=26)],
   exag=6, comp=0, land_k=1, foam=20, sat_gain=1.2, gmax=6500)

# ---------------- 05 INDIA'S JOURNEY ----------------
CL_R = [[72.5, 14], [72.7, 11], [73.0, 8], [73.2, 5], [73.0, 2], [72.5, -1], [72.2, -4], [72.0, -7]]
NE_R = [[88.2, 9], [88.6, 5], [89.0, 0], [89.5, -5], [89.8, -10], [90.0, -15], [90.0, -20], [89.5, -25], [89.0, -30]]
d3('ocean1', st(46), E(47), 'ocean', cam=[[st(46), 80, 2, 66, 0, 14], [E(47), 78, -6, 82, 0, 8]], water=[[st(46), -2300], [st(47) - .3, -4500], [E(47), -4500]],
   lines=[dict(name='cl', pts=CL_R, on=[st(47), E(47) + 1], draw=[st(47), st(47) + 1.6]), dict(name='ne', pts=NE_R, on=[st(47) + .4, E(47) + 1], draw=[st(47) + .4, st(47) + 2.2])],
   exag=30, comp=0, land_k=.2, foam=60, sat_gain=1.25, gmax=6500)
diag(st(48), E(50), 'drift', p={'from': 80, 'to': 33})
photo(st(51), E(51), 's2_atoll.jpg', zoom=(1.0, 1.12))
clip(st(52), E(52), 'D7Js28lDJP0', ms=1.0)
d3('ner', st(53), E(54), 'ocean', cam=[[st(53), 89.6, -6, 30, 180, 56], [E(53), 89.6, -14, 28, 180, 60], [E(54), 78, -6, 82, 0, 8]], water=[[st(53), -4500], [E(54), -4500]],
   labels=[LBL('NINETY EAST RIDGE', 91.5, -9, on=[wt(53, 'Ninety') - .2, E(53)], rot=-80, rx=20)],
   lines=[dict(name='ne', pts=NE_R, on=[st(53), E(54)]), dict(name='cl', pts=CL_R, on=[st(54), E(54)])],
   exag=30, comp=0, land_k=.2, foam=60, sat_gain=1.25, gmax=6500)
diag(st(55), E(55), 'drift', p={'from': 33, 'to': 0})
clip(st(56), wt(56, 'Remember') - .2, 'gqvN3xyQYS8', ms=0.5)
d3('fan', wt(56, 'Remember') - .2, E(56), 'ocean', cam=[[wt(56, 'Remember'), 89.0, 17.0, 30, 0, 30], [E(56), 88.5, 14.0, 38, 0, 22]], water=[[wt(56, 'Remember'), -4500], [E(56), -4500]],
   lines=[dict(name='mud', pts=MUD, col='#8B5A2B', w=12, draw=[wt(56, 'Ganga'), wt(56, 'canyon') + 1])], exag=30, comp=0, land_k=.2, foam=60, sat_gain=1.25, gmax=6500)
diag(st(57), E(57), 'mud')
FAN = [[89.6, 21.7], [89.4, 20.5], [89.0, 18.5], [88.4, 15.5], [87.8, 12.0], [87.3, 8.0], [87.0, 4.0], [86.8, 0.0], [86.6, -4.0]]
d3('fan2', st(58), E(58), 'ocean', cam=[[st(58), 88.0, 12, 44, 0, 14], [E(58), 87.0, 6, 58, 0, 10]], water=[[st(58), -4500], [E(58), -4500]],
   lines=[dict(name='fan', pts=FAN, col='#8B5A2B', w=12, draw=[st(58) + .3, E(58) - 1])], exag=30, comp=0, land_k=.2, foam=60, sat_gain=1.25, gmax=6500)
TRENCH = [[92.6, 15.2], [92.3, 13.0], [92.2, 11.0], [92.5, 8.5], [93.5, 6.5], [94.8, 4.6], [95.8, 3.0]]
d3('trench', st(59), wt(60, 'deadliest') - .4, 'ocean', cam=[[st(59), 93.4, 9.5, 18, 340, 52], [E(59), 93.2, 10.5, 16, 340, 56], [wt(60, 'deadliest'), 93.8, 8.0, 26, 0, 30]],
   water=[[st(59), -4500], [E(59), -4500], [st(60) + 2.5, 0], [wt(60, 'deadliest'), 0]],
   labels=[LBL('ANDAMAN ISLANDS', 92.75, 12.3, on=[wt(59, 'Andaman') - .3, E(59)], rx=20)],
   lines=[dict(name='trench', pts=TRENCH, col='#FFFFFF', w=5, on=[st(59) + .5, st(60) + 1.5], draw=[st(59) + .5, st(59) + 3]),
          dict(name='rupture', pts=[[95.9, 2.9], [95.0, 4.4], [93.8, 6.2], [92.8, 8.5], [92.4, 11.0], [92.6, 13.6]], col='#FF4A3D', w=10, on=[st(60) + 1.5, wt(60, 'deadliest')], draw=[wt(60, 'Sumatra'), wt(60, 'Andamans') + .4])],
   exag=30, comp=0, land_k=.2, foam=60, sat_gain=1.25, gmax=6500)
photo(wt(60, 'deadliest') - .4, E(60), 'tsunami_sumatra_navy.jpg', zoom=(1.0, 1.08))
d3('gone', st(61), E(63), 'ocean', cam=[[st(61), 79, 0, 76, 0, 10], [E(61), 78, -6, 82, 0, 8], [E(63), 80.5, 4.0, 46, 0, 20]],
   water=[[st(61), -4500], [E(61) - 1, -6500], [st(63) + .5, -6500], [E(63) - .3, 0], [E(63), 0]],
   exag=30, comp=0, land_k=.2, foam=60, sat_gain=1.25, gmax=6500)

# ---------------- 06 THE LAST THING ----------------
diag(st(64), E(65) - 1.2, 'geoglobe', p={'lon0': -40, 'lon1': -82})
diag(E(65) - 1.2, E(67), 'geoid', p={'flat0': .62, 'flat1': .80})
diag(st(68), E(71), 'wedge', p={'fr': {'india': [.3, .7], 'slab': [.55, .75], 'rise': [.78, .97]}})
d3('end', st(72), DUR - 1.2, 'ocean', cam=[[st(72), 80.5, 4.0, 46, 0, 20], [DUR - 1.2, 78, -6, 82, 0, 8]], water=[[st(72), 0], [DUR, 0]],
   lines=[dict(name='cl', pts=CL_R, on=[st(72) + .3, DUR], draw=[st(72) + .3, st(72) + 2]), dict(name='ne', pts=NE_R, on=[st(72) + .6, DUR], draw=[st(72) + .6, st(72) + 2.6])],
   exag=30, comp=0, land_k=.2, foam=60, sat_gain=1.25, gmax=6500, hud=False)
beat(k='sub', at=wt(74, 'subscribe') - .2, until=DUR - .4)

# ---------------- music: few long cues, change only on chapters ----------------
MUS = '/home/claude/music/ytal/'
_ms = [(None, 20, 'laniakea.mp3'), (20, 33, 'earth_appears.mp3'), (33, 46, 'pelagic.mp3'), (46, 62, 'monumental_journey.mp3'), (62, None, 'glimpsing_infinity.mp3')]
MUSIC_SECTIONS = [{'file': MUS + f, 'from': 0 if a is None else st(a) - .75, 'to': DUR if b is None else st(b), 'gain_db': -18} for a, b, f in _ms]
