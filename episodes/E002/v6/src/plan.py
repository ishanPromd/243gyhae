"""Writes and checks every timeline of The Stare. 24 fps, frames 0-479, 48 kHz (2000 samples per frame)."""
import csv,os,sys
O=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..');N=480
def w(n,h,rows):
    with open(f'{O}/{n}.csv','w',newline='') as f:c=csv.writer(f);c.writerow(h.split(','));c.writerows(rows)
t=lambda f:f'{f/24:.3f}'
# start,end(inclusive),shot,panel,panel frame,framing,action,sound
SB=[
(0,21,'S01','01a',0,'Extreme close-up','Goose beak at the sandwich. Lead frozen mid-bite, eyes wide, pupils on the sandwich.','Street bed, one low thud'),
(22,47,'S01','01b',26,'Same, locked','Only his pupils move, slowly, until they reach the goose. Nothing else moves.','Tiny eye squeak; bed'),
(48,71,'S02','02',54,'Wide, locked','Snap to wide. He lowers the sandwich. Goose keeps staring. Hat man far left, among other grey people waiting.','Whoosh, paper crinkle'),
(72,91,'S03','03',84,'Same wide','Sandwich slides right, left, fake stop. The goose head copies it 2 frames late and stops dead.','Whooshes, beak ticks'),
(92,107,'S03','03b',100,'Same wide','He whirls the sandwich in circles. The neck folds into a zigzag. Both stop on the same frame.','Fast whooshes, stretch, stop tick'),
(108,143,'S04','04',126,'Same wide','Sandwich up on tiptoe. The neck rises, pauses, rises past his hand. Goose looks over him.','Stretch rises in two steps, creak'),
(144,179,'S05','05',164,'Same wide','Sandwich behind his back. The neck goes round behind him and comes out the other side.','Long stretch, tiny pop'),
(180,209,'S06','06',198,'Same wide','He throws a crumb far away. It lands by the hat man. The goose does not look.','Flick, tick on landing, silence'),
(210,227,'S07','07a',218,'Close-up','Confrontation. His eyes narrow.','Bed fades out; heartbeat'),
(228,241,'S07','07b',234,'Close-up','Goose eye. No reaction at all.','Heartbeat'),
(242,255,'S07','07c',250,'Extreme close-up','His eyes tremble. A sweat drop forms.','Heartbeat, closer'),
(256,267,'S07','07d',262,'Extreme close-up','Goose, closer still. Still nothing.','Heartbeat'),
(268,279,'S07','07e',274,'Close-up','The sandwich shakes in his hand.','Heartbeat, paper rattle'),
(280,299,'S07','07f',288,'Split screen','Both faces. The drop falls at f285. Then everything stops.','Last beat f282; silence from f286'),
(300,329,'S08','08',316,'Wide, back in daylight','He shuts his eyes and holds out the sandwich. A long, still wait.','Silence; one paper crinkle; far bus'),
(330,383,'S09','09',378,'Wide','Bus pulls in, grey passengers inside. The goose walks past him to the door. Eyes still shut.','Engine, brakes, air, door, webbed steps'),
(384,411,'S10','10',402,'Medium on the bus door','Goose climbs two steps like any passenger. In the window: a faint reflection of the theft.','Two hops, door hiss'),
(412,433,'S11','11',426,'Medium close','He opens one eye, then the other. The hand is empty.','Eye blips, then nothing'),
(434,449,'S12','12',442,'Medium','He glares at the goose in the bus window. The goose looks ahead.','Low growl; engine idle; first chew'),
(450,467,'S13','13a',458,'Pull back and pan left','The hat man is right behind him. The moustache is chewing.','Chew, chew'),
(468,479,'S13','13b',474,'Locked','A crumb falls. The pupils slide to the hat man and arrive. Cut on f479.','Tiny crumb tick; cut to silence')]
w('storyboard','start,end,start_s,frames,shot,panel_image,panel_frame,framing,action,sound',[(a,b,t(a),b-a+1,s,f'storyboard/{p}.png',pf,fr,ac,so) for a,b,s,p,pf,fr,ac,so in SB])
MV=[ # track,start,end,motion,drawing rate,easing,detail
('lead',0,21,'freeze','hold; line wobble every 2 f','none','mouth open around the sandwich, no blink'),
('lead',22,33,'pupils slide to goose','ones','slow in, hard stop','6.7 px in head units; body frozen'),
('lead',34,47,'freeze','hold; wobble every 2 f','none','stare holds 14 f'),
('lead',48,59,'lowers sandwich','twos','ease out','mouth closes f50; arm leads, head follows 2 f'),
('lead',60,71,'suspicious look','hold','none','one lid drops 2 px at f64'),
('lead',72,77,'sandwich to the right','ones','fast in, 2 f settle','body leans .12'),
('lead',78,81,'stop','hold','none',''),
('lead',82,86,'sandwich to the left','ones','fast in',''),
('lead',87,91,'fake start, stop','ones','snap','6 px twitch, then dead still'),
('lead',92,103,'three fast circles','ones','constant spin','4 f per circle'),
('lead',104,107,'dead stop','hold','none','arm overshoots 3 px, back in 2 f'),
('lead',108,115,'sandwich overhead, tiptoe','ones','anticipation down 2 f, then up','heels lift 5 px'),
('lead',116,143,'strains upward','twos','slow tremble','+/-1 px; pupils track the goose head up'),
('lead',144,151,'hides sandwich behind back','twos','ease out','heels down on f146'),
('lead',152,165,'looks at empty side, relaxes','hold','none','thinks he won'),
('lead',166,179,'pupils jump to other side','ones','snap at f166','finds the goose head there'),
('lead',180,187,'pinches crumb, winds up','twos','slow in',''),
('lead',188,191,'throws','ones','fast','release f190'),
('lead',192,209,'waits, pupils flick crumb > goose','hold','none','flick at f203'),
('lead',210,241,'stares','hold; wobble every 2 f','none','lids narrow f212-216'),
('lead',242,267,'eyes tremble','ones','none','+/-0.6 px; sweat grows f244-252'),
('lead',268,279,'hand shakes','ones','none','+/-1.2 px, 3 f cycle'),
('lead',280,285,'drop slides and falls','ones','gravity','drop leaves the face f285'),
('lead',286,299,'total stillness','single drawing','none','even the line wobble stops'),
('lead',300,309,'shuts eyes, holds sandwich out','twos','slow out','head turns away 8 degrees'),
('lead',310,411,'waits, eyes shut, arm out','hold; wobble every 2 f','none','arm rises 1 px at f402 when the weight goes (off screen)'),
('lead',412,417,'still, eyes shut','hold','none','hand already empty'),
('lead',418,425,'left eye opens, then right','ones','snap','f418 and f422'),
('lead',426,433,'looks at empty hand','hold','none','fingers close and open once f428-431'),
('lead',434,437,'turns to the bus','ones','fast in, 2 f settle','body flips through one blurred drawing f435'),
('lead',438,467,'glares','hold; wobble every 2 f','none','teeth grit f440'),
('lead',468,479,'face drops, pupils slide back','ones','slow in, arrive f478','head never turns'),
('goose',0,71,'stares past him at the road','single drawing','none','never blinks in the whole film'),
('goose',72,91,'head slides right, left, stops','ones','copies lead 2 f late','feet planted at x139 y410'),
('goose',92,107,'neck whips into a zigzag, stops','ones','2 f late, stops with him on f104','head level stays flat'),
('goose',108,143,'neck stretches up in two steps','ones','rise f110-116, hold, rise f124-132','head bob 2 px on each stop'),
('goose',144,179,'neck travels round behind him','ones','constant, f152-165','head pops out on f166'),
('goose',180,183,'neck snaps back to normal','ones','elastic, 1 overshoot','3 px overshoot'),
('goose',184,299,'stares','single drawing','none','pupil never moves'),
('goose',300,345,'stares','single drawing','none',''),
('goose',346,377,'walks past him to the bus','twos on a 12 f cycle','constant 3.9 px per frame','foot contacts f346 352 358 364 370 376'),
('goose',378,385,'pauses for the step','hold','none','one flat look at the door'),
('goose',386,401,'two hops up','ones','ballistic','land f390 and f398'),
('goose',402,433,'inside, walks to seat','not visible','none',''),
('goose',434,479,'sits at the window','single drawing','none','looks forward, not at him'),
]
HM=[ # hat man: shot,start,end,x,y,visible movement,cover
('S01',0,47,44,336,'not in frame','close-up'),('S02',48,71,44,336,'none','standing still from first sight'),('S03',72,107,47,348,'none','moved under the cut at f72'),('S04',108,143,52,358,'none','moved under the cut at f108'),
('S05',144,179,60,370,'none','moved under the cut at f144'),('S06',180,209,70,380,'hat tips 3 degrees toward the crumb f200-206','the only tell; the eye is on the goose'),('S07',210,299,78,384,'not in frame','90 frames of close-ups'),
('S08',300,329,84,388,'none','stands behind the goose'),('S09',330,383,100,392,'none','eye follows bus and goose'),('S10',384,411,126,396,'step f386-395, reach f396-401, takes sandwich f402, arm back f403-408','seen only as a window reflection'),
('S11',412,433,126,396,'not in frame','framed out on the left'),('S12',434,449,126,397,'not in frame; chewing heard from f444','framed out on the left'),('S13',450,479,127,398,'moustache chews, contacts f452 458 464 470 476','revealed')]
for s,a,b,x,y,m,cv in HM:MV.append(('hat man',a,b,m,'ones' if 'chews' in m or 'step' in m or 'tips' in m else 'single drawing','ease' if m!='none' else 'none',f'x{x} y{y}; {cv}'))
for k,a,b,m,r,d in[
('grey person with bag',0,209,'stand and wait','single drawing','far away behind the kerb; no faces'),('grey person with bag',210,299,'not in frame','not visible','close-ups'),('grey person with bag',300,479,'stand and wait','single drawing','x160, by the bus stop sign; visible again in S13, still not reacting; out of frame in S10-S12'),
('grey man on bench',0,95,'sits','single drawing',''),('grey man on bench',96,103,'head tips down, bored','twos','smallest possible life; never looks at the lead'),('grey man on bench',104,329,'sits','single drawing',''),('grey man on bench',330,479,'hidden behind the bus','not visible',''),
('grey man in shelter',0,329,'stands and waits','single drawing',''),('grey man in shelter',330,479,'hidden behind the bus','not visible',''),
('grey bus passengers',0,331,'not in frame','not visible',''),('grey bus passengers',332,479,'sit, shake with the bus','ones','0.4 px with the engine; lean forward 2 px at the stop f354-358')]:MV.append((k,a,b,m,r,'none' if 'tips' not in m else 'ease',d))
w('movement_timeline','character,start,end,start_s,motion,drawing_rate,easing,detail',[(k,a,b,t(a),m,r,e,d) for k,a,b,m,r,e,d in MV])
EX=[('lead',0,21,'shocked','pupils on sandwich','mouth full open'),('lead',22,47,'shocked','pupils on goose','mouth full open'),('lead',48,71,'suspicious','goose','tight'),('lead',72,91,'suspicious','goose','tight'),('lead',92,107,'angry','goose','tight'),
('lead',108,143,'scared','goose, upward','tight, sweat'),('lead',144,165,'hopeful, lids relax','left','small smile'),('lead',166,179,'shocked','right','tight'),('lead',180,209,'suspicious','goose, flick to crumb','tight'),('lead',210,241,'suspicious','goose','tight'),
('lead',242,299,'scared, pupils shrink .85 to .7','goose','none'),('lead',300,417,'eyes shut, wincing','shut','wavy'),('lead',418,433,'shocked','empty hand','small o'),('lead',434,467,'angry','goose in window','teeth'),('lead',468,479,'blank dread','slides back to hat man','flat'),
('goose',0,479,'completely serious','road, always past him','closed'),('hat man',0,449,'none, eyes hidden','hidden','moustache still'),('hat man',450,479,'none, eyes hidden','hidden','moustache chewing')]
w('expression_timeline','character,start,end,start_s,expression,pupils,mouth',[(k,a,b,t(a),*r) for k,a,b,*r in EX])
CAM=[(0,47,4.7,184,347,'locked','hook'),(48,209,1.25,166,335,'locked for all of S02-S06','same frame lets the gags and the hat man be compared on replay'),(210,227,6.2,211,329,'locked','eyes'),(228,241,8,162,355,'locked','eye'),(242,255,8.6,211,328,'push 8.4 to 8.8','closer'),(256,267,12.5,162,354,'locked','closest'),(268,279,6.2,197,362,'locked','shaking hand'),(280,299,9,0,0,'split screen, no move','both faces'),
(300,329,1.1,180,335,'locked','relief of space'),(330,383,1,196,320,'locked','room for the bus'),(384,411,2.1,276,255,'locked','door and reflection'),(412,433,2.9,209,345,'locked','hides the hat man on the left'),(434,449,2,272,295,'locked','goose in window'),(450,457,2.35,172,325,'pan left and settle over 8 f, ease out','reveal'),(458,479,2.35,172,325,'locked','final')]
w('camera_plan','start,end,start_s,zoom,centre_x,centre_y,move,purpose',[(a,b,t(a),*r) for a,b,*r in CAM])
ENV=[('paper',0,227,'#EFEFD8',''),('paper',228,241,'#DADAC6','world empties; one step darker per cut'),('paper',242,255,'#B9B9A9',''),('paper',256,267,'#8E8F88',''),('paper',268,279,'#5E6064',''),('paper',280,299,'#1D2440','darkest'),('paper',300,479,'#EFEFD8','snaps back to daylight'),
('scenery',48,209,'grass marks redraw every 12 f','bus stop, shelter, water tower'),('scenery',300,383,'grass marks redraw every 12 f','grass leans with the bus draught f348-356'),
('bus',332,354,'enters right, front x 380 to 238','ease out; stops f354'),('bus',354,360,'nose dips 2 px and settles','brakes'),('bus',358,364,'door leaves fold open','air door'),('bus',365,405,'stands, body shakes 0.4 px every 2 f','idle'),('bus',406,411,'door closes','after the goose is in'),('bus',412,479,'stands, idles','does not leave before the cut'),
('sandwich',0,401,'in the hand of the lead','whole; paper wrapper'),('sandwich',402,479,'with the hat man','one bite missing from f450')]
w('environment_timeline','element,start,end,start_s,change,note',[(k,a,b,t(a),*r) for k,a,b,*r in ENV])
VX=[(26,33,'none on purpose','the eye move must be the only event'),(72,103,'2-3 thin motion arcs behind the sandwich','drawn lines, 2 f life'),(104,105,'two stop ticks beside the head','2 f'),(110,132,'neck outline thins 15% at full stretch','squash and stretch, volume kept'),(190,198,'crumb arc, one thin line','fades in 4 f'),(198,201,'two landing ticks','4 f'),(242,285,'sweat drop grows, slides, falls','gravity'),(268,279,'three shake marks round the sandwich','redraw every 2 f'),(280,299,'white diagonal split line','cut in on one frame'),(350,358,'three speed lines behind the bus','stop with it'),(358,361,'two small air puffs at the door','thin outlines'),(396,408,'theft reflection in bus window','flat pale shapes, 35% contrast'),(418,423,'two eye-pop ticks','2 f each'),(466,476,'crumb falls from moustache','bounces once on the coat')]
w('vfx_timeline','start,end,start_s,effect,rule',[(a,b,t(a),*r) for a,b,*r in VX])
LV=[(0,21,3,2,'instant hook'),(22,47,3,3,'eye move'),(48,71,2,2,'reset'),(72,91,3,3,'copying'),(92,107,4,4,'circles'),(108,143,4,4,'neck up'),(144,179,4,5,'neck round'),(180,209,2,3,'crumb ignored'),(210,241,3,2,'stare'),(242,279,4,3,'pressure'),(280,285,5,3,'peak'),(286,329,0,2,'silence'),(330,383,2,4,'bus, goose leaves'),(384,411,2,4,'passenger'),(412,433,1,3,'empty hand'),(434,449,3,3,'wrong suspect'),(450,467,3,5,'reveal'),(468,479,2,5,'crumb and eyes')]
w('intensity','start,end,start_s,tension_0_5,comedy_0_5,reason',[(a,b,t(a),*r) for a,b,*r in LV])
MX='https://mixkit.co/free-sound-effects/';L='Mixkit Sound Effects Free License'
AS=[('A01','Sub urban ambience and birds','1:02','traffic','bed: bus stop, distant traffic, birds','Urban park and traffic (1:49)'),('A02','Breeze through the trees','0:14','wind','light wind layer','Wind in the forest (0:25)'),('A03','Little bird calling chirp','0:01','birds','one far bird in S08 silence tail','Melodic songbird chirp (0:01)'),
('A04','Paper quick movement','','paper','wrapper: quick grabs','Quick paper crumple sound'),('A05','Paper crumble','','paper','wrapper: slow squeeze and rattle','Paper slide'),('A06','Fast whoosh transition','0:01','whoosh','sandwich moves','Arrow whoosh (0:01)'),('A07','Air woosh','0:02','whoosh','overhead and turn','Swirling whoosh (0:02)'),
('A08','Human single heart beat','0:01','heartbeat','heartbeat, placed beat by beat','Slow heartbeat (0:45)'),('F01','bus coach ext pull up brake air release idle.wav','0:48','kyles/sounds/454420','engine, pull-in, brakes, air release, idle','Mixkit Old bus arrival (0:13); Freesound 706273 Bus Stopping with squeaky brakes.wav (0:13)'),('A10','Hydraulic bus door','0:01','bus','air door open and close','Train door open (0:02)'),
('A11','Human eating tasty food with mouth open','0:06','eating','soft chews, low-passed','Human eating dry cereal (0:12)'),('A12','Hard pop click','0:01','cartoon','small accents','Silly pop cluster (0:01)'),('A13','Heavy grass step','0:01','footsteps','cloth and shoe shift','Grass step (0:01)'),
('F02','231120 Rubber stretching tugging creaking (title cut in listing)','1:28','TRP/sounds/717913','neck stretch, pitched to follow the neck','Freesound 731645 Rubber Stretch sound effect (0:14); 392059 RUBBER SFX & FOLEY (1:11)'),('X02','Webbed foot slap','','','short wet pat, noise burst 500-2500 Hz plus soft thump','no good free match found; made in code'),('X03','Tick and eye squeak','','','stop ticks, eye blips, crumb tick','made in code'),('X04','Growl','','','low short grunt for the glare','made in code'),('X05','Low thud','','','soft opening accent','made in code')]
w('sound_assets','id,exact_title,duration_listed,source_page,license,use,alternative,date_checked,status',[(i,n,d,('https://freesound.org/people/'+p+'/') if i[0]=='F' else (MX+p+'/') if p else 'local synthesis','Creative Commons 0 (from site search filter; confirm on sound page)' if i[0]=='F' else L if p else 'own work',u,alt,'2026-12-30','title seen in site listing; NOT downloaded, NOT listened to' if p else 'not made yet') for i,n,d,p,u,alt in AS])
Q=[(0,'X05',-14,0,'first frame','one soft accent'),(0,'A01',-30,0,'street','bed on f0'),(0,'A02',-36,0,'grass','wind layer'),(22,'X03',-26,10,'pupils start','quiet squeak f22-33'),(48,'A06',-18,0,'cut to wide',''),(50,'A04',-20,15,'sandwich lowered','wrapper'),
(72,'A06',-16,20,'sandwich right',''),(74,'F02',-22,-15,'neck follows','2 f late'),(78,'X03',-20,-10,'both stop','tick'),(82,'A06',-16,-5,'sandwich left',''),(84,'F02',-21,-20,'neck follows',''),(87,'A04',-22,10,'fake start',''),(89,'X03',-19,-15,'goose stops','tick'),
(92,'A06',-16,5,'circle 1','pitch +0'),(96,'A06',-15,5,'circle 2','pitch +2 semitones'),(100,'A06',-14,5,'circle 3','pitch +4 semitones'),(94,'F02',-18,-15,'neck zigzag','f94-103'),(104,'X03',-14,-10,'dead stop','everything ends on this frame'),
(110,'A07',-15,20,'sandwich overhead',''),(110,'F02',-15,-15,'neck rise 1','f110-116'),(124,'F02',-13,-15,'neck rise 2','f124-132, higher pitch'),(132,'X03',-18,-15,'neck stops','tick'),(136,'A05',-26,20,'straining grip',''),
(146,'A07',-18,10,'sandwich hidden',''),(146,'A13',-24,10,'heels land',''),(152,'F02',-14,0,'neck goes round','f152-165, pans left to right'),(166,'A12',-14,25,'head pops out','accent'),(180,'F02',-16,0,'neck snaps back','f180-183 falling'),
(184,'A04',-24,15,'pinches crumb',''),(190,'A06',-18,-10,'throw release',''),(198,'X03',-20,-30,'crumb lands','tick'),(204,'A01',-46,0,'bed fades','f204-226 down to silence'),
(214,'A08',-20,0,'eyes narrow','beat 1'),(232,'A08',-18,0,'goose eye','beat 2'),(246,'A08',-16,0,'sweat forms','beat 3'),(258,'A08',-14,0,'goose closer','beat 4'),(268,'A05',-22,10,'hand shakes','f268-279'),(268,'A08',-12,0,'hand shakes','beat 5'),(276,'A08',-10,0,'hand shakes','beat 6'),(282,'A08',-8,0,'split screen','beat 7, last, tail cut at f286'),
(306,'A05',-28,0,'arm goes out','small wrapper creak, alone'),(318,'A03',-32,-25,'far bird','one chirp in the silence'),(322,'F01',-40,30,'bus off screen','fades up f322-332'),(332,'F01',-14,30,'bus enters',''),(342,'F01',-10,20,'brakes','squeal f342-354, stop on f354'),(358,'A10',-10,20,'door opens','air hiss'),
(346,'X02',-20,-15,'foot',''),(352,'X02',-19,-8,'foot',''),(358,'X02',-19,0,'foot',''),(364,'X02',-18,6,'foot',''),(370,'X02',-18,12,'foot',''),(376,'X02',-18,18,'foot',''),(390,'X02',-14,10,'first step',''),(398,'X02',-14,12,'second step',''),(402,'A04',-30,-20,'theft','almost inaudible replay clue'),(406,'A10',-12,10,'door closes','air hiss'),
(412,'F01',-34,25,'engine idle','ducks low'),(418,'X03',-18,-5,'left eye opens',''),(422,'X03',-17,5,'right eye opens',''),(428,'A13',-26,0,'fingers close on nothing',''),(435,'A07',-18,15,'turns to bus',''),(440,'X04',-16,-10,'teeth grit',''),
(444,'A11',-24,-25,'chew, off screen','heard before it is seen'),(452,'A11',-16,-15,'chew 1',''),(458,'A11',-15,-15,'chew 2',''),(464,'A11',-15,-15,'chew 3',''),(470,'A11',-17,-15,'chew 4',''),(472,'X03',-22,-10,'crumb hits coat','tick'),(476,'A11',-17,-15,'chew 5',''),(479,'CUT','','','last frame','all sound stops with the picture')]
Q.sort(key=lambda r:r[0]);w('cue_sheet','frame,time_s,sample_48k,asset,gain_db,pan_pct,visible_cause,note',[(f,t(f),f*2000,*r) for f,*r in Q])
# ---------------- checks
bad=[]
def cover(name,rows):
    e=0
    for a,b in sorted(rows):
        if a!=e:bad.append(f'{name}: gap or overlap at f{e} (next starts f{a})')
        e=b+1
    if e!=N:bad.append(f'{name}: ends at f{e-1}')
