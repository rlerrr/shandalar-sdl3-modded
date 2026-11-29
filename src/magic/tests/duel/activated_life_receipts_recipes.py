"""Whole Oracle life receipts from real history, payment, tap costs and grants."""
from collections import Counter
from copy import deepcopy
from functools import lru_cache
from pathlib import Path
import json,re
from recipes import cost_from_oracle,step
from counter_condition_recurrence_recipes import exact
from activated_pump_discard_counter_costs_recipes import PaidBoard
FAMILY='activated_life_receipts'
PROFILE=Path(__file__).with_name('data')/'activated_life_receipts_wave9_profiles.json'
CHILD,ELIXIR,KEEPER,NECTAR,CLERIC,RADIANCE=8500,11118,3504,9620,15655,13695
MODES={CHILD:('damage','two_packets','loss','gain_history','opponent_only','previous_turn','replay','countered'),
 ELIXIR:('graveyard','empty','foreign_only','short','tapped','foe_turn','replay','countered'),
 KEEPER:('lower','tie','ahead','sick','no_white','foe_turn','replay','countered'),
 NECTAR:('x_zero','x_three','colored_fee','white_cast','sick','tapped','replay','countered'),
 CLERIC:('paid','partner_sick','partner_tapped','foreign_only','no_partner','sick','replay','countered'),
 RADIANCE:('paid','foreign_host','sick','short','host_tapped','source_removed','replay','countered')}
GAPS={ELIXIR:['Control changes and source removal while its activation is pending remain untested; own graveyard, source and foreign-zone destinations are independently observed.'],
 RADIANCE:['A foreign enchanted creature is tested by correct granted-ability availability and both players\' pools/life. The current source callback omits that legal activation; no unoffered activation or forced choice is fabricated.'],
 CLERIC:['Partner cost selection uses exactly one eligible Ally; arbitrary AI identity preferences and a choice between several eligible Allies remain untested.']}
WITNESSES=frozenset(('Assault Suit', 'Counterspell', 'Forest', 'Giant Growth', 'Giant Spider', 'Glorious Anthem', 'Goat', 'Grizzly Bears', 'Healing Salve', 'Hill Giant', 'Honor of the Pure', 'Liliana Vess', 'Murder', 'Naturalize', 'Regna, the Redeemer', "Sage of Shaila's Claim", 'Saproling', 'Servant of the Conduit', 'Shock', 'Sign in Blood', "Soul's Fire", 'Spellbook', 'Stonework Puma', 'Suntail Hawk', 'Thopter', 'Twiddle', 'Woodland Changeling', 'Wrap in Vigor'))
KINDS={CHILD:'life_lost_history',ELIXIR:'life_and_shuffle',KEEPER:'opponent_life_gate',NECTAR:'x_life',CLERIC:'cohort_life',RADIANCE:'granted_life'}
TEXTS={CHILD:r"Sacrifice this creature: You gain life equal to the life you've lost this turn\. \(Damage causes loss of life\.\)",
 ELIXIR:r"\{2\}, \{T\}: You gain 5 life\. Shuffle this artifact and your graveyard into their owner's library\.",
 KEEPER:r'\{W\}, \{T\}: Choose target opponent who has more life than you do as you activate this ability\. You gain 3 life\.',
 NECTAR:r'\{X\}, \{T\}: You gain X life\.',CLERIC:r'Cohort \u2014 \{T\}, Tap an untapped Ally you control: You gain 2 life\.',
 RADIANCE:r'Enchant creature\nEnchanted creature has "\{1\}\{W\}, \{T\}: You gain 3 life\."'}
@lru_cache(maxsize=1)
def profiles():return json.loads(PROFILE.read_bytes())
def classify(record,csvid):
 if csvid not in MODES or record.get('layout')!='normal' or record.get('card_faces') or record.get('selected_face') or not re.fullmatch(TEXTS[csvid],record.get('oracle_text','')):
  raise ValueError('whole normal calibrated life Oracle required')
 return dict(csvid=csvid,printed_cost=record['mana_cost'],kind=KINDS[csvid])
def variants(shape):return [f'{m}_{p}' for p in (0,1) for m in MODES[shape['csvid']]]
def validate_variants(shape,v):
 if type(v) is not list or not v or any(type(x) is not str for x in v) or len(set(v))!=len(v) or set(v)-set(variants(shape)):raise ValueError('distinct exact life variants required')
def spec(d,r):
 pin=profiles()['sources'].get(r.get('name'))
 if not pin or not exact(pin['oracle'],r):raise ValueError('complete pinned source required')
 shape=classify(r,pin['registry']['csvid'])
 if d.get('family')!=FAMILY or type(d.get('version')) is not int or d['version']!=2 or not exact(d.get('params'),shape) or d.get('oracle_text')!=r['oracle_text']:raise ValueError('exact typed life declaration required')
 validate_variants(shape,d.get('variants'));return dict(shape,family=FAMILY)
def validate_witnesses(oracle,rows):
 p=profiles()
 if set(p)!={'sources','witnesses'} or set(p['witnesses'])!=WITNESSES or {x['registry']['csvid'] for x in p['sources'].values()}!=set(MODES):raise ValueError('complete life sources and witnesses required')
 for n,x in (p['sources']|p['witnesses']).items():
  if not exact(x['oracle'],oracle.get(n)) or not exact(x['registry'],rows.get(n)) or rows[n]['kind']!='card' or oracle[n].get('layout')!='normal' or rows[n]['handler'] in (None,'NULL','0'):raise ValueError('source or witness changed: '+n)
  if n in p['sources'] and rows[n]['handler']=='card_dummy':raise ValueError('implemented primary required')
def expand(name,csvid,d,shape,chosen,rows,oracle):
 validate_witnesses(oracle,rows);validate_variants(shape,chosen)
 if csvid!=shape['csvid'] or profiles()['sources'][name]['registry']['csvid']!=csvid:raise ValueError('exact life identity required')
 result=[]
 for v in chosen:
  m,p=v.rsplit('_',1);b=Board(rows[name],int(p),m,rows,oracle);b.run()
  result.append(dict(name=f'ActivatedLifeReceiptsRecipe_{csvid}_{v}',card=name,fixture='empty_main',seed=9006,setup=b.setup,steps=b.steps,
   _recipe=dict(family=FAMILY,version=2,variant=v,params=d['params'],oracle_text=d['oracle_text'],untested_components=GAPS.get(csvid,[]))))
 return result

