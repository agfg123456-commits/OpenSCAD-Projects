COVER='M20,95 L120,62 L165,40 L300,22 L370,32 Q385,36 384,52 L378,200 Q375,222 352,224 L250,228 Q232,228 225,212 L190,150 L130,148 L35,160 Q20,161 20,145 Z'
FEAT='''<polygon class="th" points="35,108 125,85 132,122 40,138"/>
<ellipse class="th" cx="172" cy="82" rx="13" ry="8"/><ellipse class="th" cx="175" cy="118" rx="13" ry="8"/>
<circle class="th" cx="240" cy="62" r="16"/><polygon class="th" points="268,76 330,56 336,82"/>
<rect class="th" x="255" y="100" width="110" height="105" rx="3"/>'''
def tag(x,y,t,w=None):
    w=w or (14+8*len(t))
    return f'<g class="tg"><rect x="{x-w/2}" y="{y-9}" width="{w}" height="18"/><text class="ctr" x="{x}" y="{y}">{t}</text></g>'
def phone(x,y,rot=0):
    return f'<g transform="translate({x},{y}) rotate({rot})"><rect x="-8" y="-13" width="16" height="26" rx="3" class="ph"/><circle cx="0" cy="-8" r="2.5" class="phl"/></g>'
def scanner(inner,label):
    ticks=''.join(f'<line x1="{60+i*10}" y1="54" x2="{60+i*10}" y2="{60 if i%5 else 64}" class="dim"/>' for i in range(29))
    return f'''<svg viewBox="0 0 400 285" role="img" aria-label="{label}">
<rect class="th" x="30" y="30" width="340" height="210" rx="12"/><rect class="cov" x="50" y="50" width="300" height="170"/>
<rect x="60" y="52" width="280" height="14" class="rul"/>{ticks}
<g transform="translate(60,62) scale(.7)">{inner}</g>
<text class="sm ctr" x="200" y="262">{label}</text>{tag(330,22,'600 dpi',64)}</svg>'''

dots=[(30,100),(118,70),(165,48),(298,30),(366,40),(372,198),(350,214),(252,218),(226,204),(192,145),(130,141),(30,151),(150,64),(205,70),(248,100),(305,95)]
dotsvg=''.join(f'<circle cx="{x}" cy="{y}" r="10" class="yd"/><text class="dn ctr" x="{x}" y="{y}">{i+1}</text>' for i,(x,y) in enumerate(dots))

cards=[]
def card(n,title,svg,text):
    cards.append(f'<article class="card"><h3><span class="n">{n}</span>{title}</h3>{svg}<p>{text}</p></article>')

card(1,'Stickers on every corner',f'''<svg viewBox="0 0 400 250" role="img" aria-label="Cover seen from the front with 16 numbered stickers on the corners where the surface bends">
<path class="cov" d="{COVER}"/>{FEAT}{dotsvg}</svg>''',
'Small numbered stickers (or marker dots) wherever the surface bends or meets an edge. Same numbers all the way through.')

card(2,'Scan the front',scanner(f'<path class="cov2" d="{COVER}"/>'+''.join(f'<circle cx="{400-x}" cy="{y}" r="9" class="yd"/>' for x,y in dots),'Face down on the glass, stickers on'),
'600 dpi, colour. Leave a ruler on the glass beside it. Lid can stay open.')

back=f'<path class="cov2" d="{COVER}"/><path class="dsh" d="{COVER}" transform="translate(28,18) scale(.86)"/>'+''.join(f'<circle cx="{x}" cy="{y}" r="7" class="th"/>' for x,y in [(60,110),(350,60),(350,200),(240,205)])
card(3,'Scan the back',scanner(back,'Face up on the glass'),
'Same again, upside down. This one shows me the rim, screw posts and button seats.')