cover('storyboard',[r[:2] for r in SB]);cover('camera',[r[:2] for r in CAM]);cover('intensity',[r[:2] for r in LV])
for k in('lead','goose','hat man'):cover('move '+k,[(r[1],r[2]) for r in MV if r[0]==k]);cover('face '+k,[(r[1],r[2]) for r in EX if r[0]==k])
for k in('grey person with bag','grey man on bench','grey man in shelter','grey bus passengers'):cover('move '+k,[(r[1],r[2]) for r in MV if r[0]==k])
for k in('paper','sandwich'):cover(k,[(r[1],r[2]) for r in ENV if r[0]==k])
for a,b in zip(HM,HM[1:]):
    if b[3]<a[3] or b[4]<a[4]:bad.append('hat man moves back at '+b[0])
    if b[3]-a[3]>26:bad.append('hat man jump too large at '+b[0])
ids={r[0] for r in AS}|{'CUT'};bad+=[f'cue {r[0]} uses unknown {r[1]}' for r in Q if r[1] not in ids];bad+=[f'asset {i} unused' for i in ids-{r[1] for r in Q}]
bad+=[f'sound in silence f{r[0]}' for r in Q if 286<=r[0]<=305]
bad+=[f'panel frame outside shot {r[3]}' for r in SB if not r[0]<=r[4]<=r[1]];bad+=[f'missing panel {r[3]}' for r in SB if not os.path.exists(f'{O}/storyboard/{r[3]}.png')]
reach=126+47*(.78+(396-404)*.0016)+6;left=211+.12*46-49.5
if reach<left:bad.append(f'hat man cannot reach the sandwich: {reach:.1f} < {left:.1f}')
print('reach',round(reach,1),'sandwich edge',round(left,1));print(len(SB),'panels',len(Q),'cues',len(AS),'assets');print('CHECKS:', 'all passed' if not bad else bad);sys.exit(bool(bad))