class Board(PaidBoard):
 def witnesses(self):
  p,q,m=self.owner,self.foe,self.mode
  if self.id in (CHILD,KEEPER):
   self.add('hit','Shock',p,'hand')
   if m=='two_packets':self.add('hit2','Shock',q,'hand')
   if m=='loss':
    self.add('loss','Sign in Blood',p,'hand');self.add('draw1','Forest',p,'library');self.add('draw2','Forest',p,'library')
   if m=='gain_history':self.add('heal','Healing Salve',p,'hand')
  if self.id==ELIXIR:
   if m not in ('empty','foreign_only'):
    self.add('own_grave','Grizzly Bears',p,'graveyard');self.add('own_spell','Giant Growth',p,'graveyard')
   self.add('foreign_grave','Hill Giant',q,'graveyard')
   if m=='tapped':self.add('tap','Twiddle',p,'hand')
  if self.id==NECTAR and m=='tapped':self.add('tap','Twiddle',p,'hand')
  if self.id==CLERIC and m!='no_partner':self.add('partner','Stonework Puma',q if m=='foreign_only' else p,'hand' if m=='partner_sick' else 'battlefield')
  if self.id==CLERIC and m=='partner_tapped':self.add('tap','Twiddle',p,'hand')
  if self.id==RADIANCE:
   self.add('host','Grizzly Bears',q if m=='foreign_host' else p,'hand' if m=='sick' else 'battlefield')
   if m=='host_tapped':self.add('tap','Twiddle',p,'hand')
   if m=='source_removed':self.add('remove','Naturalize',p,'hand')
 def pending(self,ref,*,response=False,target=None):
  if ref!='source' or self.id!=NECTAR:return super().pending(ref,response=response,target=target)
  # Fund one legal hybrid color, never replace the printed hybrid cost.
  fee=[2,0,0,0,0,1] if self.mode=='white_cast' else [2,0,0,1,0,0]
  self.pool(self.owner,fee,fund=True);self.emit('cast','source',value=1);self.choices();self.emit('assert_stack',value=1);self.pool(self.owner)
 def receipt(self,mana=None):
  self.emit('assert_stack')
  for p in (0,1):
   self.emit('assert_life',player=p,value=self.life[p]);self.pool(p,([0]*6 if mana is None else mana[p]))
   for zone,num in {'hand':0,'battlefield':1,'library':2,'graveyard':3,'exile':4}.items():
    counts=Counter(o['name'] for o in self.objects.values() if o['zone']==zone and o['player']==p)
    self.emit('assert_zone',player=p,zone=num,value=counts.total())
    for name,count in sorted(counts.items()):self.emit('assert_zone_multiplicity',player=p,zone=num,index=self.rows[name]['csvid'],value=count)
 def hit(self,ref='hit',recipient=None):
  recipient=self.owner if recipient is None else recipient;caster=self.objects[ref]['player']
  self.pool(caster,cost_from_oracle(self.oracle['Shock']),fund=True);self.emit('choose_player',player=caster,value=recipient)
  self.emit('cast',ref,value=1);self.choices();self.emit('assert_stack',value=1);self.pool(caster);self.settle();self.move(ref,'graveyard');self.life[recipient]-=2;self.receipt()
 def tap(self,ref):
  self.pending('tap',target=ref);self.emit('choose_dialog',player=self.owner,value=0);self.settle();self.move('tap','graveyard');self.observe(ref,'tapped',1)
 def ready(self):
  if self.id in (KEEPER,NECTAR,CLERIC) and self.mode!='sick':self.go(self.foe);self.go(self.owner);self.observe('source','sick',0)
 def activation(self,gain,*,fee=None,x=None,partner=False,sac=False,shuffle=False):
  fee=fee or [0]*6;self.pool(self.owner,fee,fund=True);self.emit('require_can_activate','source',value=1)
  if x is not None:self.emit('choose_x',player=self.owner,value=x)
  if partner:self.emit('choose_target','partner',player=self.owner)
  self.emit('activate','source',value=1);self.choices();self.emit('assert_stack',value=1);self.pool(self.owner)
  if sac:self.move('source','graveyard')
  elif self.id!=RADIANCE:self.observe('source','tapped',1)
  else:self.observe('host','tapped',1)
  if partner:self.observe('partner','tapped',1)
  # Cost paid now; life effect has not resolved.
  for p in (0,1):self.emit('assert_life',player=p,value=self.life[p])
  self.settle();self.life[self.owner]+=gain
  if shuffle:
   for ref,o in self.objects.items():
    if o['player']==self.owner and (ref=='source' or o['zone']=='graveyard'):self.move(ref,'library')
  self.receipt()
 def replay(self,action):
  state=deepcopy((self.objects,self.life,self.active));self.emit('capture');action();self.emit('record_state');self.emit('restore');self.emit('ai_roundtrip')
  self.objects,self.life,self.active=deepcopy(state);action();self.emit('assert_recorded_state')
 def denied(self,fee,*,expected=0):
  self.pool(self.owner,fee,fund=True);self.emit('can_activate','source',value=expected)
  self.receipt(mana=[fee if p==self.owner else [0]*6 for p in (0,1)])
 def children(self):
  m=self.mode;gain=0
  if m not in ('loss','no_loss'):
   self.hit(recipient=self.foe if m=='opponent_only' else self.owner);gain=0 if m=='opponent_only' else 2
  if m=='two_packets':self.hit('hit2');gain=4
  if m=='loss':
   self.pool(self.owner,cost_from_oracle(self.oracle['Sign in Blood']),fund=True);self.emit('choose_player',player=self.owner,value=self.owner);self.emit('cast','loss',value=1);self.choices();self.emit('assert_stack',value=1);self.pool(self.owner);self.settle();self.move('loss','graveyard');self.move('draw1','hand');self.move('draw2','hand');self.life[self.owner]-=2;gain=2;self.receipt()
  if m=='gain_history':
   self.pool(self.owner,cost_from_oracle(self.oracle['Healing Salve']),fund=True);self.emit('choose_dialog',player=self.owner,value=1);self.emit('choose_player',player=self.owner,value=self.owner);self.emit('cast','heal',value=1);self.choices();self.pool(self.owner);self.settle();self.move('heal','graveyard');self.life[self.owner]+=3;self.receipt()
  if m=='previous_turn':self.go(self.foe);self.go(self.owner);gain=0
  action=lambda:self.activation(gain,sac=True)
  if m=='replay':self.replay(action)
  else:action()
 def elixir(self):
  m=self.mode
  if m=='tapped':self.tap('source');self.denied([2,0,0,0,0,0]);return
  if m=='short':self.denied([1,0,0,0,0,0]);return
  if m=='foe_turn':self.go(self.foe)
  action=lambda:self.activation(5,fee=[2,0,0,0,0,0],shuffle=True)
  if m=='replay':self.replay(action)
  else:action()
 def keeper(self):
  m=self.mode
  if m not in ('tie','no_white'):self.hit(recipient=self.foe if m=='ahead' else self.owner)
  if m=='foe_turn':self.go(self.foe)
  if m in ('tie','ahead','sick','no_white'):self.denied([0]*6 if m=='no_white' else [0,0,0,0,0,1]);return
  action=lambda:self.activation(3,fee=[0,0,0,0,0,1])
  if m=='replay':self.replay(action)
  else:action()
 def nectar(self):
  m=self.mode
  if m=='sick':self.denied([3,0,0,0,0,0]);return
  if m=='tapped':self.tap('source');self.denied([3,0,0,0,0,0]);return
  n=0 if m=='x_zero' else 3;fee=[0,0,0,3,0,0] if m=='colored_fee' else [n,0,0,0,0,0]
  action=lambda:self.activation(n,fee=fee,x=n)
  if m=='replay':self.replay(action)
  else:action()
 def cleric(self):
  m=self.mode
  if m=='partner_sick':self.cast('partner','battlefield');self.observe('partner','sick',1)
  if m=='partner_tapped':self.tap('partner')
  if m in ('partner_tapped','foreign_only','no_partner','sick'):self.denied([0]*6);return
  action=lambda:self.activation(2,partner=True)
  if m=='replay':self.replay(action)
  else:action()
 def radiance(self):
  m=self.mode;fee=[1,0,0,0,0,1]
  if m=='foreign_host':
   self.pool(self.foe,fee,fund=True)
   # Correct availability belongs to the host controller, even with a foreign Aura.
   self.emit('can_activate','source',value=1);self.receipt(mana=[fee if p==self.foe else [0]*6 for p in (0,1)]);return
  if m=='source_removed':
   self.cast('remove','graveyard',target='source');self.move('source','graveyard');self.observe('host','power',2);self.observe('host','toughness',2);self.emit('can_activate','source',value=0);self.receipt();return
  if m=='host_tapped':self.tap('host')
  if m in ('sick','host_tapped','short'):self.denied([1,0,0,0,0,0] if m=='short' else fee);return
  action=lambda:self.activation(3,fee=fee)
  if m=='replay':self.replay(action)
  else:action()
 def run(self):
  self.emit('turn',player=self.owner);self.emit('present_ai_dialogs',value=1)
  for p in (0,1):self.pool(p,fund=True)
  self.receipt()
  if self.id==RADIANCE and self.mode=='sick':self.cast('host','battlefield');self.observe('host','sick',1)
  if self.mode=='countered':
   self.pending('source',target='host' if self.id==RADIANCE else None);self.emit('announce_spell','source');self.pending('counter',response=True);self.settle(response=True);self.move('source','graveyard');self.move('counter','graveyard');self.receipt();return
  self.cast('source','battlefield',target='host' if self.id==RADIANCE else None)
  if self.id in (CHILD,KEEPER,NECTAR,CLERIC):self.stats('source')
  self.ready();self.receipt()
  {CHILD:self.children,ELIXIR:self.elixir,KEEPER:self.keeper,NECTAR:self.nectar,CLERIC:self.cleric,RADIANCE:self.radiance}[self.id]()