card(4,'No scanner? Phone from above',f'''<svg viewBox="0 0 400 250" role="img" aria-label="Phone held about one metre straight above the cover, ruler flat beside it">
<line class="tl" x1="20" y1="225" x2="380" y2="225"/>
<polygon class="cov" points="120,225 120,205 170,195 250,193 290,203 295,225"/>
<rect x="305" y="219" width="70" height="6" class="rul"/>
<g transform="translate(205,40) rotate(90)"><rect x="-10" y="-30" width="20" height="60" rx="4" class="ph"/></g>
<line class="dsh" x1="205" y1="55" x2="205" y2="190"/>
{tag(245,120,'≈ 1 m',54)}{tag(120,40,'zoom 2×',70)}
<text class="sm" x="305" y="245">ruler</text></svg>''',
'Straight down, far away and zoomed in so nothing looks stretched. Ruler flat on the table next to it.')

card(5,'Four side photos',f'''<svg viewBox="0 0 420 250" role="img" aria-label="Top view with four phone positions around the cover, and a side view showing the phone level with the cover and a ruler standing behind it">
<g transform="translate(40,60) scale(.45)"><path class="cov" d="{COVER}"/></g>
{phone(127,20,180)}{phone(127,205)}{phone(15,113,90)}{phone(240,113,-90)}
{tag(150,20,'1',20)}{tag(150,205,'3',20)}{tag(15,85,'4',20)}{tag(240,85,'2',20)}
<line class="tl" x1="275" y1="200" x2="410" y2="200"/>
<polygon class="cov" points="330,200 330,184 360,178 390,182 392,200"/>
<rect x="398" y="120" width="8" height="80" class="rul"/>
{phone(285,188,90)}<line class="dsh" x1="297" y1="188" x2="328" y2="188"/>
<text class="sm" x="275" y="225">phone level with the part</text></svg>''',
'Around the cover, phone at table height, about 1 m back and zoomed in. Ruler standing up behind it.')

card(6,'Height of each sticker',f'''<svg viewBox="0 0 400 260" role="img" aria-label="A flat bar across two equal boxes over the cover; the caliper sits on the bar and its depth rod reaches down to a sticker">
<line class="tl" x1="10" y1="230" x2="390" y2="230"/>
<rect class="cov" x="20" y="125" width="40" height="105"/><rect class="cov" x="340" y="125" width="40" height="105"/>
<rect x="15" y="115" width="370" height="10" class="bar"/>
<polygon class="cov" points="90,230 90,190 150,175 260,170 310,185 320,230"/>
<circle cx="211" cy="171" r="6" class="yd"/>
<rect x="204" y="20" width="14" height="95" class="cal"/><rect x="196" y="55" width="30" height="26" class="cal"/>
<rect x="200" y="60" width="22" height="10" class="scr"/>
<line x1="211" y1="115" x2="211" y2="165" class="rod"/>
<line class="dim" x1="226" y1="65" x2="262" y2="50"/>{tag(300,50,'reading',70)}
<text class="sm" x="20" y="252">two equal boxes or books</text><text class="sm" x="232" y="108">flat bar</text></svg>''',
'Caliper resting on the bar, rod down onto the sticker. Write the reading next to its number. Do one reading down to the bare table too; I work out the heights.')

card(7,'Wall thickness',f'''<svg viewBox="0 0 400 240" role="img" aria-label="Cross-section of the cover skin and side wall, with calipers pinching the top skin at the window edge (W1) and the side wall (W2)">
<polygon class="cov" points="40,90 300,90 300,104 56,104 56,220 40,220"/>
<polygon class="cal" points="268,40 312,40 302,88 278,88"/><polygon class="cal" points="268,156 312,156 302,106 278,106"/>
{tag(345,97,'W1',34)}<line class="dim" x1="312" y1="97" x2="328" y2="97"/>
<line class="dim" x1="40" y1="180" x2="56" y2="180"/><line class="ext" x1="40" y1="180" x2="20" y2="180"/><line class="ext" x1="56" y1="180" x2="80" y2="180"/>
{tag(100,180,'W2',34)}
<text class="sm" x="150" y="80">top skin</text><text class="sm" x="230" y="135">window edge</text><text class="sm" x="66" y="215">side wall</text></svg>''',
'Pinch the top skin through any window, and the side wall at the edge.')

