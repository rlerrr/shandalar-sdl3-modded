"""Whole-Oracle opponent library partitions using real paid actions/choices."""
from copy import deepcopy
from functools import lru_cache
from pathlib import Path
import json
from death_counter_trigger_recipes import exact
from upkeep_mandatory_payments_recipes import PaidBoard,ZERO,ZONES
from revealed_library_permanent_entry_recipes import _PilotBoard as ReceiptBoard
from modal_selected_effect_sets_recipes import operations
FAMILY='library_opponent_partition_choices';PREFIX='LibraryOpponentPartitionChoicesRecipe';SEED=9016
PROFILE=Path(__file__).parent/'data'/f'{FAMILY}_wave9_profiles.json'
FACT,GUIDED,MURMURS,STEAM,EPIPHANY,FORTUNE=4996,5381,7700,13561,15803,16101
MODES={FACT:('balanced','full_five','empty','one_pile0','one_pile1','countered','short','replay'),STEAM:('balanced','full_five','empty','one_pile0','one_pile1','countered','short','replay'),EPIPHANY:('balanced','x0_pile0','x0_pile1','short_library','empty','countered','short','replay'),FORTUNE:('face_up','face_down','balanced','protected_opponent','empty','countered','short','replay'),MURMURS:('select_first','select_middle','short_library','empty','countered','short','replay'),GUIDED:('triplet','missing_creature','missing_land','missing_other','overlap','empty','countered','short','replay')}
ACTORS={(FACT,'balanced'):(1,),(FACT,'one_pile0'):(0,),(FACT,'one_pile1'):(0,),(STEAM,'balanced'):(0,),(STEAM,'one_pile0'):(1,),(STEAM,'one_pile1'):(1,),(EPIPHANY,'balanced'):(0,),(EPIPHANY,'short_library'):(0,),(EPIPHANY,'x0_pile0'):(1,),(EPIPHANY,'x0_pile1'):(1,),(FORTUNE,'face_up'):(0,),(FORTUNE,'face_down'):(0,),(FORTUNE,'balanced'):(1,)}
GAPS={c:['Complete pinned Oracle and costs are independent of source inputs. Actual paid casts, real opponent-role zone/pile decisions and exact owner hand/grave/library conservation are used. Countered scenes queue no resolution-only choices. Native AI strategy is not an Oracle-mandated outcome; unsupported role/outcome drafts remain held. No graphical privacy or arbitrary multiplayer claim.'] for c in MODES}
GAPS[FACT]+=['Caster1 human opponent explicitly divides four identical Forests into two equal identical piles; either native AI pile choice yields the same hand/grave multiset. Caster0 human chooses the nonempty or empty pile on a single-card prefix, whose only unlabeled partition is one plus zero. Unequal or heterogeneous AI splitting/selection is held. Real numeric display-slot toggles are used, not synthetic dummy-card IDs.']
GAPS[FACT]+=['The full-five homogeneous-prefix contrast observes all5 cards across hand+grave through the real per-CSVID combined observer, exact untouched suffix and all other zones. It intentionally imposes no hand-versus-grave count when native AI has an unoffered legal choice. Equal-pile and human single-card alternatives separately provide exact destination receipts.']
GAPS[STEAM]+=['The split/choose roles reverse Fact or Fiction. Caster0 divides an actual four-card homogeneous prefix into equal identical piles; caster1 single-card scenes give human opponent0 the actual choice. Unoffered heterogeneous/unequal native AI outcomes are held.']
GAPS[STEAM]+=['Full-five uses only Oracle-mandated combined hand+grave conservation for the actually uncontrolled native role, together with exact prefix removal, suffix and source disposal; no arbitrary native strategic outcome is asserted.']
GAPS[EPIPHANY]+=['Declared core X3 pays3U and looks at4; X0 paysU and still reveals1, with human opponent choosing the actual nonempty or empty pile. A short two-card library at declaredX3 keeps the true fee/reveal bound independent. No second X intent, reduced fee, invented pile API or forced AI pick.']
GAPS[FORTUNE]+=['Actual offered opponent face-down choices and the human caster face-up-click versus Cancel are used. For caster1, human opponent0 creates an equal identical2/2 split so either unoffered native pile choice is equivalent. Native source has no choose_player offer; the sole opponent is implicit in this two-player model. Player-protection negative uses real Ivory Mask and actual affordable cast rejection without dependent resolution inputs. Hidden GUI information, arbitrary opponent targeting and unequal AI choices are held.']
GAPS[MURMURS]+=['Opponent chooses the actual mandatory named original top3 card after the real reveal acknowledgement; the rest go to owner hand without being modeled as draws. Actual Arcane wrapper supplies source disposal. One-card automatic-selector cardinality is held; two-card short library and empty cases are used. Other on-draw riders and visual reveal to all observers are unobserved.']
GAPS[GUIDED]+=['Actual opponent selectors are Creature, Land, then noncreature/nonland. Missing types queue no phantom selector. Artifact-creature and artifact-land overlaps use real pinned cards. A real shuffle follows even with an empty library; no prescribed shuffled order. Source does not independently show the whole library to both seats, so public visual reveal notifications are an observer gap; actual offered identity/typed choice and resulting physical zones are tested.']