# Additive follower model. The original pilot renderer remains byte-exact above.
PILOT_IDS=frozenset(MODES)
FOLLOWERS={713:('upkeep','main_denied','foe_upkeep','replay'),1759:('gain','decline','blocked','expiry'),2575:('attacking','blocking','idle','sick'),
3139:('zero','one','two','replay'),3448:('self','own','foreign','short'),3449:('paid','sick_cost','foreign_only','foe_turn'),3765:('small','large','foreign_only','replay'),
4146:('zero','two','foreign_only','short'),4668:('attacking','own_attack','idle','no_hand'),5468:('own_land','foreign_land','tapped','no_creature'),6043:('five','four','foreign','sick_cost'),
6283:('mana','gain','loss','own_loss'),6331:('prearm','unarmed_draw','foe_turn','replay'),8099:('own','foreign','all_loss','short'),8241:('drain','hellbent','not_empty','short'),
8250:('combat','noncombat','forecast','forecast_once','forecast_main','expiry'),8412:('zero','two','foreign_only','short'),8716:('paid','no_hand','sick','replay'),8760:('self','own','foreign','countered'),
9648:('self','own_white','foreign_only','nonwhite'),9664:('mana','life','one_green','foe_green'),9879:('mana','make_goat','sac_goat','sac_zero'),10356:('both','own','foreign','replay'),
10358:('artifact','self','short','foreign_artifact'),11801:('creature','land','spell','replay'),11972:('creature','spell','empty','foreign'),12700:('mana','drain','gain','foreign_gain','sick'),
13541:('paid','repeat','short','wrong_color'),14055:('both_nonland','mixed','both_land','sick'),14859:('foreign','own','short','no_warrior'),16712:('first_loss','twice_same','opponent_only','pay','short','replay'),
16873:('own_grant','attack_block','source_removed','foreign_query'),16887:('own_liliana','foe_liliana','none','short'),16965:('one','threshold','short','replay'),18607:('one','two','zero','partner_own','partner_foreign')}
MODES.update(FOLLOWERS)
GAPS.update({
16965:['Brick thresholds are established through three actual paid activations and independently measured by zero-mana secondary activation and life; no named brick observer exists.'],
6331:['The current callback implements a draw-replacement payment rather than the printed prearmed activated shield. Correct funded empty-stack availability is asserted without forcing an unavailable activation.'],
5468:['Opposing-land cast legality is tested with only the real opposing land available. Foreign-host execution has no generic actor/provider bridge and is not fabricated.'],
16873:['Foreign granted availability follows the established provider query contract; foreign execution/payment remains untested because the activation driver fixes actor to provider owner.'],
9664:['The production availability callback reports the land mana mode, so it cannot independently expose the one-green life-mode offer. Positive life payment is measured with two green floating and exact one-green residue; one-green and color-count controls preserve ordinary mana production.'],
8250:['Forecast uses the actual hand-ability menu during genuine owner upkeep. Opposing upkeep activation and the information visibility of a revealed hand card are unobserved.'],
18607:['Human partner targeting offer is checked by a real expected target intent after optional acceptance; AI partner decline/target preference is not treated as a rules baseline. Partner search uses actual Regna library selection.'],
14055:['The printed activate-only-as-an-instant restriction does not change mana-ability classification; real mana, draws and life resolve immediately. Casting during another spell\'s payment window is unobserved.']})
TOKEN_NAMES=frozenset(('Thopter','Saproling','Goat'))
_pilot_classify=classify
_pilot_expand=expand
_pilot_variants=variants
def variants(shape):
 return [v for v in _pilot_variants(shape) if not (shape['csvid']==18607 and v=='partner_foreign_1')]
_PilotBoard=Board
def classify(record,csvid):
 if csvid in PILOT_IDS:return _pilot_classify(record,csvid)
 if csvid not in FOLLOWERS or record.get('layout')!='normal' or record.get('card_faces') or record.get('selected_face'):raise ValueError('whole normal life follower required')
 pin=profiles()['sources'].get(record.get('name'))
 if not pin or not exact(pin['oracle'],record) or pin['registry']['csvid']!=csvid:raise ValueError('complete pinned follower Oracle required')
 return dict(csvid=csvid,printed_cost=record['mana_cost'],kind='life_rider_'+str(csvid))
def validate_witnesses(oracle,rows):
 p=profiles()
 if set(p)!={'sources','witnesses'} or set(p['witnesses'])!=WITNESSES or {x['registry']['csvid'] for x in p['sources'].values()}!=set(MODES):raise ValueError('complete life source/witness population required')
 for name,pin in (p['sources']|p['witnesses']).items():
  row=rows.get(name,{})
  if not exact(pin['oracle'],oracle.get(name)) or not exact(pin['registry'],row) or row.get('kind')!='card' or row.get('handler') in (None,'NULL','0') or oracle[name].get('layout')!=('token' if name in TOKEN_NAMES else 'normal'):raise ValueError('life source/witness changed: '+name)
  if name in p['sources'] and row['handler']=='card_dummy':raise ValueError('implemented life primary required')
def expand(name,csvid,d,shape,chosen,rows,oracle):
 if csvid in PILOT_IDS:return _pilot_expand(name,csvid,d,shape,chosen,rows,oracle)
 validate_witnesses(oracle,rows);validate_variants(shape,chosen)
 if csvid!=shape['csvid'] or profiles()['sources'][name]['registry']['csvid']!=csvid:raise ValueError('exact follower identity required')
 result=[]
 for v in chosen:
  mode,p=v.rsplit('_',1)
  if csvid==18607 and mode=='partner_foreign' and p=='1':continue
  b=FollowerBoard(rows[name],int(p),mode,rows,oracle);b.run()
  result.append(dict(name=f'ActivatedLifeReceiptsRecipe_{csvid}_{v}',card=name,fixture='empty_main',seed=9006,setup=b.setup,steps=b.steps,
   _recipe=dict(family=FAMILY,version=2,variant=v,params=d['params'],oracle_text=d['oracle_text'],untested_components=GAPS.get(csvid,[]))))
 return result