card(8,'The rim that meets the housing',f'''<svg viewBox="0 0 420 250" role="img" aria-label="Three rim types: tongue, groove and flat, with width R1, height R2 and inset R3">
<rect class="cov" x="50" y="30" width="26" height="150"/><rect class="ln" x="58" y="180" width="11" height="28"/>
{tag(63,228,'R1',34)}<line class="dim" x1="78" y1="180" x2="78" y2="208"/>{tag(100,194,'R2',34)}
<line class="dim" x1="50" y1="170" x2="58" y2="170"/>{tag(30,160,'R3',34)}
<polygon class="cov" points="190,30 230,30 230,208 216,208 216,186 204,186 204,208 190,208"/>
<rect class="ln" x="204" y="186" width="12" height="22"/>
{tag(210,228,'R1',34)}{tag(258,196,'R2',34)}<line class="dim" x1="232" y1="186" x2="232" y2="208"/>
<rect class="cov" x="330" y="30" width="26" height="178"/><line class="dim" x1="330" y1="218" x2="356" y2="218"/>{tag(343,236,'R1',34)}
<text class="sm ctr" x="63" y="18">Tongue</text><text class="sm ctr" x="210" y="18">Groove</text><text class="sm ctr" x="343" y="18">Flat</text>
<text class="sm" x="80" y="60">← outside</text></svg>''',
'Pick the one that looks like yours. The yellow part is what to measure.')

card(9,'Screw posts and screws',f'''<svg viewBox="0 0 400 240" role="img" aria-label="Screw post hanging from the top skin: outer diameter S1, hole S2, gap to the rim S3; screw length S4 and thread diameter S5">
<rect class="cov" x="30" y="30" width="230" height="12"/><rect class="cov" x="30" y="42" width="12" height="168"/>
<rect class="cov" x="120" y="42" width="50" height="128"/><rect class="hole" x="138" y="80" width="14" height="90"/>
<line class="ext" x1="42" y1="210" x2="200" y2="210"/><line class="ext" x1="170" y1="170" x2="200" y2="170"/>
<line class="dim" x1="192" y1="170" x2="192" y2="210"/>{tag(220,190,'S3',34)}
<line class="dim" x1="120" y1="186" x2="170" y2="186"/>{tag(145,200,'S1',34)}
<line class="dim" x1="138" y1="120" x2="152" y2="120"/><line class="dim" x1="152" y1="120" x2="190" y2="100"/>{tag(210,98,'S2',34)}
<rect class="scrw" x="295" y="40" width="34" height="10" rx="3"/><rect class="scrw" x="305" y="50" width="14" height="130"/>
<line class="dim" x1="345" y1="40" x2="345" y2="180"/>{tag(368,110,'S4',34)}
<line class="dim" x1="305" y1="195" x2="319" y2="195"/>{tag(312,213,'S5',34)}
<text class="sm" x="30" y="232">rim (bottom edge)</text></svg>''',
'One post is enough, they are usually all the same. The back scan gives me where they are.')

card(10,'Rubber buttons',f'''<svg viewBox="0 0 400 240" role="img" aria-label="Side view of a rubber button: flange diameter B1, flange thickness B2, total height B3, top diameter B4">
<rect class="rub" x="150" y="80" width="100" height="70" rx="14"/><rect class="rub" x="110" y="150" width="180" height="15"/><rect class="rub" x="185" y="165" width="30" height="25"/>
<line class="dim" x1="150" y1="65" x2="250" y2="65"/>{tag(200,50,'B4',34)}
<line class="dim" x1="110" y1="205" x2="290" y2="205"/>{tag(200,222,'B1',34)}
<line class="dim" x1="305" y1="150" x2="305" y2="165"/>{tag(328,157,'B2',34)}
<line class="dim" x1="355" y1="80" x2="355" y2="190"/>{tag(378,135,'B3',34)}</svg>''',
'Only if one pops out easily. If not, skip it, the scans will do.')