class Board(ReceiptBoard):
 def __init__(self,c,name,mode,owner,rows,oracle):
  PaidBoard.__init__(self,c,name,mode,owner,rows,oracle)
  self.wallet=[list(ZERO),list(ZERO)];self.owners={'source':owner};self.tapped={};self.damage={};self.plus={};self.buffs={};self.permanent_buffs={};self.zombies=set();self.token_meta={};self.bound=set();self.athreos_creature=False;self.haunted=False;self.current=owner;self.ordered=[True,True];self.shuffles=[0,0];self.shuffle_known=[True,True]
  default=('one_pile0' if owner==0 else 'balanced') if c==FACT else ('balanced' if owner==0 else 'one_pile0') if c==STEAM else ('balanced' if owner==0 else 'x0_pile0') if c==EPIPHANY else ('face_up' if owner==0 else 'balanced') if c==FORTUNE else 'select_middle' if c==MURMURS else 'triplet'
  self.key=default if mode in ('short','countered','replay') else mode
  self.x=0 if self.key.startswith('x0') else 3;self.loose_names={}
  self.build()
  if mode=='countered':self.add('counter','Counterspell',self.foe,'hand')
  self.setup=[(r,p,z,i,8 if z==1 else f) for r,p,z,i,f in self.setup]
  for r,o in self.objects.items():
   self.owners.setdefault(r,o['player'])
   if o['zone']=='battlefield':self.tapped.setdefault(r,0)
 def deck(self,p,names):
  for i,n in enumerate(names):self.add(f'deck{p}_{i}',n,p,'library')
 def build(self):
  c,p,q,k=self.csvid,self.owner,self.foe,self.key
  if c in (FACT,STEAM,EPIPHANY):
   names=[] if k=='empty' else ['Forest'] if k.startswith(('one_','x0_')) else ['Forest']*2 if k=='short_library' else ['Forest']*5 if k=='full_five' else ['Forest']*4
   if k=='full_five' or c==EPIPHANY and names and k not in ('empty','short_library') and not k.startswith('x0'):names+=['Island','Spellbook']
  elif c==FORTUNE:
   names=[] if k=='empty' else ['Forest']*4+['Island','Spellbook'] if p==1 else ['Forest','Grizzly Bears','Shock','Island','Spellbook','Fervor']
   if k=='protected_opponent':self.add('ward','Ivory Mask',q,'battlefield')
  elif c==MURMURS:names=[] if k=='empty' else ['Forest','Grizzly Bears'] if k=='short_library' else ['Forest','Grizzly Bears','Shock','Island','Spellbook']
  else:
   names=[] if k=='empty' else ['Forest','Shock','Island','Spellbook','Fervor'] if k=='missing_creature' else ['Grizzly Bears','Shock','Hill Giant','Spellbook','Fervor'] if k=='missing_land' else ['Grizzly Bears','Forest','Hill Giant','Island'] if k=='missing_other' else ['Darksteel Myr','Darksteel Citadel','Shock','Forest','Divination'] if k=='overlap' else ['Forest','Grizzly Bears','Shock','Island','Spellbook','Fervor']
  self.deck(p,names);self.deck(q,['Mountain','Plains','Divination'])
 def pick(self,p,r):self.emit('choose_zone_card',player=p,value=self.rows[self.objects[r]['name']]['csvid'])
 def slot(self,p,index):self.emit('choose_zone',player=p,value=index)
 def receipts(self,pools=(ZERO,ZERO)):
  cut=len(self.steps);super().receipts(pools)
  if self.loose_names:
   self.steps[cut:]=[x for x in self.steps[cut:] if not(x[0]=='assert_zone_multiplicity' and x[4]==self.owner and x[6] in (0,3) and x[7] in self.loose_names)]
   for csvid,count in sorted(self.loose_names.items()):self.emit('assert_hand_graveyard_total',player=self.owner,index=csvid,value=count)
 def pending(self):
  p=self.owner;fee=self.cost('source')
  if self.csvid==EPIPHANY:fee[0]+=self.x
  if self.mode=='short':
   fee[next(i for i in range(1,6) if fee[i])]-=1;self.fund(p,fee);self.emit('cast',ref='source',value=0);self.done();return False
  self.fund(p,fee)
  if self.key=='protected_opponent':
   self.emit('cast',ref='source',value=0);self.emit('require_card',ref='source',prop='in_hand',value=1);self.done();return False
  if self.csvid==EPIPHANY:self.emit('choose_x',player=p,value=self.x)
  self.emit('cast',ref='source',value=1);self.move('source','stack');self.wallet[p]=list(ZERO);self.emit('require_card',ref='source',prop='in_hand',value=0);self.emit('assert_stack',value=1);self.mana('assert_mana',p);self.emit('assert_unused_choices',value=0);self.emit('assert_choices_consumed')
  if self.mode=='countered':self.counter();return False
  return True
 def piles(self):
  if not self.pending():return
  c,p=self.csvid,self.owner;prefix=self.library[p][:(self.x+1 if c==EPIPHANY else 5)]
  if prefix:
   chooser=p if c==FACT else self.foe;divider=1-chooser
   if self.key=='full_five':
    if divider==0:
     for i in (1,3):self.slot(0,i)
     self.ack(0)
    self.ack(0)
    for r in list(prefix):self.move(r,'hand_or_graveyard')
    self.loose_names[self.rows['Forest']['csvid']]=5
    self.settle();self.done();return
   elif len(prefix)>1:
    assert divider==0 and len(prefix)%2==0 and len({self.objects[r]['name'] for r in prefix})==1
    half=len(prefix)//2
    for i in range(half,len(prefix)):self.slot(divider,i)
    self.ack(divider)
    chosen,rest=prefix[:half],prefix[half:]
   else:
    assert chooser==0
    empty=self.key.endswith('pile1')
    if empty:self.slot(chooser,0)
    self.ack(chooser);chosen,rest=([],prefix) if empty else (prefix,[])
   if chooser==1:self.ack(0)
   for r in chosen:self.move(r,'hand')
   for r in rest:self.move(r,'graveyard')
  self.settle();self.done()
 def fortune(self):
  if not self.pending():return
  p,q=self.owner,self.foe;prefix=self.library[p][:4]
  if prefix:
   if p==0:
    down=[prefix[1]];self.pick(q,down[0]);up=[r for r in prefix if r not in down]
    if self.key=='face_down':self.ack(p);chosen,rest=down,up
    else:self.pick(p,up[0]);chosen,rest=up,down
   else:
    assert len(prefix)==4 and len({self.objects[r]['name'] for r in prefix})==1
    down=prefix[:2]
    for r in down:self.pick(q,r)
    self.ack(q);chosen,rest=down,prefix[2:]
   self.ack(q)
   for r in chosen:self.move(r,'hand')
   for r in rest:self.move(r,'graveyard')
  self.settle();self.done()
 def murmurs(self):
  if not self.pending():return
  p=self.owner;prefix=self.library[p][:3]
  if prefix:
   self.ack(p);chosen=prefix[0] if self.key=='select_first' else prefix[1];self.pick(self.foe,chosen);self.move(chosen,'graveyard')
   for r in prefix:
    if r!=chosen:self.move(r,'hand')
  self.settle();self.done()
 def guided(self):
  if not self.pending():return
  p=self.owner
  for kind in ('Creature','Land','Other'):
   choices=[r for r in self.library[p] if not any(t in self.oracle[self.objects[r]['name']]['type_line'] for t in ('Creature','Land'))] if kind=='Other' else [r for r in self.library[p] if kind in self.oracle[self.objects[r]['name']]['type_line']]
   if choices:
    r=choices[0];self.pick(self.foe,r);self.move(r,'hand')
  self.shuffles[p]+=1;self.ordered[p]=False;self.settle();self.done()
 def run(self):
  self.begin()
  if self.mode=='short':self.pending();return
  method=self.piles if self.csvid in (FACT,STEAM,EPIPHANY) else self.fortune if self.csvid==FORTUNE else self.murmurs if self.csvid==MURMURS else self.guided
  if self.mode=='replay':
   cut=len(self.steps);method();tail=deepcopy(self.steps[cut:]);blank=('','','',0,0,0,0,0);self.steps[cut:]=[('capture',*blank),*tail,('record_state',*blank),('ai_roundtrip',*blank),('restore',*blank),*deepcopy(tail),('assert_recorded_state',*blank)]
  else:method()

