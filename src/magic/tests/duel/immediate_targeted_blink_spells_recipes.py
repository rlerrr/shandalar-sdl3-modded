"""Paid immediate targeted blink: real zone transitions and fresh live identities."""
from pathlib import Path
from functools import lru_cache
import json
from library_search_recipes import wave6_exact as exact
from mass_owner_hand_return_recipes import Board as Ledger, price
FAMILY='immediate_targeted_blink_spells'
PREFIX='ImmediateTargetedBlinkSpellsRecipe'
PROFILE=Path(__file__).parent/'data/immediate_targeted_blink_spells_wave9_profiles.json'
KINDS={12330:'single_controller',4130:'single_owner',12378:'two_controller',16726:'optional_owner_draw',16076:'optional_owner',16267:'single_owner_draw'}
BASE=('effect_0','effect_1','borrowed_0','borrowed_1','unfunded_0','wrong_color_1','countered_0','removed_0','reset_0','fresh_0','replay_0','cleanup_1','borrowed_death_1')
EXTRA={12330:('offturn_1','attachments_0','tokens_0','foe_only_0'),4130:('artifact_0','land_1','opponent_0','aura_target_0','attachments_1','token_only_0'),12378:('mixed_0','mixed_1','artifact_pair_0','partial_0','all_illegal_0','simultaneous_0','simultaneous_1','reverse_0','tokens_1','foe_only_0','offturn_1'),16726:('zero_0','zero_1','one_0','partial_1','all_illegal_0','simultaneous_0','simultaneous_1','reverse_1','tokens_0','one_card_0','offturn_1'),16076:('zero_0','zero_1','one_0','partial_1','all_illegal_0','simultaneous_0','simultaneous_1','reverse_1','tokens_0','offturn_1'),16267:('offturn_1','attachments_0','tokens_1','one_card_0','foe_only_0')}
CONTROLS={12330:'borrowed_0',4130:'artifact_0',12378:'mixed_0',16726:'effect_0',16076:'effect_0',16267:'borrowed_1'}
WITNESSES={'Grizzly Bears','Hill Giant','Spellbook','Memnite','Forest','Island','Plains','Mountain','Swamp','Counterspell','Unsummon','Evacuation','Arbor Armament','Giant Growth','Shock','Holy Strength','Bonesplitter','Raise the Alarm','Soldier','Elite Vanguard','Champion of the Parish'}
STATIC={'Grizzly Bears','Hill Giant','Memnite','Soldier','Elite Vanguard'}
GAPS=['Direct returned Aura attachment uses real put_into_play selection; no fake attachment or callback. Root tiny capture must calibrate any unoffered native menu before broader enrollment.','Up-to-two uses actual Cancel/Done when fewer than two are chosen. AI optional strategy/unused intents are not rule knowns.','Resolve_response drains both response and original spell; no asserted midway parent/target state.','Empty-library terminal loss remains held without a real observed exit; actual last-card draw is selected.','Simultaneous exile/return is preserved even though native handlers loop single-object blink; that source lead is not a known result until captured.','Flicker offturn-negative remains an original unexecuted draft: direct put_card_on_stack mode0 bypasses generic sorcery phase admission. No expected success substitute or card-rule known; actual main-phase paid Flicker and offturn Instant positives remain selected.']
@lru_cache(None)
def profiles():return json.loads(PROFILE.read_bytes())
def classify(o,cid=None):
 pin=profiles()['sources'].get((o or {}).get('name'))
 if not pin or not exact(pin['oracle'],o) or o.get('layout')!='normal':raise ValueError('whole exact immediate blink required')
 c=pin['registry']['csvid']
 if c not in KINDS or cid not in (None,c):raise ValueError('unpiloted source')
 return dict(schema=1,csvid=c,kind=KINDS[c],printed_cost=o['mana_cost'],instant=o['type_line']=='Instant',maximum=2 if c in (12378,16726,16076) else 1,minimum=0 if c in (16726,16076) else 2 if c==12378 else 1,return_control='caster' if c in (12330,12378) else 'owner',draw=int(c in (16726,16267)),clauses=[o['oracle_text']])
def variants(p):return list(BASE)+list(EXTRA[p['csvid']])
def spec(d,o):
 p=classify(o)
 if d.get('family')!=FAMILY or type(d.get('version')) is not int or d['version']!=2 or not exact(d.get('params'),p) or d.get('oracle_text')!=o['oracle_text']:raise ValueError('whole exact blink declaration required')
 return dict(p,family=FAMILY)
def validate_witnesses(o,rows):
 data=profiles()
 if set(data)!={'sources','witnesses'} or set(data['witnesses'])!=WITNESSES:raise ValueError('complete source/witness pins required')
 for group,pins in data.items():
  for n,pin in pins.items():
   r=rows.get(n,{})
   if not exact(pin['oracle'],o.get(n)) or not exact(pin['registry'],r) or r.get('kind')!='card' or r.get('handler') in (None,'NULL','0') or r.get('handler')=='card_dummy' and n not in STATIC:raise ValueError('source/witness changed: '+n)
   if o[n].get('layout')!=('token' if n=='Soldier' else 'normal'):raise ValueError('whole normal record required')
   if group=='sources':classify(o[n])
