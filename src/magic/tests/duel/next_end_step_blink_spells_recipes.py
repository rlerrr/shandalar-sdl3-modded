"""Paid blink spells with real intermediate exile and delayed owner return."""
from pathlib import Path
from functools import lru_cache
import json
from library_search_recipes import wave6_exact as exact
from mass_owner_hand_return_recipes import Board as Ledger,price
FAMILY='next_end_step_blink_spells'
PREFIX='NextEndStepBlinkSpellsRecipe'
PROFILE=Path(__file__).parent/'data/next_end_step_blink_spells_wave9_profiles.json'
KINDS={8058:'all_creatures',7340:'single_counter',9706:'single_hybrid',12273:'player_nonlands',15797:'any_creatures',5030:'single_own'}
BASE=('effect_0','effect_1','unfunded_0','wrong_color_1','countered_0','replay_0','borrowed_0','reset_0')
EXTRA={8058:('offturn_1','tokens_0','simultaneous_0','reverse_1','attachments_0','empty_0','fresh_0'),7340:('removed_0','offturn_0','opponent_0','arcane_0','tokens_0','fresh_0'),9706:('removed_0','offturn_1','blue_0','white_1','opponent_0','tokens_0','attachments_1','fresh_0','exile_removed_0'),12273:('opponent_1','tokens_0','simultaneous_0','reverse_1','types_0','empty_0','aura_group_0','fresh_0'),15797:('zero_empty_0','zero_1','one_0','three_1','partial_0','all_illegal_0','simultaneous_0','reverse_1','offturn_1','tokens_0','fresh_0','removed_0'),5030:('removed_0','offturn_0','tokens_0','attachments_0','fresh_0','exile_removed_0','wrong_controller_0')}
CONTROLS={8058:'effect_0',7340:'effect_0',9706:'blue_0',12273:'types_0',15797:'effect_0',5030:'effect_0'}
WITNESSES={'Grizzly Bears','Hill Giant','Memnite','Elite Vanguard','Champion of the Parish','Kami of the Hunt','Spellbook','Primal Rage','Forest','Darksteel Citadel','Plains','Island','Mountain','Swamp','Counterspell','Unsummon','Evacuation','Arbor Armament','Giant Growth','Shock','Holy Strength','Bonesplitter','Raise the Alarm','Soldier','Pull from Eternity'}
STATIC={'Grizzly Bears','Hill Giant','Memnite','Elite Vanguard','Soldier'}
GAPS=['Normal intermediate exile and real end-turn return are observed. Existing advance_scheduled_turn calls cleanup before end_turn_phase; no separate before/after-beginning-of-end-step boundary is claimed. Preserve late-cast original draft unexecuted.','Eerie Oracle any-number is not normalized to its source max10. The11+ original target-choice draft stays held until a real qualified boundary is observable; no unoffered/unused-choice baseline.','Indistinguishable same-CSVID exile-copy selection remains held; the unique exiled-card removal control uses one real card only.','Journey actor1 source restricts target admission to destroyed creatures. A funded require_can_cast1 participates in real Instant admission and stops before dependent inputs if denied; no forced native-illegal target or unexecuted effect claim.','Generic Sorcery offturn rejection is a direct-cast driver limitation; Sudden Disappearance has actual paid own-main casts only.','Group return and Aura attachment retain Oracle simultaneous semantics: an Aura may attach to an appropriate preexisting object, not one entering simultaneously. No seeded counters/history/legacy/callbacks.']
@lru_cache(None)
def profiles():return json.loads(PROFILE.read_bytes())
def classify(o,cid=None):
 pin=profiles()['sources'].get((o or {}).get('name'))
 if not pin or not exact(pin['oracle'],o) or o.get('layout')!='normal':raise ValueError('whole exact delayed blink required')
 c=pin['registry']['csvid']
 if c not in KINDS or cid not in (None,c):raise ValueError('unpiloted source')
 return dict(schema=1,csvid=c,kind=KINDS[c],printed_cost=o['mana_cost'],instant=o['type_line'].startswith('Instant'),targeted=c!=8058,target_controller='own' if c in (15797,5030) else 'any' if c in (7340,9706) else 'player' if c==12273 else 'untargeted_own',minimum=0 if c in (8058,15797) else 1,maximum=None if c in (8058,15797) else 1,return_control='owner',return_when='beginning_of_next_end_step',return_counter=int(c==7340),clauses=[o['oracle_text']])