@lru_cache(maxsize=1)
def profiles():return json.loads(PROFILE.read_bytes())
def parameters(o,c):return dict(csvid=c,source_cost=o['mana_cost'],whole_clauses=o['oracle_text'].splitlines(),model='real_opponent_library_partition_and_owner_hand_grave_routes')
def classify(o,c):
 p=profiles()['sources'].get((o or {}).get('name'))
 if c not in MODES or not p or p['registry']['csvid']!=c or not exact(p['oracle'],o) or o.get('layout')!='normal':raise ValueError('Exact whole pinned normal opponent partition primary required')
 return parameters(o,c)
def variants(s):return [m+'_'+str(p) for m in MODES[s['csvid']] for p in ACTORS.get((s['csvid'],m),(0,1))]
def spec(d,o):
 p=profiles()['sources'].get((o or {}).get('name'));s=classify(o,p['registry']['csvid']) if p else None;v=d.get('variants')
 if not s or d.get('family')!=FAMILY or d.get('version')!=2 or not exact(d.get('params'),s) or d.get('oracle_text')!=o['oracle_text'] or not isinstance(v,list) or not v or len(v)!=len(set(v)) or set(v)-set(variants(s)):raise ValueError('Exact declaration with explicit unique supported role variants required')
 return dict(s,family=FAMILY)
