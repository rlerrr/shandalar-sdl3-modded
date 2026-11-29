"""Discard X through actual paid spell callbacks; expectations follow whole Oracle."""
from functools import lru_cache
from pathlib import Path
import json
from death_counter_trigger_recipes import exact
from spell_additional_payment_effects_recipes import Board as PaidBoard,action as inherited_action,TOKEN_NAMES
from upkeep_mandatory_payments_recipes import ZERO,ZONES
from activated_graveyard_retrieval_recipes import setup_record
from recipes import cost_from_oracle
FAMILY='discard_x_spell_payments';PREFIX='DiscardXSpellPaymentsRecipe';SEED=9013
PROFILE=Path(__file__).with_name('data')/'discard_x_spell_payments_wave9_profiles.json'
FIRE,NOST,VENG,EARTH,SICK,WRATH=2974,5848,5896,3265,5876,16160
SOURCES={FIRE:'weatherlight.c',NOST:'torment.c',VENG:'torment.c',EARTH:'tempest.c',SICK:'torment.c',WRATH:'eldritch_moon.c'}
MODES={FIRE:('one','two','zero','walker','both_players','countered','partial_invalid','stop_one'),NOST:('one','two','zero','land_target','countered','all_invalid','stop_one'),VENG:('one','two','zero','nonattacker_survives','target_bounced','countered','zero_no_attack'),EARTH:('one','two','zero','wrong_type','countered','indestructible','own_target'),SICK:('one','two','zero','prevented','indestructible','countered'),WRATH:('sum','one','zero_mv','countered','zero_boundary','types')}
HUMAN_ONLY={(FIRE,'stop_one')}
GAPS={str(FIRE):['AI can lawfully choose which cards to discard: full-cost hands are exhausted. Only human0 tests stopping with a distinct spare card, using actual discard_policy1.'],str(NOST):['Targets are chosen from the pre-cast graveyard, before mandatory additional discard; actual Crypt invalidation and independent Counterspell retain the cost.'],str(VENG):['Attacking state comes from real mature attackers and completed declarations; real Unsummon invalidates a declared attacker. The original Reconnaissance still-in-play removal draft is held because that witness has no record in pinned Oracle. Generic target admission is not asserted as a custom attacking predicate.'],str(EARTH):['The callback chooses target count and separately charges generic X; no guessed X menu. Wrong-type cost is a positive mixed-hand scene with actual search eligibility enabled.'],str(SICK):['The native number dialog chooses actual mandatory discard count; damage to each player and creature has exact independent receipts, including prevention and indestructibility.'],str(WRATH):['Discard2 with only1 target remains explicitly held: existing callback derives discard count from selected targets and exposes no independent X/discard request. Equal-count actual casts still retain the correct sum-of-mana-values expectations. Legal zero-discard is tested only at the real cast/pending boundary.']}
@lru_cache(maxsize=1)
def profiles():return json.loads(PROFILE.read_bytes())
def classify(record,cid):
 pin=profiles()['sources'].get(record.get('name',''))
 if cid not in SOURCES or not pin or pin['registry']['csvid']!=cid or not exact(record,pin['oracle']):raise ValueError('whole pinned discard-X card required')
 return dict(csvid=cid,printed_cost=record['mana_cost'],payment=cost_from_oracle(dict(record,mana_cost=record['mana_cost'].replace('{X}',''))),oracle_text=record['oracle_text'],keywords=record.get('keywords',[]))
def variants(s):return [m+'_'+str(p) for m in MODES[s['csvid']] for p in (0,1) if not(p==1 and (s['csvid'],m) in HUMAN_ONLY)]
def require_variants(s,v):
 if not exact(v,variants(s)):raise ValueError('complete reviewed variants required')
def spec(d,record):
 pin=profiles()['sources'].get(record.get('name','')) if record else None
 if not pin:raise ValueError('pinned source required')
 s=classify(record,pin['registry']['csvid'])
 if d.get('family')!=FAMILY or type(d.get('version')) is not int or d['version']!=2 or not exact(d.get('params'),s) or d.get('oracle_text')!=record['oracle_text']:raise ValueError('exact version2 whole card required')
 require_variants(s,d.get('variants'));return dict(s,family=FAMILY)