class FollowerBoard(_PilotBoard):
 def emit(self,op,ref='',other='',prop='',*,player=0,value=0,zone=0,index=0,color=0):
  if op=='choose_done_target':self.steps.append(step(op,player=player));return
  if op in ('can_activate_linked_legacy','activate_linked_legacy'):
   self.steps.append(step(op,ref=ref,player=player,index=index,value=value));return
  if op=='choose_trigger_source':self.steps.append(step(op,ref=ref,player=player));return
  if op=='play_land':self.steps.append(step(op,ref=ref,value=value));return
  if op=='draw_step':self.steps.append(step(op,player=player));return
  super().emit(op,ref,other,prop,player=player,value=value,zone=zone,index=index,color=color)
 def witnesses(self):
  p,q,m,c=self.owner,self.foe,self.mode,self.id
  if c in (713,3449,3765,5468,6043,14859):
   if c==3765:self.add('cost','Honor of the Pure' if m=='small' else 'Glorious Anthem',q if m=='foreign_only' else p)
   elif c==6043:
    for i in range(3 if m=='four' else 4):self.add('cost'+str(i),'Woodland Changeling',q if m=='foreign' and i==3 else p,'hand' if m=='sick_cost' and i==0 else 'battlefield')
   elif c==14859:
    if m!='no_warrior':self.add('cost','Woodland Changeling',p)
   elif c==713:self.add('cost','Giant Spider',p)
   elif c==3449:self.add('cost','Grizzly Bears',q if m=='foreign_only' else p,'hand' if m=='sick_cost' else 'battlefield')
   elif m!='no_creature':self.add('cost','Giant Spider',p)
  if c in (1759,2575,4668,8250,16873):
   self.add('fighter','Woodland Changeling' if c==2575 else 'Hill Giant',q if c==16873 or c in (2575,4668) and m!='own_attack' else p)
   self.add('blocker','Giant Spider',q if self.objects['fighter']['player']==p else p)
  if c==2575 and m=='attacking':
   self.add('shield','Wrap in Vigor',q,'hand');self.add('shield_control','Murder',p,'hand');self.add('spare','Woodland Changeling',q)
  if c==4668 and m!='no_hand':self.add('discard','Forest',p,'hand')
  if c in (3139,16965):
   for i in range(3):self.add('untap'+str(i),'Twiddle',p,'hand')
  if c in (3448,8760):self.add('sliver','Woodland Changeling',q if m=='foreign' else p)
  if c in (4146,8412):
   self.add('nonwhite','Forest',p,'hand')
   if m in ('two','replay','foreign_only'):
    for i in range(2):self.add('white'+str(i),'Suntail Hawk',q if m=='foreign_only' else p,'hand')
  if c==6283:
   self.add('cost','Woodland Changeling',p);self.add('growth','Giant Growth',p,'hand')
  if c==8250 and m=='noncombat':self.add('fire',"Soul's Fire",p,'hand')
  if c==5468 and m=='tapped':self.add('tap','Twiddle',p,'hand')
  if c==5468:self.add('host','Forest',q if m=='foreign_land' else p)
  if c in (6331,8241):
   self.add('draw','Forest',p,'library')
   if c==8241 and m in ('drain','not_empty','short'):self.add('discard','Forest',p,'hand')
  if c==8716 and m!='no_hand':self.add('discard','Forest',p,'hand')
  if c==9648:self.add('host','Grizzly Bears' if m=='nonwhite' else 'Suntail Hawk',q if m=='foreign_only' else p)
  if c==9664:
   for i in range(1 if m=='one_green' else 2):self.add('green'+str(i),'Grizzly Bears',q if m=='foe_green' else p)
  if c==9879:self.add('untap','Twiddle',p,'hand')
  if c==10356:
   self.add('hit','Shock',p,'hand');self.add('hit2','Shock',q,'hand')
  if c==10358:self.add('cost','Spellbook',q if m=='foreign_artifact' else p)
  if c==11801:self.add('top','Grizzly Bears' if m=='creature' else 'Forest' if m=='land' else 'Giant Growth',p,'library')
  if c==11972 and m!='empty':self.add('grave','Giant Growth' if m=='spell' else 'Grizzly Bears',q if m=='foreign' else p,'graveyard')
  if c==12700:self.add('grave','Forest' if m=='mana' else 'Giant Growth' if m=='drain' else 'Grizzly Bears',q if m=='foreign_gain' else p,'graveyard')
  if c==14055:
   self.add('top','Forest' if m=='both_land' else 'Giant Growth',p,'library');self.add('foetop','Forest' if m in ('both_land','mixed') else 'Shock',q,'library')
  if c==16712:
   self.add('hit','Shock',p,'hand')
   if m=='twice_same':self.add('hit2','Shock',p,'hand')
   if m in ('pay','replay'):self.add('energy','Sage of Shaila\'s Claim',p,'hand')
  if c==16873:self.add('host','Grizzly Bears',q if m=='foreign_query' else p)
  if c==16873 and m=='source_removed':self.add('remove','Naturalize',p,'hand')
  if c==16887 and m in ('own_liliana','foe_liliana','short'):self.add('liliana','Liliana Vess',q if m=='foe_liliana' else p,'hand')
  if c==18607:
   for i in range(2):self.add('cost'+str(i),'Grizzly Bears',p)
   self.add('draw1','Forest',p,'library');self.add('draw2','Forest',p,'library')
   if m.startswith('partner_'):self.add('partner','Regna, the Redeemer',q if m=='partner_foreign' else p,'library')
  if c in (1759,2575,4668) and m=='expiry':self.add('untap','Twiddle',p,'hand')
 def fee(self,**colors):
  v=[0]*6
  for k,n in colors.items():v[{'C':0,'B':1,'U':2,'G':3,'R':4,'W':5}[k]]=n
  return v
 def age(self):self.go(self.foe);self.go(self.owner)
 def cid(self,ref):return self.rows[self.objects[ref]['name']]['csvid']
 def choose_sac(self,ref,actor=None):
  actor=self.owner if actor is None else actor
  if actor==0:self.emit('choose_target',ref,player=actor)
 def target_zone(self,ref,actor=None):self.emit('choose_zone_card',player=self.owner if actor is None else actor,value=self.cid(ref))
 def pending(self,ref,*,response=False,target=None):
  if self.oracle[self.objects[ref]['name']]['mana_cost']=='{0}':
   self.pool(self.owner,fund=True)
   if target:self.emit('choose_target',target,player=self.owner)
   self.emit('cast',ref,value=1);self.choices();self.emit('assert_stack',value=1);return
  if ref=='source' and self.id in (3448,8760,8099,10358,12700):
   fees={3448:self.fee(G=1,W=1),8760:self.fee(B=1,G=1),8099:self.fee(W=2),10358:self.fee(U=1,W=1),12700:self.fee(G=1)}
   self.pool(self.owner,fees[self.id],fund=True);self.emit('cast',ref,value=1);self.choices();self.emit('assert_stack',value=1);self.pool(self.owner);return
  return PaidBoard.pending(self,ref,response=response,target=target)
 def resolve_effect(self,life=None,*,stack=1,before_resolve=None):
  self.choices();self.emit('assert_stack',value=stack)
  for p in (0,1):self.emit('assert_life',player=p,value=self.life[p])
  if before_resolve:before_resolve()
  self.settle()
  if life:
   for p,n in life.items():self.life[p]+=n
 def begin(self,fee=None,*,target=None,recipient=None,tap=None,sac=None,dialog=None,discard=None,mode=None,remaining=None):
  fee=fee or [0]*6;self.pool(self.owner,fee,fund=True);self.emit('require_can_activate','source',value=1)
  if dialog is not None:self.emit('choose_dialog',player=self.owner,value=dialog)
  if discard and self.owner==0 and self.id!=4668:self.target_zone(discard)
  if recipient is not None and self.id not in (8241,16887):self.emit('choose_player',player=self.owner,value=recipient)
  if target:self.emit('choose_target',target,player=self.owner)
  if discard and self.owner==0 and self.id==4668:self.target_zone(discard)
  if sac and not(self.id in (1759,10356,16712) and sac=='source'):self.choose_sac(sac)
  self.emit('activate','source',value=1);self.pool(self.owner,remaining or [0]*6)
  if tap and tap!=sac:self.observe(tap,'tapped',1)
  if sac:self.move(sac,'graveyard')
  if discard:self.move(discard,'graveyard')
 def token(self,name,*,power,toughness,color,artifact=False,flying=False):
  ref='token_'+str(sum(o['name']==name for o in self.objects.values()));self.objects[ref]=dict(name=name,player=self.owner,zone='battlefield')
  cid=self.rows[name]['csvid'];self.emit('assert_matching_permanents',player=self.owner,index=cid,prop='power',value=power);self.emit('assert_matching_permanents',player=self.owner,index=cid,prop='toughness',value=toughness)
  self.emit('assert_matching_permanents',player=self.owner,index=cid,prop='color',value=color);self.emit('assert_matching_permanents',player=self.owner,index=cid,prop='tapped',value=0)
  self.emit('assert_matching_permanents',player=self.owner,index=cid,prop='attacking',value=0)
  self.emit('assert_matching_permanents',player=self.owner,index=cid,prop='token',value=1)
  self.emit('assert_matching_permanents',player=self.owner,index=cid,prop='artifact',value=int(artifact))
  if name!='Goat':self.emit('assert_matching_permanents',player=self.owner,index=cid,prop='subtype_'+name,value=1)
  # Flying is proved by actual ground denial and legal Reach blocking below.
  self.emit('bind_permanent_copy',ref,player=self.owner,value=cid,index=0);return ref
 def combat(self,attacker,blocker=None,*,before_damage=None,attacker_damage=None,blocker_damage=None,no_damage=False):
  active=self.objects[attacker]['player']
  if self.active!=active:self.go(active)
  self.emit('begin_attackers');self.emit('attack',attacker,value=1);self.emit('finish_attackers');self.emit('begin_blockers')
  if blocker:self.emit('block',blocker,attacker,value=1)
  self.emit('advance_combat')
  if before_damage:before_damage()
  self.emit('combat_damage');self.settle()
  if not no_damage:
   a=self.oracle[self.objects[attacker]['name']];power=int(a['power']) if attacker_damage is None else attacker_damage
   if not blocker:self.life[1-active]-=power
   else:
    b=self.oracle[self.objects[blocker]['name']];bp=int(b['power']) if blocker_damage is None else blocker_damage
    if power>=int(b['toughness']):self.move(blocker,'graveyard')
    if bp>=int(a['toughness']):self.move(attacker,'graveyard')
  self.emit('end_combat_step');self.settle()
 def real_upkeep(self,seat):
  if self.active==seat:self.go(1-seat)
  self.emit('advance_turn');self.emit('untap_step',player=seat);self.emit('upkeep_step',player=seat);self.choices();self.emit('assert_stack');self.active=seat
 def reset_tap(self,ref,n=0):
  self.pending('untap'+str(n) if 'untap'+str(n) in self.objects else 'untap',target=ref);self.emit('choose_dialog',player=self.owner,value=1);self.settle();self.move('untap'+str(n) if 'untap'+str(n) in self.objects else 'untap','graveyard');self.observe(ref,'tapped',0)
 def run(self):
  p,q,m,c=self.owner,self.foe,self.mode,self.id
  self.emit('turn',player=p);self.emit('present_ai_dialogs',value=1)
  for player in (0,1):self.pool(player,fund=True)
  self.receipt()
  if m=='countered':self.countered();return
  if c==5468 and m=='foreign_land':
   self.pool(p,cost_from_oracle(self.oracle[self.name]),fund=True);self.emit('can_cast','source',value=1);self.receipt(mana=[cost_from_oracle(self.oracle[self.name]) if x==p else [0]*6 for x in (0,1)]);return
  if c==8250 and m.startswith('forecast') or c==8250 and m=='expiry':self.paladin_hand();return
  if c in (6283,9664,9879):self.emit('play_land','source',value=1);self.move('source','battlefield');self.choices();self.emit('assert_stack')
  elif c==18607:self.play_krav()
  else:self.cast('source','battlefield',target='host' if c in (5468,16873) else None)
  if c in (2575,4146,4668,8716,8250,14055,12700) and m!='sick':self.age()
  if 'Creature' in self.oracle[self.name]['type_line']:self.stats('source',boost=int(c==3765 and self.objects['cost']['player']==p))
  self.receipt()
  actions={713:self.sac_toughness,1759:self.cone,2575:self.rashida,3139:self.bottle,3448:self.sliver,3449:self.gardens,3765:self.healer,4146:self.reveal_life,4668:self.avenger,5468:self.boneyard,6043:self.prophet,
   6283:self.sanctum,6331:self.words,8099:self.guildmage,8241:self.glee,8250:self.paladin_combat,8412:self.reveal_life,8716:self.syphon,8760:self.sliver,9648:self.mentor,9664:self.sapseep,9879:self.pasture,
   10356:self.sigil,10358:self.foundry,11801:self.satchel,11972:self.shovel,12700:self.deathrite,13541:self.scholar,14055:self.selvala,14859:self.fanatic,16712:self.machinations,16873:self.rest,16887:self.naga,16965:self.shrine,18607:self.krav}
  action=actions[c]
  if m=='replay':self.replay(action)
  else:action()

 def sac_toughness(self):
  if self.mode=='main_denied':self.denied([0]*6);return
  self.real_upkeep(self.foe if self.mode=='foe_upkeep' else self.owner)
  if self.mode=='foe_upkeep':self.denied([0]*6);return
  self.begin(sac='cost');self.resolve_effect({self.owner:4});self.receipt()
 def cone(self):
  p,m=self.owner,self.mode
  self.begin(target='fighter',tap='source',sac='source');self.resolve_effect()
  if m=='expiry':self.age()
  if m=='expiry':
   self.combat('fighter');self.receipt();return
  self.emit('begin_attackers');self.emit('attack','fighter',value=1);self.emit('finish_attackers');self.emit('begin_blockers')
  if m=='blocked':self.emit('block','blocker','fighter',value=1)
  else:self.emit('choose_dialog',player=p,value=1 if m=='decline' else 0)
  self.emit('advance_combat');self.choices()
  if m=='gain':self.life[p]+=3
  self.emit('combat_damage');self.settle()
  if m=='decline':self.life[self.foe]-=3
  elif m=='blocked':self.observe('fighter','damage',2);self.observe('blocker','damage',3)
  self.emit('end_combat_step');self.settle();self.receipt()
 def rashida(self):
  m=self.mode
  if m=='idle':self.denied([0]*6);return
  if m=='blocking':
   # A real opposing Dragon blocks the owner's attacker. The printed ability
   # accepts blocking Dragons; the legacy callback's attacking-only filter fails.
   self.emit('begin_attackers');self.emit('attack','blocker',value=1);self.emit('finish_attackers');self.emit('begin_blockers');self.emit('block','fighter','blocker',value=1);self.emit('advance_combat')
  else:
   self.go(self.foe);self.emit('begin_attackers');self.emit('attack','fighter',value=1);self.emit('finish_attackers');self.emit('begin_blockers');self.emit('advance_combat')
  if m=='sick':
   self.emit('can_activate','source',value=0);self.emit('combat_damage');self.settle();self.life[self.owner]-=2;self.emit('end_combat_step');self.settle();self.receipt();return
  if m=='attacking':
   # Real shields on both opposing Dragons. A normal destroy first consumes
   # one independent shield, proving it works; Rashida then bypasses the other.
   self.cast('shield','graveyard');self.cast('shield_control','graveyard',target='spare');self.observe('spare','in_play',1);self.observe('spare','tapped',1);self.observe('spare','damage',0)
  self.begin(target='fighter',tap='source');self.resolve_effect({self.owner:2});self.move('fighter','graveyard')
  self.emit('combat_damage');self.settle();self.emit('end_combat_step');self.settle();self.receipt()
 def bottle(self):
  n=0 if self.mode=='zero' else 2 if self.mode=='two' else 1
  self.emit('assert_counter','source',prop='elixir',value=0)
  for i in range(n):
   self.begin(self.fee(C=3),tap='source',dialog=0);self.emit('assert_counter','source',prop='elixir',value=i);self.resolve_effect();self.emit('assert_counter','source',prop='elixir',value=i+1);self.receipt();self.reset_tap('source',i)
  self.begin(tap='source',dialog=1);self.emit('assert_counter','source',prop='elixir',value=0);self.resolve_effect({self.owner:2*n});self.emit('assert_counter','source',prop='elixir',value=0);self.receipt()
 def sliver(self):
  actor=self.foe if self.mode=='foreign' else self.owner;fee=self.fee(C=2) if self.id==3448 else [0]*6
  if self.mode=='short' and self.id==3448:
   self.pool(actor,self.fee(C=1),fund=True);self.emit('can_activate_linked_legacy','source',player=actor,index=1,value=0);self.receipt(mana=[self.fee(C=1) if p==actor else [0]*6 for p in (0,1)]);return
  if self.mode=='short' and self.id==8760:
   # Sacrifice is mana-free; zero pools are a positive printed-cost control.
   fee=[0]*6
  target='source' if self.mode=='self' else 'sliver'
  self.pool(actor,fee,fund=True);self.emit('can_activate_linked_legacy','source',player=actor,index=1,value=1);self.emit('choose_target',target,player=actor)
  self.emit('activate_linked_legacy','source',player=actor,index=1,value=1);self.move(target,'graveyard');self.pool(actor);self.resolve_effect({actor:4 if self.id==3448 else 3});self.receipt()
 def gardens(self):
  if self.mode=='sick_cost':self.cast('cost','battlefield');self.observe('cost','sick',1)
  if self.mode=='foe_turn':self.go(self.foe)
  if self.mode in ('foreign_only','foe_turn'):self.denied(self.fee(C=2));return
  self.begin(self.fee(C=2),target='cost',tap='cost');self.resolve_effect({self.owner:2});self.receipt()
 def healer(self):
  if self.mode=='foreign_only':self.denied([0]*6);return
  n=2 if self.mode=='small' else 3
  self.begin(sac='cost');self.resolve_effect({self.owner:n});self.receipt()
 def reveal_life(self):
  p=self.owner;fee=self.fee(C=1) if self.id==8412 else self.fee(C=2,W=1);n=2 if self.mode in ('two','replay') else 0
  if self.mode=='short':self.denied([0]*6);return
  self.pool(p,fee,fund=True);self.emit('require_can_activate','source',value=1)
  def reveal():
   if p==0:self.emit('choose_dialog',player=0,value=0)
   if n:self.emit('choose_zone',player=0,value=-1)
  if self.id==8412:reveal()
  self.emit('activate','source',value=1);self.pool(p)
  if self.id==8412:self.move('source','graveyard')
  else:self.observe('source','tapped',1)
  self.choices();self.emit('assert_stack',value=1)
  if self.id==4146:reveal()
  self.settle();self.life[p]+=n*(3 if self.id==8412 else 2);self.receipt()
 def avenger(self):
  m=self.mode
  if m in ('idle','no_hand'):self.denied(self.fee(C=2,W=1));return
  active=self.owner if m=='own_attack' else self.foe
  if self.active!=active:self.go(active)
  self.emit('begin_attackers');self.emit('attack','fighter',value=1);self.emit('finish_attackers');self.emit('begin_blockers');self.emit('advance_combat')
  self.begin(self.fee(C=2,W=1),target='fighter',tap='source',discard='discard');self.resolve_effect({active:3});self.move('fighter','exile')
  self.emit('combat_damage');self.settle();self.emit('end_combat_step');self.settle();self.receipt()
 def boneyard(self):
  if self.mode=='no_creature':self.denied([0]*6);return
  if self.mode=='tapped':
   # The actual Forest mana action pays no hidden land-state setter.
   self.tap('host');self.denied([0]*6);return
  self.begin(sac='cost',tap='host');self.resolve_effect({self.owner:4});self.receipt()
 def prophet(self):
  if self.mode in ('four','foreign'):self.denied([0]*6);return
  if self.mode=='sick_cost':self.cast('cost0','battlefield');self.observe('cost0','sick',1)
  self.emit('require_can_activate','source',value=1)
  for ref in ('source','cost0','cost1','cost2','cost3'):self.emit('choose_target',ref,player=self.owner)
  self.emit('activate','source',value=1)
  for ref in ('source','cost0','cost1','cost2','cost3'):self.observe(ref,'tapped',1)
  self.resolve_effect({self.owner:10});self.receipt()
 def sanctum(self):
  if self.mode=='mana':
   self.emit('choose_dialog',player=self.owner,value=0);self.emit('activate','source',value=1);self.emit('assert_stack');self.observe('source','tapped',1);self.choices();self.receipt(mana=[self.fee(C=1) if p==self.owner else [0]*6 for p in (0,1)]);return
  self.cast('growth','graveyard',target='cost');self.observe('cost','power',5);self.observe('cost','toughness',5)
  loss=self.mode in ('loss','own_loss');target=self.owner if self.mode=='own_loss' else self.foe
  self.pool(self.owner,self.fee(**({'B':1} if loss else {'W':1})),fund=True);self.emit('require_can_activate','source',value=1);self.emit('choose_dialog',player=self.owner,value=2 if loss else 1)
  if loss:self.emit('choose_player',player=self.owner,value=target)
  self.choose_sac('cost');self.emit('activate','source',value=1);self.move('cost','graveyard');self.pool(self.owner);self.observe('source','tapped',1)
  self.resolve_effect({target:-5} if loss else {self.owner:5});self.receipt()
 def words(self):
  if self.mode!='unarmed_draw':
   if self.mode=='foe_turn':self.go(self.foe)
   self.denied(self.fee(C=1),expected=1);return
  self.real_upkeep(self.owner);self.emit('draw_step',player=self.owner);self.move('draw','hand');self.choices();self.receipt()
 def guildmage(self):
  m=self.mode
  if m=='short':self.denied(self.fee(W=1));return
  loss=m=='all_loss';target=self.foe if m=='foreign' else self.owner
  self.begin(self.fee(C=2,**({'B':1} if loss else {'W':1})),recipient=None if loss else target)
  self.resolve_effect({0:-1,1:-1} if loss else {target:1});self.receipt()
 def glee(self):
  p=self.owner;m=self.mode
  if m=='short':self.denied(self.fee(B=1));return
  if m=='not_empty':self.denied(self.fee(C=1));return
  if m=='drain':
   self.begin(self.fee(C=2,B=1),recipient=self.foe,discard='discard');self.resolve_effect({p:1,self.foe:-1});self.receipt();return
  self.pool(p,self.fee(C=1),fund=True);self.emit('require_can_activate','source',value=1);self.emit('activate','source',value=1);self.life[p]-=2;self.pool(p);self.emit('assert_life',player=p,value=self.life[p]);self.resolve_effect();self.move('draw','hand');self.receipt()
 def paladin_hand(self):
  p,q,m=self.owner,self.foe,self.mode
  if m!='forecast_main':self.real_upkeep(p)
  fee=self.fee(C=1,W=1);self.pool(p,fee,fund=True);self.emit('can_activate_hand','source',value=int(m!='forecast_main'))
  if m=='forecast_main':self.receipt(mana=[fee if x==p else [0]*6 for x in (0,1)]);return
  self.emit('choose_dialog',player=p,value=1);self.emit('choose_target','fighter',player=p);self.emit('activate_hand','source',value=1);self.pool(p);self.resolve_effect();self.observe('source','in_hand',1)
  if m=='forecast_once':
   self.pool(p,fee,fund=True);self.emit('can_activate_hand','source',value=0);self.receipt(mana=[fee if x==p else [0]*6 for x in (0,1)]);return
  self.emit('turn',player=p)
  if m=='expiry':self.go(q);self.go(p)
  self.combat('fighter');self.life[p]+=0 if m=='expiry' else 3;self.receipt()
 def paladin_combat(self):
  if self.mode=='combat':self.combat('source');self.life[self.owner]+=3;self.receipt();return
  self.pool(self.owner,cost_from_oracle(self.oracle['Soul\'s Fire']),fund=True);self.emit('choose_target','source',player=self.owner);self.emit('choose_player',player=self.owner,value=self.foe);self.emit('cast','fire',value=1);self.pool(self.owner);self.settle();self.move('fire','graveyard');self.life[self.owner]+=3;self.life[self.foe]-=3;self.receipt()
 def syphon(self):
  if self.mode in ('sick','no_hand'):self.denied(self.fee(C=2,B=1));return
  self.begin(self.fee(C=2,B=1),tap='source',discard='discard');self.resolve_effect({self.owner:2,self.foe:-2});self.receipt()
 def mentor(self):
  if self.mode=='self':self.age();target='source'
  else:target='host'
  if self.mode in ('foreign_only','nonwhite'):self.denied([0]*6);return
  self.begin(target=target,tap=target);self.resolve_effect({self.owner:1});self.receipt()
 def sapseep(self):
  self.observe('source','tapped',1);self.age();self.observe('source','tapped',0)
  life=self.mode=='life';fee=self.fee(G=2) if life else [0]*6;self.pool(self.owner,fee,fund=True)
  if life and self.owner==0:self.emit('choose_dialog',player=self.owner,value=1)
  self.emit('activate','source',value=1);self.observe('source','tapped',1)
  if life:
   self.emit('assert_stack',value=1);self.pool(self.owner,self.fee(G=1));self.settle();self.life[self.owner]+=1;remaining=self.fee(G=1)
  else:self.emit('assert_stack');remaining=self.fee(G=1)
  self.choices();self.receipt(mana=[remaining if p==self.owner else [0]*6 for p in (0,1)])
 def pasture(self):
  p=self.owner;m=self.mode
  if m=='mana':
   self.emit('choose_dialog',player=p,value=0);self.emit('activate','source',value=1);self.emit('assert_stack');self.choices();self.receipt(mana=[self.fee(C=1) if x==p else [0]*6 for x in (0,1)]);return
  if m in ('make_goat','sac_goat'):
   self.begin(self.fee(C=5),dialog=1,tap='source',remaining=self.fee(C=1));self.pool(p,self.fee(C=1));self.resolve_effect();ref=self.token('Goat',power=0,toughness=1,color=32)
   self.pool(p,fund=True)
   self.reset_tap('source')
   # Goat has no named subtype observer. This normal activation-target probe
   # snapshots and calls the actual sacrifice-Goats validator after real untap.
   self.emit('probe_activation_target','source',ref,index=2,value=1)
   if m=='make_goat':self.receipt();return
   self.emit('choose_dialog',player=p,value=2);self.emit('choose_target',ref,player=p);self.emit('choose_color',player=p,value=3);self.emit('activate','source',value=1);self.move(ref,'gone');self.life[p]+=1
  else:
   self.emit('choose_dialog',player=p,value=2);self.emit('activate','source',value=1)
  self.emit('assert_stack');self.choices();self.receipt(mana=[self.fee(G=int(m=='sac_goat')) if x==p else [0]*6 for x in (0,1)])
 def sigil(self):
  if self.mode in ('both','own','replay'):self.hit()
  if self.mode in ('both','foreign','replay'):self.hit('hit2',recipient=self.foe)
  gain=4 if self.mode in ('both','replay') else 2;self.begin(sac='source',tap='source');self.resolve_effect({self.owner:gain});self.receipt()
 def foundry(self):
  if self.mode=='short':self.denied([0]*6);return
  # Foreign artifact is not a cost option, but sacrificing the Foundry itself is
  # still legal; distinguish that exact source cost rather than deny everything.
  sac='source' if self.mode in ('self','foreign_artifact') else 'cost'
  self.begin(self.fee(C=1),sac=sac);self.resolve_effect({self.owner:1});ref=self.token('Thopter',power=1,toughness=1,color=4,artifact=True,flying=True);self.receipt()
  self.age();self.combat(ref);self.receipt()
 def satchel(self):
  m=self.mode;self.begin(self.fee(C=2),tap='source');self.resolve_effect(before_resolve=lambda:self.emit('choose_zone',player=0,value=-1))
  if m=='creature':self.token('Saproling',power=1,toughness=1,color=8)
  elif m=='land':
   self.move('top','battlefield');self.emit('bind_permanent','land',player=self.owner,value=self.cid('top'),index=-1);self.emit('activate','land',value=1);self.emit('assert_stack');self.choices();self.receipt(mana=[self.fee(G=1) if p==self.owner else [0]*6 for p in (0,1)]);return
  else:self.life[self.owner]+=2
  self.receipt()
 def shovel(self):
  target=self.foe if self.mode=='foreign' else self.owner
  self.begin(self.fee(C=2),recipient=target,tap='source')
  self.resolve_effect({self.owner:2} if self.mode in ('creature','foreign') else None,before_resolve=(lambda:self.target_zone('grave',actor=target)) if self.mode!='empty' else None)
  if self.mode!='empty':self.move('grave','exile')
  self.receipt()
 def deathrite(self):
  p,m=self.owner,self.mode
  if m=='sick':self.denied(self.fee(G=1));return
  choice=0 if m=='mana' else 1 if m=='drain' else 2;fee=self.fee(B=1) if m=='drain' else self.fee(G=1) if choice==2 else [0]*6
  self.pool(p,fee,fund=True);self.emit('require_can_activate','source',value=1);self.emit('choose_dialog',player=p,value=choice);self.target_zone('grave');self.emit('activate','source',value=1);self.pool(p);self.observe('source','tapped',1)
  self.resolve_effect({self.foe:-2} if m=='drain' else {p:2} if choice==2 else None,before_resolve=(lambda:self.emit('choose_color',player=p,value=2)) if m=='mana' else None);self.move('grave','exile');self.receipt(mana=[self.fee(U=1) if x==p and m=='mana' else [0]*6 for x in (0,1)])
 def scholar(self):
  if self.mode in ('short','wrong_color'):self.denied(self.fee(C=2) if self.mode=='short' else self.fee(C=2,W=1));return
  for i in range(2 if self.mode=='repeat' else 1):self.begin(self.fee(C=2,B=1));self.resolve_effect({self.owner:1,self.foe:-1});self.receipt()
 def selvala(self):
  p=self.owner
  if self.mode=='sick':self.denied([0]*6);return
  n=0 if self.mode=='both_land' else 1 if self.mode=='mixed' else 2
  self.emit('require_can_activate','source',value=1)
  for viewer in (0,1,1,0):self.emit('choose_zone',player=viewer,value=-1)
  self.emit('activate','source',value=1)
  # The generic driver leaves Selvala's native proxy pending: her callback
  # produces mana only on RESOLVE_ACTIVATION, after the immediate-marker check.
  # Resolve actual production transport; do not claim immediate/no-stack timing.
  self.emit('resolve');self.emit('refresh')
  self.choices();self.emit('assert_stack');self.life[p]+=n;self.move('top','hand');self.move('foetop','hand');self.observe('source','tapped',1)
  self.receipt(mana=[self.fee(G=n) if x==p else [0]*6 for x in (0,1)])
 def fanatic(self):
  if self.mode in ('short','no_warrior'):self.denied(self.fee(B=1) if self.mode=='short' else self.fee(C=1,B=1));return
  p=self.owner;target=p if self.mode=='own' else self.foe;self.pool(p,self.fee(C=1,B=1),fund=True);self.emit('require_can_activate','source',value=1);self.choose_sac('cost');self.emit('choose_player',player=p,value=target);self.emit('activate','source',value=1);self.move('cost','graveyard');self.pool(p)
  delta={p:2};delta[target]=delta.get(target,0)-2;self.resolve_effect(delta);self.receipt()
 def machinations(self):
  p=self.owner;m=self.mode
  if m in ('pay','replay'):
   self.cast('energy','battlefield');self.emit('assert_energy',player=p,value=2);self.begin(sac='source');self.emit('assert_energy',player=p,value=0);self.resolve_effect({p:3,self.foe:-3});self.receipt();return
  if m=='short':self.emit('can_activate','source',value=0);self.emit('assert_energy',player=p,value=0);self.receipt();return
  self.hit(recipient=self.foe if m=='opponent_only' else p);self.emit('assert_energy',player=p,value=0 if m=='opponent_only' else 1)
  if m=='twice_same':self.hit('hit2');self.emit('assert_energy',player=p,value=1)
  self.receipt()
 def rest(self):
  p=self.owner;m=self.mode
  if m=='foreign_query':
   fee=self.fee(C=2);self.pool(self.foe,fee,fund=True);self.emit('can_activate','source',value=1);self.receipt(mana=[fee if x==self.foe else [0]*6 for x in (0,1)]);return
  if m=='source_removed':
   self.cast('remove','graveyard',target='source');self.move('source','graveyard');self.emit('begin_attackers');self.emit('attack','host',value=1);self.emit('finish_attackers');self.emit('begin_blockers');self.emit('advance_combat');self.emit('combat_damage');self.settle();self.life[self.foe]-=2;self.emit('end_combat_step');self.settle();self.receipt();return
  if m=='attack_block':
   self.emit('begin_attackers');self.emit('attack','host',value=0);self.emit('finish_attackers');self.emit('begin_blockers');self.emit('advance_combat');self.emit('combat_damage');self.settle();self.emit('end_combat_step');self.settle();self.go(self.foe)
   self.emit('begin_attackers');self.emit('attack','fighter',value=1);self.emit('finish_attackers');self.emit('begin_blockers');self.emit('block','host','fighter',value=0);self.emit('advance_combat');self.emit('combat_damage');self.settle();self.life[p]-=3;self.emit('end_combat_step');self.settle();self.receipt();return
  self.pool(p,self.fee(C=2),fund=True);self.emit('require_can_activate','source',value=1);self.emit('activate','source',value=1);self.pool(p);self.move('host','graveyard');self.move('source','graveyard');self.resolve_effect({p:2});self.receipt()
 def naga(self):
  if 'liliana' in self.objects:
   seat=self.objects['liliana']['player']
   if self.active!=seat:self.go(seat)
   self.cast('liliana','battlefield');self.emit('assert_counter','liliana',prop='loyalty',value=5)
   if self.active!=self.owner:self.go(self.owner)
  if self.mode in ('none','foe_liliana','short'):self.denied(self.fee(C=2,B=1) if self.mode=='short' else self.fee(C=3,B=1));return
  self.begin(self.fee(C=3,B=1),recipient=self.foe);self.resolve_effect({self.owner:2,self.foe:-2});self.receipt()
 def shrine(self):
  if self.mode=='short':self.denied([0]*6);return
  n=3 if self.mode=='threshold' else 1
  for i in range(n):
   self.begin(self.fee(C=1),tap='source');self.resolve_effect({self.owner:1});self.receipt()
   if i<n-1:self.age()
  if n==3:
   self.age();self.pool(self.owner,fund=True);self.emit('require_can_activate','source',value=1)
   if self.owner==0:self.emit('choose_dialog',player=0,value=1)
   self.emit('activate','source',value=1);self.observe('source','tapped',1);self.resolve_effect({self.owner:2});self.receipt()
 def play_krav(self):
  self.pending('source')
  if self.owner==0:self.emit('choose_trigger','source',player=0)
  if self.mode=='partner_own':self.target_zone('partner')
  else:self.emit('choose_zone',player=self.owner,value=-1)
  if self.mode=='partner_foreign':
   # Accepted human optional trigger must expose the mandatory target-player
   # choice. Keep this real expected offer as an ordinary unused-intent receipt.
   self.emit('choose_player',player=0,value=self.foe)
  self.settle()
  if self.mode=='partner_own':self.move('partner','hand')
  self.move('source','battlefield')
 def krav(self):
  if self.mode.startswith('partner_'):self.receipt();return
  p=self.owner;n=2 if self.mode=='two' else 0 if self.mode=='zero' else 1
  self.pool(p,self.fee(B=1),fund=True);self.emit('require_can_activate','source',value=1);self.emit('choose_player',player=p,value=p)
  for i in range(n):self.emit('choose_target','cost'+str(i),player=p)
  self.emit('choose_done_target',player=p);self.emit('activate','source',value=1);self.pool(p)
  for i in range(n):self.move('cost'+str(i),'graveyard')
  self.resolve_effect({p:n})
  for ref in ('draw1','draw2')[:n]:self.move(ref,'hand')
  self.emit('assert_counter','source',prop='plus1',value=n);self.observe('source','power',3+n);self.observe('source','toughness',3+n);self.receipt()