def validate_witnesses(oracle,rows):
 for role in ('sources','witnesses'):
  for n,p in profiles()[role].items():
   if not exact(p,dict(oracle=oracle.get(n),registry=rows.get(n))):raise ValueError('Changed pinned '+n)
def expand(name,c,d,s,selected,rows,oracle):
 validate_witnesses(oracle,rows);ids={r['csvid']:n for n,r in rows.items()};zones={v:k for k,v in ZONES.items()};out=[]
 for v in selected:
  mode,p=v.rsplit('_',1);b=Board(c,name,mode,int(p),rows,oracle);b.run();out.append(dict(name=f'{PREFIX}_{c}_{v}',card=name,fixture='empty_main',seed=SEED,setup=[dict(ref=r,name=ids[i],player=p,zone=zones[z],**({'state':['untapped']} if z==1 else {})) for r,p,z,i,f in b.setup],steps=list(operations(b.steps)),_recipe=dict(family=FAMILY,version=2,variant=v,params=d['params'],oracle_text=d['oracle_text'],covered_clauses=d['oracle_text'].splitlines(),untested_components=GAPS[c])))
 return out


# Released disjoint wrappers. Accepted six-card source prefix stays byte-exact.
_PILOT_IDS=set(MODES)
_PilotBoard=Board
TOME,MANIFOLD=3051,16617
FOLLOWER_MODES={TOME:('select_first','select_middle','two_activations','tapped','short_activation','source_leaves_pending','offturn','countered','short','replay'),MANIFOLD:('nonland','late_choice','all_lands','one_nonland','short_library','empty','countered','short','replay')}
MODES.update(FOLLOWER_MODES)
GAPS[TOME]=['Whole pinned printed artifact4 and activation5+tap are independent expectations. Source is actually paid/cast, resolved and bound as a real permanent before activating; unsupported raw artifact EVENT_CAN_CAST preflight is omitted. Sole-opponent GAA targeting assigns its real player without an unoffered choose_player. The actual opponent selects a named original top3 card to owner grave and Source really draws2. Exact tap/payment, tapped/short denial, natural untap/repeated activation, opposing-turn use, real Disenchant response while activation pending and replay are exercised. One/zero-card terminal draw drafts retain printed draw2 but remain held under the exit-only observer; no normalization to native remaining reveal count. No other on-draw rider or arbitrary multiplayer target choice is claimed.']
GAPS[MANIFOLD]=['Whole pinned Oracle uses exactly one real opponent in this two-player game. Actual informational show_deck acknowledgements are absolute0 then1, followed by the opposing named nonland selector only when a looked nonland exists. The chosen card goes to the owner hand; remaining original top10 cards form a real random bottom block. Exact untouched suffix stays at the front; the random block uses multiset/count observations, never an invented permutation or a full-library shuffle count. All-land/one-nonland/late-choice/short/empty, real counter/payment and replay retain independent printed expectations. Arbitrary multiplayer turn order/different opponent choices and graphical reveal privacy remain explicit gaps.']