def validate_witnesses(oracle,rows):
 pins=profiles()
 if set(pins)!={'sources','witnesses','runtime_tokens'} or set(SOURCES)!={v['registry']['csvid'] for v in pins['sources'].values()}:raise ValueError('complete profile required')
 for n,v in (pins['sources']|pins['witnesses']).items():
  if not exact(v,dict(oracle=oracle.get(n),registry=rows.get(n))) or v['registry']['kind']!='card' or oracle[n]['layout']!='normal':raise ValueError('source/witness drift: '+n)
  if n in pins['sources']:classify(oracle[n],v['registry']['csvid'])
 if set(pins['runtime_tokens'])!=TOKEN_NAMES or any(not exact(rows.get(n),v['registry']) for n,v in pins['runtime_tokens'].items()):raise ValueError('zero-token compatibility identity changed')
def action(s,zones):
 if s[0]=='activate_response':return dict(op=s[0],ref=s[1],value=s[5])
 return inherited_action(s,zones)
class Board(PaidBoard):
 def build(self):
  c,m,p,q=self.csvid,self.mode,self.owner,self.foe;self.pay_refs=[];self.targets=[];self.attacked=[];self.x=0;self.amount=0
  if m=='countered':self.add('counter','Counterspell',q,'hand')
  if c==FIRE:
   self.x=0 if m=='zero' else 2 if m in ('two','both_players','partial_invalid') else 1
   if m=='walker':self.add('walker','Jace Beleren',q,'battlefield');self.loyalty['walker']=3;self.targets=['walker']
   else:
    self.targets=['foe'] if self.x else []
    if m in ('two','partial_invalid'):self.add('victim','Wall of Stone',q,'battlefield');self.targets+=['victim']
    if m=='both_players':self.targets+=['self']
   if m=='partial_invalid':self.add('bounce','Unsummon',q,'hand')
   pays=['Forest','Island'] if self.x==2 or m=='stop_one' else ['Forest']*self.x
  elif c==NOST:
   self.x=0 if m=='zero' else 2 if m=='two' else 1
   self.add('old_creature','Grizzly Bears',p,'graveyard');self.add('old_land','Forest',p,'graveyard');self.targets=[] if self.x==0 else ['old_creature','old_land'] if self.x==2 else ['old_land'] if m=='land_target' else ['old_creature']
   if m=='all_invalid':self.add('crypt',"Tormod's Crypt",q,'battlefield')
   pays=['Island']*(2 if m=='stop_one' else self.x)
  elif c==VENG:
   self.x=0 if m in ('zero','zero_no_attack') else 2 if m=='two' else 1
   if m!='zero_no_attack':
    self.add('attacker0','Grizzly Bears',q,'battlefield');self.attacked=['attacker0'];self.targets=[] if self.x==0 else ['attacker0']
    if m=='two':self.add('attacker1','Squire',q,'battlefield');self.attacked+=['attacker1'];self.targets+=['attacker1']
    if m=='nonattacker_survives':self.add('nonattacker','Suntail Hawk',q,'battlefield')
   if m=='target_bounced':self.add('bounce','Unsummon',q,'hand')
   pays=['Island']*(1 if m=='zero' else self.x)
  elif c==EARTH:
   self.x=0 if m=='zero' else 2 if m=='two' else 1
   self.add('land0','Darksteel Citadel' if m=='indestructible' else 'Forest',p if m=='own_target' else q,'battlefield');self.targets=[] if self.x==0 else ['land0']
   if m=='two':self.add('land1','Island',q,'battlefield');self.targets+=['land1']
   if m=='wrong_type':self.add('not_land','Spellbook',p,'hand')
   pays=['Forest']*self.x
  elif c==SICK:
   self.x=0 if m=='zero' else 1 if m in ('one','countered') else 2
   self.add('own','Squire',p,'battlefield');self.add('foe_small','Grizzly Bears',q,'battlefield');self.add('wall','Wall of Stone',q,'battlefield')
   if m=='prevented':self.add('armor',"Urza's Armor",q,'battlefield')
   if m=='indestructible':self.add('indestructible','Darksteel Myr',q,'battlefield')
   pays=['Forest','Island'][:self.x]
  else:
   self.x=0 if m=='zero_boundary' else 2 if m in ('sum','countered','types') else 1
   if m=='types':
    self.add('own','Grizzly Bears',p,'battlefield');self.add('indestructible','Darksteel Myr',q,'battlefield');self.targets=['own','indestructible'];pays=['Shock','Grizzly Bears']
   else:
    self.add('wall','Wall of Stone',q,'battlefield');self.targets=[] if self.x==0 else ['wall']
    if self.x==2:self.add('walker','Jace Beleren',q,'battlefield');self.loyalty['walker']=3;self.targets+=['walker']
    pays=['Grizzly Bears','Scaled Wurm'] if self.x==2 else ['Forest'] if m=='zero_mv' else ['Grizzly Bears']*self.x
   self.amount=sum(sum(cost_from_oracle(self.oracle[n])) if self.oracle[n].get('mana_cost') else 0 for n in pays)
  for i,n in enumerate(pays):r='payment'+str(i);self.add(r,n,p,'hand');self.pay_refs.append(r)
 def fee(self):
  result=list(classify(self.oracle[self.name],self.csvid)['payment'])
  if self.csvid==EARTH:result[0]+=self.x
  return result
 def begin(self):
  for p in (0,1):self.fund(p,ZERO)
  self.current=self.foe if self.csvid==VENG else self.owner;self.emit('turn',player=self.current);self.emit('present_ai_dialogs',value=1);self.emit('discard_policy',value=1);self.state()
 def prepare_attackers(self):
  if not self.attacked:return
  for _ in range(2):
   for p in (0,1):self.fund(p,ZERO)
   self.emit('advance_turn');self.current=1-self.current;self.emit('untap_step',player=self.current)
  self.emit('turn',player=self.foe);self.emit('begin_attackers')
  for r in self.attacked:self.emit('attack',ref=r,value=1);self.tapped[r]=True
  self.emit('finish_attackers');self.finish()
  for r in self.attacked:self.observe(r,'attacking',1)
  if 'nonattacker' in self.objects:self.observe('nonattacker','attacking',0)
  self.state()
 def inputs(self):
  c,m,p=self.csvid,self.mode,self.owner
  if c==SICK:self.emit('choose_number',player=p,value=self.x)
  elif c==NOST:
   for r in self.targets:self.emit('choose_zone_card',player=p,value=self.rows[self.objects[r]['name']]['csvid'])
   if m=='stop_one':self.emit('choose_zone',player=p,value=-1)
  else:
   for r in self.targets:
    if r in ('foe','self'):self.emit('choose_player',player=p,value=self.foe if r=='foe' else p)
    else:self.emit('choose_target',ref=r,player=p)
   if (c==FIRE and m=='stop_one') or (c==VENG and m=='zero'):self.emit('choose_done_target',player=p)
   if c==EARTH:
    for r in self.pay_refs:self.emit('choose_zone_card',player=p,value=self.rows[self.objects[r]['name']]['csvid'])
 def costs(self):
  for r in self.pay_refs[:self.x]:self.move(r,'graveyard')
 def hit(self,r,n):
  if r=='foe':self.life[self.foe]-=n;return
  if r=='self':self.life[self.owner]-=n;return
  if r in self.loyalty:
   self.loyalty[r]-=n
   if self.loyalty[r]<=0:self.loyalty.pop(r);self.move(r,'graveyard')
  else:
   self.damage[r]=self.damage.get(r,0)+n
   rec=self.oracle[self.objects[r]['name']]
   if self.damage[r]>=int(rec['toughness']) and 'Indestructible' not in rec.get('keywords',[]):self.move(r,'graveyard')
 def effects(self):
  c,m,p=self.csvid,self.mode,self.owner
  if c==FIRE:
   for r in self.targets:
    if m!='partial_invalid' or r!='victim':self.hit(r,self.x)
  elif c==NOST:
   if m!='all_invalid':
    for r in self.targets:self.move(r,'hand')
  elif c==VENG:
   if m!='target_bounced':
    for r in self.targets:self.move(r,'exile')
  elif c==EARTH:
   for r in self.targets:
    if 'Indestructible' not in self.oracle[self.objects[r]['name']].get('keywords',[]):self.move(r,'graveyard')
  elif c==SICK:
   self.life[p]-=self.x;self.life[self.foe]-=max(0,self.x-(1 if m=='prevented' else 0))
   for r in ('own','foe_small','wall','indestructible'):
    if r in self.objects:self.hit(r,self.x)
  else:
   for r in self.targets:self.hit(r,self.amount)
 def play(self):
  c,m,p,q=self.csvid,self.mode,self.owner,self.foe;self.fund(p,self.fee())
  if c==EARTH and m=='wrong_type':self.emit('observe_search_filters',value=1)
  self.inputs();self.emit('cast',ref='source',value=1);self.pools[p]=list(ZERO);self.move('source','pending');self.costs();self.emit('assert_stack',value=1);self.observe('source','in_hand',0);self.state()
  if c==EARTH and m=='wrong_type':
   self.emit('assert_offered_legal_card',player=p,index=self.rows['Forest']['csvid'],value=1);self.emit('assert_offered_legal_card',player=p,index=self.rows['Spellbook']['csvid'],value=0)
  if (c==VENG and m=='zero_no_attack') or (c==EARTH and m=='zero') or (c==WRATH and m=='zero_boundary'):return
  self.emit('announce_spell',ref='source')
  if m=='countered':
   self.fund(q,[0,0,2,0,0,0]);self.emit('cast_response',ref='counter',value=1);self.pools[q]=list(ZERO);self.emit('resolve_response');self.emit('refresh');self.move('counter','graveyard')
  elif c==FIRE and m=='partial_invalid':
   self.fund(q,[0,0,1,0,0,0]);self.emit('choose_target',ref='victim',player=q);self.emit('cast_response',ref='bounce',value=1);self.pools[q]=list(ZERO);self.emit('resolve_response');self.emit('refresh');self.move('bounce','graveyard');self.move('victim','hand');self.effects()
  elif c==NOST and m=='all_invalid':
   self.emit('choose_player',player=q,value=p);self.emit('activate_response',ref='crypt',value=1);self.emit('resolve_response');self.emit('refresh');self.move('crypt','graveyard')
   for r,o in self.objects.items():
    if o['player']==p and o['zone']=='graveyard':self.move(r,'exile')
  elif c==VENG and m=='target_bounced':
   self.fund(q,[0,0,1,0,0,0]);self.emit('choose_target',ref='attacker0',player=q);self.emit('cast_response',ref='bounce',value=1);self.pools[q]=list(ZERO);self.emit('resolve_response');self.emit('refresh');self.move('bounce','graveyard');self.move('attacker0','hand')
  else:self.finish();self.effects()
  self.move('source','exile' if c==NOST and m not in ('countered','all_invalid') else 'graveyard');self.emit('assert_stack',value=0);self.state()
 def run(self):
  self.begin()
  if self.csvid==VENG:self.prepare_attackers()
  self.play()
  if self.mode==MODES[self.csvid][0] and self.owner==0:
   run=list(self.steps);blank=('','','',0,0,0,0,0);self.steps=[('capture',*blank),*run,('record_state',*blank),('restore',*blank),*run,('assert_recorded_state',*blank)]