# Correct coverage descriptions supersede the old immediate-resolution claim.
GAPS[9879]=['Named Goat-subtype introspection is unsupported. The actual sacrifice-Goats target validator after real untap proves the created Goat qualifies; all other token traits and actual sacrifice/mana/life receipts remain covered.']
GAPS[14055]=['The printed nontargeting mana ability resolves immediately. The generic test driver leaves its proxy pending; actual resolve transport completes it before effect receipts. Immediate/no-stack timing and use inside another spell payment window remain unproven.']


# Remaining-capture fixtures: preserve every accepted pilot/pass body.
_captured_witnesses=FollowerBoard.witnesses
def _remaining_witnesses(self):
 _captured_witnesses(self)
 def remove(ref):
  self.setup=[o for o in self.setup if o['ref']!=ref];self.objects.pop(ref)
 if self.id==10358:
  if self.mode=='self':remove('cost')
  if self.mode!='short':
   self.add('ground','Grizzly Bears',self.foe);self.add('reach','Giant Spider',self.foe)
 if self.id==16712 and self.mode in ('pay','replay'):
  # Sage's production callback grants3 despite pinned Oracle2. Servant's real
  # entry grants exactly2; never normalize the correct energy expectation.
  self.objects['energy']['name']='Servant of the Conduit'
  for item in self.setup:
   if item['ref']=='energy':item['name']='Servant of the Conduit'
 if self.id==18607 and self.owner==1 and self.mode in ('one','two','zero'):
  n=2 if self.mode=='two' else 0 if self.mode=='zero' else 1
  for i in range(n,2):remove('cost'+str(i))
  self.add('suit','Assault Suit',self.owner,'hand')