class _FollowerBoard(_PilotBoard):
 def __init__(self,c,name,mode,owner,rows,oracle):
  PaidBoard.__init__(self,c,name,mode,owner,rows,oracle)
  self.wallet=[list(ZERO),list(ZERO)];self.owners={'source':owner};self.tapped={};self.damage={};self.plus={};self.buffs={};self.permanent_buffs={};self.zombies=set();self.token_meta={};self.bound=set();self.athreos_creature=False;self.haunted=False;self.current=owner;self.ordered=[True,True];self.shuffles=[0,0];self.shuffle_known=[True,True];self.loose_names={};self.front_exact=[[],[]]
  self.key=('select_middle' if c==TOME else 'nonland') if mode in ('short','countered','replay') else mode;self.x=0
  self.build()
  if mode=='countered':self.add('counter','Counterspell',self.foe,'hand')
  self.setup=[(r,p,z,i,8 if z==1 else f) for r,p,z,i,f in self.setup]
  for r,o in self.objects.items():
   self.owners.setdefault(r,o['player'])
   if o['zone']=='battlefield':self.tapped.setdefault(r,0)
 def build(self):
  p,q,k=self.owner,self.foe,self.key
  if self.csvid==TOME:
   names=['Forest','Grizzly Bears','Shock','Island','Spellbook','Fervor','Divination'] if k=='two_activations' else ['Forest','Grizzly Bears','Shock','Island','Spellbook']
   if k=='source_leaves_pending':self.add('answer','Disenchant',p,'hand')
  else:
   names=[] if k=='empty' else ['Forest','Grizzly Bears'] if k=='short_library' else ['Forest']*10+['Island','Spellbook'] if k=='all_lands' else ['Forest']*9+['Shock','Island','Spellbook'] if k=='one_nonland' else ['Forest']*8+['Shock','Grizzly Bears','Island','Spellbook'] if k=='late_choice' else ['Forest','Grizzly Bears','Shock','Island','Spellbook','Fervor','Divination','Mountain','Plains','Hill Giant','Swamp','Darksteel Relic']
  self.deck(p,names);self.deck(q,['Mountain','Plains','Divination'])
 def assert_top(self,p):
  super().assert_top(p)
  if not self.ordered[p]:
   for i,r in enumerate(self.front_exact[p]):self.emit('assert_zone_card',player=p,zone=2,index=i,value=self.rows[self.objects[r]['name']]['csvid'])
 def manifold(self):
  if not self.pending():return
  p=self.owner;prefix=self.library[p][:10]
  if prefix:
   self.ack(0);self.ack(1)
   eligible=[r for r in prefix if 'Land' not in self.oracle[self.objects[r]['name']]['type_line']]
   selected=next((r for r in eligible if self.objects[r]['name']=='Shock'),eligible[0] if eligible else None) if self.key in ('late_choice','one_nonland') else eligible[0] if eligible else None
   if selected:
    self.pick(self.foe,selected)
    if p==1:self.emit('choose_dialog',player=0,value=0)
    self.move(selected,'hand')
   rest=[r for r in prefix if r!=selected];suffix=[r for r in self.library[p] if r not in rest];self.library[p]=suffix+rest
   if len(rest)>1:self.ordered[p]=False;self.front_exact[p]=suffix
  self.settle();self.done()
 def play_tome(self):
  p=self.owner;fee=self.cost('source')
  if self.mode=='short':
   pool=list(fee);pool[0]-=1;self.fund(p,pool);self.emit('cast',ref='source',value=0);self.done();return False
  if self.mode=='countered':
   _PilotBoard.pending(self);return False
  self.actual_cast('source');self.enter('source',p);self.done();return True
 def begin_tome_activation(self):
  p=self.owner;fee=[5,0,0,0,0,0];short=self.key=='short_activation';pool=[4,0,0,0,0,0] if short else fee
  self.fund(p,pool);self.emit('can_activate',ref='source',value=int(not short));self.emit('activate',ref='source',value=int(not short))
  if short:self.done();return False
  self.wallet[p]=list(ZERO);self.tapped['source']=1;self.observe('source','tapped',1);self.mana('assert_mana',p);self.emit('assert_stack',value=1);self.emit('assert_unused_choices',value=0);self.emit('assert_choices_consumed');return True
 def end_tome_activation(self):
  p=self.owner;prefix=self.library[p][:3];chosen=prefix[0] if self.key=='select_first' else prefix[1]
  if self.key=='source_leaves_pending':
   # Existing duration fixtures use ordinary paid cast for an instant response
   # to an activation; cast_response is specifically a pending-spell adapter.
   self.fund(p,self.cost('answer'));self.emit('choose_target',ref='source',player=p);self.emit('cast',ref='answer',value=1);self.move('answer','stack');self.wallet[p]=list(ZERO);self.emit('assert_stack',value=2);self.mana('assert_mana',p)
  self.pick(self.foe,chosen);self.resolve_plain()
  if self.key=='source_leaves_pending':self.move('answer','graveyard');self.move('source','graveyard')
  self.move(chosen,'graveyard');self.draw(p,2);self.done()
 def tome(self):
  if not self.play_tome():return
  if self.key=='offturn':self.ready(self.foe)
  if not self.begin_tome_activation():return
  self.end_tome_activation()
  if self.key=='tapped':
   self.fund(self.owner,[5,0,0,0,0,0]);self.emit('can_activate',ref='source',value=0);self.emit('activate',ref='source',value=0);self.done()
  elif self.key=='two_activations':
   self.ready(self.owner);self.done()
   if self.begin_tome_activation():self.end_tome_activation()
 def run(self):
  self.begin();method=self.tome if self.csvid==TOME else self.manifold
  if self.mode=='replay':
   cut=len(self.steps);method();tail=deepcopy(self.steps[cut:]);blank=('','','',0,0,0,0,0);self.steps[cut:]=[('capture',*blank),*tail,('record_state',*blank),('ai_roundtrip',*blank),('restore',*blank),*deepcopy(tail),('assert_recorded_state',*blank)]
  else:method()

def Board(c,*args,**kwargs):return (_FollowerBoard if c in FOLLOWER_MODES else _PilotBoard)(c,*args,**kwargs)