def trial(cid,name,variant,rows,oracle):
 mode,p=variant.rsplit('_',1);b=Board(cid,name,mode,int(p),rows,oracle);b.run();return b
def expand(name,cid,d,s,v,rows,oracle):
 require_variants(s,v);validate_witnesses(oracle,rows);zones={k:n for n,k in ZONES.items()};names={r['csvid']:n for n,r in rows.items()};out=[]
 for variant in v:
  b=trial(cid,name,variant,rows,oracle);out.append(dict(name=f'{PREFIX}_{cid}_{variant}',card=name,fixture='empty_main',seed=SEED,setup=[setup_record(r,zones,names) for r in b.setup],steps=[action(r,zones) for r in b.steps],_recipe=dict(family=FAMILY,version=2,variant=variant,params=d['params'],oracle_text=d['oracle_text'],untested_components=GAPS[str(cid)])))
 return out

# Exact calibrated pilot above; the two released branches opt in below.
PILOT_IDS=frozenset(SOURCES)
REST,TURB=5871,5894
SOURCES.update({REST:'torment.c',TURB:'torment.c'})
MODES.update({REST:('one','two','zero','wrong_type','countered','all_invalid','stop_one'),TURB:('one','two','zero','stop_zero','own_target','foreign_owner','walker','countered')})
GAPS.update({str(REST):['Only pre-cast own creature cards can be selected; extra land and opposing graveyard creatures stay in their physical zones. The typed-empty scene legally choosesX0 and retains its extra hand card. Real Crypt/counter responses never refund discard.'],str(TURB):['Actual nonland target selection includes creatures, artifact, own enchantment and opposing planeswalker. A foreign-owned permanent returns to its real owner. Done is used only where its native policy explicitly permits it; the no-nonlandX0 scene stops at actual cast/pending boundary if source wrongly rejects.']})
class FollowerBoard(Board):
 def build(self):
  c,m,p,q=self.csvid,self.mode,self.owner,self.foe;self.pay_refs=[];self.targets=[];self.attacked=[];self.x=0;self.amount=0
  if m=='countered':self.add('counter','Counterspell',q,'hand')
  if c==REST:
   self.x=0 if m in ('zero','wrong_type') else 2 if m=='two' else 1
   self.add('old_land','Forest',p,'graveyard');self.add('foreign_creature','Grizzly Bears',q,'graveyard')
   if m!='wrong_type':self.add('old_creature','Grizzly Bears',p,'graveyard')
   if m in ('two','stop_one'):self.add('old_second','Squire',p,'graveyard')
   if self.x:self.targets=['old_creature']+(['old_second'] if self.x==2 else [])
   if m=='all_invalid':self.add('crypt',"Tormod's Crypt",q,'battlefield')
   count=2 if m=='stop_one' else 1 if m=='wrong_type' else self.x
   pays=['Island']*count
  else:
   self.x=0 if m in ('zero','stop_zero') else 2 if m=='two' else 1
   self.add('land','Forest',q,'battlefield')
   if m=='own_target':self.add('victim','Glorious Anthem',p,'battlefield')
   elif m=='walker':self.add('victim','Jace Beleren',q,'battlefield');self.loyalty['victim']=3
   elif m!='zero':self.add('victim','Grizzly Bears',q,'battlefield',opponent_owned=m=='foreign_owner')
   if self.x:self.targets=['victim']
   if self.x==2:self.add('artifact','Spellbook',q,'battlefield');self.targets+=['artifact']
   pays=['Island']*(1 if m=='stop_zero' else self.x)
  for i,n in enumerate(pays):r='payment'+str(i);self.add(r,n,p,'hand');self.pay_refs.append(r)
 def inputs(self):
  p=self.owner
  for r in self.targets:
   if self.csvid==REST:self.emit('choose_zone_card',player=p,value=self.rows[self.objects[r]['name']]['csvid'])
   else:self.emit('choose_target',ref=r,player=p)
  if self.csvid==REST and self.mode=='stop_one':self.emit('choose_zone',player=p,value=-1)
  if self.csvid==TURB and self.mode=='stop_zero':self.emit('choose_done_target',player=p)
 def effects(self):
  for r in self.targets:self.loyalty.pop(r,None);self.move(r,'hand')
 def play(self):
  c,m,p,q=self.csvid,self.mode,self.owner,self.foe;self.fund(p,self.fee());self.inputs();self.emit('cast',ref='source',value=1);self.pools[p]=list(ZERO);self.move('source','pending');self.costs();self.emit('assert_stack',value=1);self.observe('source','in_hand',0);self.state()
  if c==TURB and m=='zero':return
  self.emit('announce_spell',ref='source')
  if m=='countered':
   self.fund(q,[0,0,2,0,0,0]);self.emit('cast_response',ref='counter',value=1);self.pools[q]=list(ZERO);self.emit('resolve_response');self.emit('refresh');self.move('counter','graveyard')
  elif c==REST and m=='all_invalid':
   self.emit('choose_player',player=q,value=p);self.emit('activate_response',ref='crypt',value=1);self.emit('resolve_response');self.emit('refresh');self.move('crypt','graveyard')
   for r,o in self.objects.items():
    if o['player']==p and o['zone']=='graveyard':self.move(r,'exile')
  else:self.finish();self.effects()
  self.move('source','graveyard');self.emit('assert_stack',value=0);self.state()
def trial(cid,name,variant,rows,oracle):
 mode,p=variant.rsplit('_',1);b=(FollowerBoard if cid in (REST,TURB) else Board)(cid,name,mode,int(p),rows,oracle);b.run();return b