FollowerBoard.witnesses=_remaining_witnesses

def _remaining_foundry(self):
 if self.mode=='short':self.denied([0]*6);return
 sac='source' if self.mode in ('self','foreign_artifact') else 'cost'
 self.begin(self.fee(C=1),sac=sac);self.resolve_effect({self.owner:1})
 ref=self.token('Thopter',power=1,toughness=1,color=4,artifact=True,flying=True);self.receipt();self.age()
 # Retain actual unblocked hit/life receipts, with a legal attempted ground
 # block that must fail for Flying. No unsupported named flying observer.
 self.emit('begin_attackers');self.emit('attack',ref,value=1);self.emit('finish_attackers');self.emit('begin_blockers');self.emit('block','ground',ref,value=0)
 self.emit('advance_combat');self.emit('combat_damage');self.settle();self.life[self.foe]-=1;self.emit('end_combat_step');self.settle();self.receipt()
 # A second real combat proves Reach can block, distinguishing Flying from
 # an unqualified cannot-be-blocked effect. The token dies and then ceases.
 self.age();self.emit('begin_attackers');self.emit('attack',ref,value=1);self.emit('finish_attackers');self.emit('begin_blockers');self.emit('block','reach',ref,value=1)
 self.emit('advance_combat');self.emit('combat_damage');self.settle();self.move(ref,'gone');self.observe('reach','damage',1);self.emit('end_combat_step');self.settle();self.receipt()