card(11,'LCD window',f'''<svg viewBox="0 0 400 220" role="img" aria-label="Cross-section of the LCD window: opening width L1, bevel depth L3, clear lens thickness L4">
<polygon class="cov" points="20,40 100,40 140,80 140,92 20,92"/><polygon class="cov" points="380,40 300,40 260,80 260,92 380,92"/>
<rect class="clr" x="128" y="92" width="144" height="9"/><rect class="dsh" x="140" y="120" width="120" height="40"/>
<text class="sm ctr" x="200" y="145">LCD</text>
<line class="ext" x1="140" y1="80" x2="140" y2="20"/><line class="ext" x1="260" y1="80" x2="260" y2="20"/><line class="dim" x1="140" y1="26" x2="260" y2="26"/>{tag(200,26,'L1',34)}
<line class="dim" x1="118" y1="40" x2="118" y2="80"/>{tag(92,62,'L3',34)}
<line class="dim" x1="272" y1="97" x2="320" y2="130"/>{tag(340,135,'L4',34)}</svg>''',
'L2 is the opening height (the other way). L4 only if the clear lens comes out.')

card(12,'Bottom half of the Chinese cluster',f'''<svg viewBox="0 0 400 240" role="img" aria-label="Bottom half of the Chinese cluster photographed straight down, plus a close-up of its rim">
<g transform="translate(20,10) scale(.8)"><path class="cov" d="{COVER}"/><path class="dsh" d="{COVER}" transform="translate(22,14) scale(.88)"/></g>
{phone(330,40,180)}<line class="dsh" x1="330" y1="56" x2="260" y2="110"/>
{tag(330,82,'straight down',100)}{tag(120,215,'+ rim close-up',110)}</svg>''',
'It stands in for the OEM housing: same rim. Photo from above, then a close-up of the rim edge.')

card(13,'Broken OEM pieces',scanner(''.join(f'<polygon class="cov2" points="{p}"/>' for p in ['20,100 120,60 150,140 40,160','170,40 300,25 320,110 200,120','210,140 360,120 370,210 240,220'])+'<polygon class="th" points="35,108 120,85 125,118 40,135"/>','Face down, any pieces you have'),
'If you still have them. They show me the real icon spacing and shapes.')

cardhtml='\n'.join(cards)

# header exploded picture
def T(x,y): return (80+1.5*x,40+1.5*y)
ribs=''.join(f'<line class="rib" x1="{x}" y1="{t}" x2="{x}" y2="{b}"/>' for x,t,b in [(157,195.7,244),(180,189.9,240),(203,184,236),(226,178.1,232),(249,172.2,228)])
hdr=f'''<svg viewBox="0 0 900 420" role="img" aria-label="What gets made: a printed cover with the light divider built in, plus four acrylic pieces A six-icon lens, B logo, C key and D clear LCD window">
<g transform="translate(80,40) scale(1.5)"><path class="cov" d="{COVER}"/>
<polygon class="pk" points="35,108 125,85 132,122 40,138"/>
<ellipse class="th" cx="172" cy="82" rx="13" ry="8"/><ellipse class="th" cx="175" cy="118" rx="13" ry="8"/>
<circle class="pk" cx="240" cy="62" r="16"/><polygon class="pk" points="268,76 330,56 336,82"/>
<rect class="pk" x="255" y="100" width="110" height="105" rx="3"/></g>
{ribs}
{tag(200,169,'A',22)}{tag(440,133,'B',22)}{tag(548,148,'C',22)}{tag(545,268,'D',22)}
<polygon class="lz" points="700,82 770,66 775,100 703,110"/>{tag(690,62,'A',22)}<text class="lb" x="795" y="92">6-icon lens</text>
<circle class="lz" cx="738" cy="165" r="24"/>{tag(705,142,'B',22)}<text class="lb" x="795" y="170">Logo</text>
<polygon class="lz" points="705,240 770,218 776,250"/>{tag(695,222,'C',22)}<text class="lb" x="795" y="240">Key</text>
<rect class="clr" x="705" y="290" width="70" height="56" rx="3"/>{tag(695,284,'D',22)}<text class="lb" x="795" y="315">LCD window</text><text class="sm" x="795" y="335">clear</text>
<text class="lb" x="110" y="405">Printed cover, light divider built in</text></svg>'''

html=open(__import__('os').path.join(__import__('os').path.dirname(__file__),'guide_template.html')).read()
html=html.replace('%%HDR%%',hdr).replace('%%CARDS%%',cardhtml)
open(__import__('os').path.join(__import__('os').path.dirname(__file__),'..','measurement-guide.html'),'w').write(html)
print('ok',len(html))