def variants(p):return [v for v in list(BASE)+list(EXTRA[p['csvid']]) if not(p['csvid'] in (7340,5030) and v=='effect_1')]
def spec(d,o):
 p=classify(o)
 if d.get('family')!=FAMILY or type(d.get('version')) is not int or d['version']!=2 or not exact(d.get('params'),p) or d.get('oracle_text')!=o['oracle_text']:raise ValueError('whole exact delayed declaration required')
 return dict(p,family=FAMILY)
def validate_witnesses(o,rows):
 data=profiles()
 if set(data)!={'sources','witnesses'} or set(data['witnesses'])!=WITNESSES:raise ValueError('complete source/witness pins required')
 for group,pins in data.items():
  for n,pin in pins.items():
   r=rows.get(n,{})
   if not exact(pin['oracle'],o.get(n)) or not exact(pin['registry'],r) or r.get('kind')!='card' or r.get('handler') in (None,'NULL','0') or r.get('handler')=='card_dummy' and n not in STATIC:raise ValueError('source/witness changed: '+n)
   if o[n].get('layout')!=('token' if n=='Soldier' else 'normal'):raise ValueError('whole layout changed')
   if group=='sources':classify(o[n])
class Board(Ledger):
 def build(self):
  p,q,m,k=self.owner,self.foe,self.mode,self.p['kind'];self.chosen=[];self.returning=[];self.target_player=q if m=='opponent' else p
  who=q if m in ('opponent','wrong_controller') else p;group=k in ('all_creatures','player_nonlands','any_creatures');empty=m in ('empty','zero_empty')
  if not empty:
   if m=='reverse' and k in ('all_creatures','player_nonlands'):
    self.add('Champion of the Parish','second',p);self.add('Elite Vanguard','first',p,'hand')
   else:
    self.add('Elite Vanguard' if m in ('simultaneous','reverse') else 'Grizzly Bears','first',who,tapped=m=='reset',foreign=m=='borrowed')
    if group:self.add('Champion of the Parish' if m in ('simultaneous','reverse') else 'Hill Giant','second',who)
   if m=='three':self.add('Memnite','third',p)
  self.add('Spellbook' if m=='wrong_controller' else 'Hill Giant','enemy',1-who);self.add('Spellbook','artifact',who if not empty else q)
  if k=='player_nonlands':
   self.add('Forest','land',self.target_player);self.add('Darksteel Citadel','artifact_land',self.target_player)
   if m=='types':self.add('Primal Rage','enchantment',self.target_player)
  if m=='arcane':self.add('Kami of the Hunt','kami',p)
  for pl in (0,1):
   for i,n in enumerate(('Plains','Mountain','Island') if pl==p else ('Swamp','Forest','Island')):self.add(n,'library_'+str(pl)+'_'+str(i),pl,'library')
  if m=='countered':self.add('Counterspell','response',q,'hand')
  if m in ('removed','partial'):self.add('Unsummon','response',p,'hand')
  if m=='all_illegal':self.add('Evacuation','response',p,'hand')
  if m=='exile_removed':self.add('Pull from Eternity','pull',p,'hand')
  if m=='reset':
   for n,r in [('Arbor Armament','counter_spell'),('Shock','damage_spell'),('Giant Growth','pump_spell')]:self.add(n,r,p,'hand')
  if m in ('attachments','aura_group'):
   self.add('Holy Strength','aura',p,'hand')
   if m=='attachments':self.add('Bonesplitter','equipment',p,'hand')
  if m=='tokens':self.add('Raise the Alarm','tokens_spell',p,'hand')
  self.seen={(self.zone_player(c),c['zone'],self.rows[c['name']]['csvid']) for c in self.cards.values()}
 def age(self):
  for _ in range(2):self.active=1-self.active;self.emit('advance_scheduled_turn',value=self.active)
  self.emit('untap_step',player=self.owner);self.emit('turn',player=self.owner,value=0)
  for pl in (0,1):self.fund(pl,[0]*6)
  for c in self.cards.values():
   if c['zone']=='battlefield' and c['player']==self.owner:c['tapped']=False
 def prepare(self):
  p,m,k=self.owner,self.mode,self.p['kind']
  if m=='fresh':self.age();self.emit('assert_card',ref='first',property='sick',value=0)
  if m=='offturn':self.active=self.foe;self.emit('turn',player=self.active,value=0)
  if m=='reverse' and k in ('all_creatures','player_nonlands'):self.play('first',destination='battlefield');self.cards['second']['counters']+=1
  if m=='reset':
   self.play('counter_spell',target='first');self.cards['first']['counters']+=1;self.play('damage_spell',target='first');self.cards['first']['damage']+=2;self.play('pump_spell',target='first');self.cards['first']['boost']+=3
  if 'aura' in self.cards:self.play('aura',target='first',destination='battlefield');self.cards['aura']['attached']='first'
  if 'equipment' in self.cards:
   self.play('equipment',destination='battlefield');self.fund(p,[1,0,0,0,0,0]);self.emit('choose_target',player=p,ref='first');self.emit('activate',ref='equipment',value=1);self.emit('assert_choices_consumed');self.pools[p]=[0]*6;self.stack=1;self.settle();self.cards['equipment']['attached']='first'
  if 'tokens_spell' in self.cards:
   self.play('tokens_spell');self.add_soldiers(p);self.seen.update((p,z,self.rows['Soldier']['csvid']) for z in ('battlefield','hand','graveyard','exile'))
  if k in ('single_counter','single_hybrid','single_own'):self.chosen=['soldier_0' if m=='tokens' else 'first']
  elif k=='any_creatures':
   self.chosen=[] if m in ('zero','zero_empty') else ['first'] if m=='one' else ['soldier_0','first'] if m=='tokens' else ['first','second']+(['third'] if m=='three' else [])
   if m=='reverse':self.chosen.reverse()
 def source_price(self):
  if self.p['kind']=='single_hybrid':return [1,0,int(self.mode=='blue' or self.owner==1 and self.mode!='white'),0,0,int(not(self.mode=='blue' or self.owner==1 and self.mode!='white'))]
  return price(self.o[self.name])
 def eligible(self,ref,c):
  if c['zone']!='battlefield':return False
  k=self.p['kind']
  if k=='all_creatures':return c['player']==self.owner and self.typ(c,'Creature')
  if k=='player_nonlands':return c['player']==self.target_player and not self.typ(c,'Land')
  return ref in self.chosen and (k!='single_own' or c['player']==self.owner)
 def cast_source(self,allowed=True):
  p,m,k=self.owner,self.mode,self.p['kind'];due=self.source_price();pool=list(due)
  if m=='unfunded':pool=[0]*6
  if m=='wrong_color':
   color=next(i for i in range(1,6) if pool[i]);pool[4 if color!=4 else 2]+=pool[color];pool[color]=0
  self.fund(p,pool)
  if m=='wrong_controller':self.emit('require_can_cast',ref='source',value=0)
  if allowed:
   self.emit('require_can_cast',ref='source',value=1)
   if k=='player_nonlands':self.emit('choose_player',player=p,value=self.target_player)
   else:
    for ref in self.chosen:self.emit('choose_target',player=p,ref=ref)
    if k=='any_creatures' and any(c['zone']=='battlefield' and c['player']==p and self.typ(c,'Creature') and ref not in self.chosen for ref,c in self.cards.items()):self.emit('choose_cancel_target',player=p)
  self.emit('cast',ref='source',value=int(allowed));self.emit('assert_choices_consumed')
  if allowed:self.cards['source']['zone']='stack';self.stack=1;self.pools[p]=[a-b for a,b in zip(pool,due)]
  self.emit('assert_stack',value=self.stack);self.money()
 def reset_card(self,c):c.update(counters=0,boost=0,damage=0,tapped=False,attached=None)
 def exile_effect(self):
  selected=[r for r,c in self.cards.items() if self.eligible(r,c)];self.returning=[]
  for ref in selected:
   c=self.cards[ref];c['zone']='gone' if c['token'] else 'exile';self.reset_card(c)
   if not c['token']:self.returning.append(ref)
  for ref,c in self.cards.items():
   if ref not in selected and c['zone']=='battlefield' and c['attached'] in selected:
    if 'Aura' in self.o[c['name']]['type_line']:c['zone']='graveyard'
    c['attached']=None
  if self.mode=='arcane':self.cards['kami']['boost']+=1
 def return_effect(self):
  returning=[r for r in self.returning if self.cards[r]['zone']=='exile']
  for ref in returning:
   c=self.cards[ref];self.reset_card(c);c.update(zone='battlefield',player=c['owner'],counters=self.p['return_counter']);self.emit('bind_permanent',ref=ref,player=c['owner'],value=self.rows[c['name']]['csvid'],index=-1)
  if self.mode in ('simultaneous','reverse'):
   a,b=self.cards['first'],self.cards['second']
   if 'first' in returning and 'second' in returning and a['player']==b['player']:b['counters']+=1
  if self.mode=='aura_group' and 'aura' in returning:self.cards['aura']['attached']='enemy'
 def end(self):
  assert not any(sum(pool) for pool in self.pools),'real zero pools before turn gate'
  if self.mode=='aura_group' and 'aura' in self.returning:self.emit('choose_target',player=self.cards['aura']['owner'],ref='enemy')
  self.active=1-self.active;self.emit('advance_scheduled_turn',value=self.active)
  for c in self.cards.values():c['damage']=0;c['boost']=0
  self.return_effect();self.receipts()
 def remove_exiled(self):
  p=self.owner;self.fund(p,price(self.o['Pull from Eternity']));self.emit('choose_player',player=p,value=self.cards['first']['owner']);self.emit('cast',ref='pull',value=1);self.emit('assert_choices_consumed');self.cards['pull']['zone']='stack';self.stack=1;self.pools[p]=[0]*6;self.emit('assert_stack',value=1);self.money();self.emit('announce_spell',ref='pull');self.emit('choose_zone_card',player=p,value=self.rows['Grizzly Bears']['csvid']);self.settle();self.finish('pull');self.cards['first']['zone']='graveyard';self.receipts()
 def run(self):
  p,m=self.owner,self.mode;self.emit('turn',player=p,value=0)
  for pl in (0,1):self.fund(pl,[0]*6)
  self.prepare();self.receipts();denied=m in ('unfunded','wrong_color','wrong_controller');self.cast_source(not denied)
  if denied:self.receipts();return
  cut=len(self.steps);self.emit('announce_spell',ref='source')
  if m=='countered':self.cast('response',response=True);self.settle(response=True);self.finish('response');self.finish('source')
  elif m in ('removed','partial','all_illegal'):
   self.cast('response',target=None if m=='all_illegal' else 'first',response=True);self.settle(response=True);self.finish('response')
   for ref,c in self.cards.items():
    if c['zone']=='battlefield' and (ref=='first' or m=='all_illegal' and self.typ(c,'Creature')):c['zone']='hand';self.reset_card(c)
   self.exile_effect();self.finish('source')
  else:self.settle();self.exile_effect();self.finish('source')
  self.receipts()
  if m=='exile_removed':self.remove_exiled()
  self.end()
  if m=='borrowed':self.emit('destroy',ref='first');self.emit('refresh');self.cards['first']['zone']='graveyard';self.receipts()
  if m=='fresh':
   self.emit('assert_card',ref='first',property='sick',value=1);self.active=1-self.active;self.emit('advance_scheduled_turn',value=self.active);self.emit('untap_step',player=p);self.emit('turn',player=p,value=0)
   self.emit('assert_card',ref='first',property='sick',value=0);self.emit('begin_attackers');self.emit('attack',ref='first',value=1);self.cards['first']['tapped']=True;self.emit('finish_attackers');self.settle();self.emit('begin_blockers');self.emit('advance_combat');self.emit('combat_damage');self.settle();self.emit('end_combat');self.life[self.foe]-=self.stats(self.cards['first'],'power');self.receipts()
  if m=='replay':
   suffix=self.steps[cut:];self.steps=self.steps[:cut]+[dict(op='capture')]+suffix+[dict(op='record_state'),dict(op='restore'),dict(op='ai_roundtrip')]+suffix+[dict(op='assert_recorded_state')]
def expand(name,cid,d,p,selected,rows,o):
 if cid!=p['csvid'] or not selected or len(set(selected))!=len(selected) or set(selected)-set(variants(p)):raise ValueError('distinct piloted delayed cases required')
 validate_witnesses(o,rows);out=[]
 for v in selected:
  mode,seat=v.rsplit('_',1);b=Board(name,p,mode,int(seat),rows,o);b.run();out.append(dict(name=f'{PREFIX}_{cid}_{v}',card=name,fixture='empty_main',seed=123,setup=b.setup,steps=b.steps,_recipe=dict(family=FAMILY,version=2,variant=v,params=d['params'],oracle_text=d['oracle_text'],covered_clauses=p['clauses'],untested_components=GAPS)))
 return out