FollowerBoard.foundry=_remaining_foundry

_captured_krav=FollowerBoard.krav
def _remaining_krav(self):
 if self.owner!=1 or self.mode not in ('one','two','zero'):return _captured_krav(self)
 p=self.owner;n=2 if self.mode=='two' else 0 if self.mode=='zero' else 1
 # Use real paid Equipment to exclude Krav from the legal sacrifice set.
 # ExactlyN other creatures remain, so no unoffered AI identity/Done is forced.
 # No opponent upkeep is visited while the Suit is attached.
 self.cast('suit','battlefield');self.pool(p,self.fee(C=3),fund=True);self.emit('choose_target','source',player=p);self.emit('activate','suit',value=1);self.pool(p);self.resolve_effect();self.stats('source',boost=2)
 self.pool(p,self.fee(B=1),fund=True);self.emit('require_can_activate','source',value=1);self.emit('choose_player',player=p,value=p);self.emit('activate','source',value=1);self.pool(p)
 for i in range(n):self.move('cost'+str(i),'graveyard')
 self.observe('source','in_play',1);self.resolve_effect({p:n})
 for ref in ('draw1','draw2')[:n]:self.move(ref,'hand')
 self.emit('assert_counter','source',prop='plus1',value=n);self.stats('source',boost=2+n);self.receipt()
FollowerBoard.krav=_remaining_krav

_captured_expand=expand
def expand(name,csvid,d,shape,chosen,rows,oracle):
 result=_captured_expand(name,csvid,d,shape,chosen,rows,oracle)
 for case in result:
  if csvid==18607 and case['_recipe']['variant'] in ('one_1','two_1','zero_1'):
   case['_recipe']['untested_components']=case['_recipe']['untested_components']+['AI variable-sacrifice selection does not expose a manual stop. A real paid Assault Suit prevents sacrificing Krav and exactlyN other creatures define the bounded automatic cost set; no AI selector identity or Done input is forced. AI decline preference is not a rules expectation.']
 return result