class Board(Ledger):
 def build(self):
  p,q,m=self.owner,self.foe,self.mode;multi=self.p['maximum']==2
  self.selected=[];self.drawn=0
  if m not in ('token_only','zero'):
   n='Elite Vanguard' if m in ('simultaneous','reverse') else 'Spellbook' if m in ('artifact','artifact_pair') else 'Forest' if m=='land' else 'Grizzly Bears'
   who=q if m in ('foe_only','opponent') else p
   self.add(n,'first',who,tapped=m in ('reset','land'),foreign=m in ('borrowed','borrowed_death'))
   if multi:
    n='Champion of the Parish' if m in ('simultaneous','reverse') else 'Forest' if m=='mixed' else 'Memnite' if m=='artifact_pair' else 'Hill Giant'
    self.add(n,'second',who,tapped=m=='mixed',foreign=m in ('borrowed','borrowed_death'))
   if m!='foe_only':self.add('Memnite' if m in ('artifact','artifact_pair') else 'Spellbook','control',q)
  for pl in (0,1):
   names=('Plains','Mountain','Island') if pl==p else ('Swamp','Forest','Island')
   for i,n in enumerate(names[:1] if m=='one_card' and pl==p else names):self.add(n,'library_'+str(pl)+'_'+str(i),pl,'library')
  if m=='countered':self.add('Counterspell','response',q,'hand')
  if m in ('removed','partial'):self.add('Unsummon','response',p,'hand')
  if m=='all_illegal':self.add('Evacuation','response',p,'hand')
  if m=='reset':
   for n,r in [('Arbor Armament','counter_spell'),('Shock','damage_spell'),('Giant Growth','pump_spell')]:self.add(n,r,p,'hand')
  if m in ('attachments','aura_target'):
   self.add('Holy Strength','aura',p,'hand')
   if m=='attachments':self.add('Bonesplitter','equipment',p,'hand')
  if m in ('tokens','token_only'):self.add('Raise the Alarm','tokens_spell',p,'hand')
  self.seen={(self.zone_player(c),c['zone'],self.rows[c['name']]['csvid']) for c in self.cards.values()}
 def age(self):
  for _ in range(2):self.active=1-self.active;self.emit('advance_scheduled_turn',value=self.active)
  self.emit('untap_step',player=self.owner);self.emit('turn',player=self.owner,value=0)
  for pl in (0,1):self.fund(pl,[0]*6)
  for c in self.cards.values():
   if c['zone']=='battlefield' and c['player']==self.owner:c['tapped']=False
 def prepare(self):
  p,m=self.owner,self.mode
  if m=='fresh':self.age();self.emit('assert_card',ref='first',property='sick',value=0)
  if m=='offturn':self.emit('turn',player=self.foe,value=0);self.active=self.foe
  if m=='reset':
   self.play('counter_spell',target='first');self.cards['first']['counters']+=1
   self.play('damage_spell',target='first');self.cards['first']['damage']+=2
   self.play('pump_spell',target='first');self.cards['first']['boost']+=3
  if 'aura' in self.cards:
   self.play('aura',target='first',destination='battlefield');self.cards['aura']['attached']='first'
  if 'equipment' in self.cards:
   self.play('equipment',destination='battlefield');self.fund(p,[1,0,0,0,0,0]);self.emit('choose_target',player=p,ref='first');self.emit('activate',ref='equipment',value=1);self.emit('assert_choices_consumed');self.pools[p]=[0]*6;self.stack=1;self.emit('assert_stack',value=1);self.settle();self.cards['equipment']['attached']='first'
  if 'tokens_spell' in self.cards:
   self.play('tokens_spell');self.add_soldiers(p)
   self.seen.update((p,z,self.rows['Soldier']['csvid']) for z in ('battlefield','hand','graveyard','exile'))
  if m=='zero' or m=='token_only':self.selected=[]
  elif m=='aura_target':self.selected=['aura']
  elif m=='tokens':self.selected=['soldier_0']+(['first'] if self.p['maximum']==2 else [])
  elif self.p['maximum']==2:self.selected=['first']+([] if m=='one' else ['second'])
  else:self.selected=['first']
  if m=='reverse':self.selected.reverse()
 def cast_source(self,allowed=True):
  p,m=self.owner,self.mode;due=price(self.o[self.name]);pool=list(due)
  if m=='unfunded':pool=[0]*6
  if m=='wrong_color':
   color=next(i for i in range(1,6) if pool[i]);pool[4 if color!=4 else 2]+=pool[color];pool[color]=0
  self.fund(p,pool)
  if m in ('foe_only','token_only'):self.emit('require_can_cast',ref='source',value=0)
  if allowed:
   for ref in self.selected:self.emit('choose_target',player=p,ref=ref)
   if self.p['minimum']==0 and len(self.selected)<2 and m!='zero':self.emit('choose_cancel_target',player=p)
  self.emit('cast',ref='source',value=int(allowed));self.emit('assert_choices_consumed')
  if allowed:self.cards['source']['zone']='stack';self.stack=1;self.pools[p]=[a-b for a,b in zip(pool,due)]
  self.emit('assert_stack',value=self.stack);self.money()
 def reset_card(self,c):c.update(counters=0,boost=0,damage=0,tapped=False,attached=None)
 def apply(self):
  legal=[r for r in self.selected if self.cards[r]['zone']=='battlefield']
  if self.selected and not legal:return
  # Expected ledger follows simultaneous exile-all then return-all, independently of native loop order.
  detached=set(legal)
  for ref in legal:
   c=self.cards[ref];self.reset_card(c)
   if c['token']:c['zone']='gone'
   else:c['player']=self.owner if self.p['return_control']=='caster' else c['owner']
  for ref,c in self.cards.items():
   if ref not in detached and c['zone']=='battlefield' and c['attached'] in detached:
    if 'Aura' in self.o[c['name']]['type_line']:c['zone']='graveyard'
    c['attached']=None
  for ref in legal:
   c=self.cards[ref]
   if c['zone']=='battlefield':self.emit('bind_permanent',ref=ref,player=c['player'],value=self.rows[c['name']]['csvid'],index=-1)
  if self.mode=='aura_target':self.cards['aura']['attached']='first'
  if self.mode in ('simultaneous','reverse'):
   # Fresh Champion sees the other Human entering at the same time under the same controller.
   c=self.cards['second'];human=self.cards['first']
   if c['zone']==human['zone']=='battlefield' and c['player']==human['player']:c['counters']+=1
  if self.p['draw']:
   self.cards['library_'+str(self.owner)+'_'+str(self.drawn)]['zone']='hand';self.drawn+=1
 def run(self):
  p,m=self.owner,self.mode;self.emit('turn',player=p,value=0)
  for pl in (0,1):self.fund(pl,[0]*6)
  self.prepare();self.receipts();denied=m in ('unfunded','wrong_color','foe_only','token_only') or m=='offturn' and not self.p['instant'];self.cast_source(not denied)
  if denied:self.receipts();return
  cut=len(self.steps);self.emit('announce_spell',ref='source')
  if m=='countered':self.cast('response',response=True);self.settle(response=True);self.finish('response');self.finish('source')
  elif m in ('removed','partial','all_illegal'):
   self.cast('response',target=None if m=='all_illegal' else 'first',response=True);self.settle(response=True);self.finish('response')
   for ref,c in self.cards.items():
    if c['zone']=='battlefield' and (ref=='first' or m=='all_illegal' and self.typ(c,'Creature')):c['zone']='hand';self.reset_card(c)
   self.apply();self.finish('source')
  else:
   if m=='aura_target':self.emit('choose_target',player=self.owner,ref='first')
   self.settle();self.apply();self.finish('source')
  self.receipts()
  if m in ('land','mixed'):
   ref='first' if m=='land' else 'second';c=self.cards[ref];self.emit('activate',ref=ref,value=1);self.emit('assert_choices_consumed');self.pools[c['player']][3]+=1;c['tapped']=True;self.receipts()
  if m=='borrowed_death':
   self.emit('destroy',ref='first');self.emit('refresh');self.cards['first']['zone']='graveyard';self.receipts()
  if m=='cleanup':self.emit('cleanup');self.emit('refresh');self.receipts()
  if m=='fresh':
   self.emit('begin_attackers');self.emit('attack',ref='first',value=0);self.emit('finish_attackers');self.emit('begin_blockers');self.emit('advance_combat');self.emit('combat_damage');self.settle();self.emit('end_combat');self.receipts()
  if m=='replay':
   suffix=self.steps[cut:];self.steps=self.steps[:cut]+[dict(op='capture')]+suffix+[dict(op='record_state'),dict(op='restore'),dict(op='ai_roundtrip')]+suffix+[dict(op='assert_recorded_state')]
def expand(name,cid,d,p,selected,rows,o):
 if cid!=p['csvid'] or not selected or len(set(selected))!=len(selected) or set(selected)-set(variants(p)):raise ValueError('distinct piloted blink cases required')
 validate_witnesses(o,rows);out=[]
 for v in selected:
  mode,seat=v.rsplit('_',1);b=Board(name,p,mode,int(seat),rows,o);b.run();out.append(dict(name=f'{PREFIX}_{cid}_{v}',card=name,fixture='empty_main',seed=123,setup=b.setup,steps=b.steps,_recipe=dict(family=FAMILY,version=2,variant=v,params=d['params'],oracle_text=d['oracle_text'],covered_clauses=p['clauses'],untested_components=GAPS)))
 return out
