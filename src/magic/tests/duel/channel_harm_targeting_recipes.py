"""Channel Harm's mandatory announcement target and faithful no-late-picker scopes."""
from pathlib import Path
from functools import lru_cache
import json
from death_counter_trigger_recipes import exact
from instant_sorcery_copy_effects_recipes import _EarlyBoard as Ledger
from upkeep_mandatory_payments_recipes import ZERO,ZONES
from modal_selected_effect_sets_recipes import operations as inherited_operations
from recipes import cost_from_oracle
FAMILY='channel_harm_targeting';PREFIX='ChannelHarmTargetingRecipe';CSVID=14527;SEED=9038
PROFILE=Path(__file__).parent/'data/channel_harm_targeting_wave9_profiles.json'
MODES=('cast_target','own_target','no_creature','shroud_only','target_lost_before','target_lost_after','permanent_scope')
@lru_cache(maxsize=1)
def profiles():return json.loads(PROFILE.read_bytes())
def classify(o,c):
 p=profiles()['source']
 if c!=CSVID or p['registry']['csvid']!=c or not exact(p['oracle'],o) or o.get('layout')!='normal':raise ValueError('Exact whole Channel Harm required')
 return dict(csvid=c,printed_cost=o['mana_cost'],whole_clauses=o['oracle_text'].splitlines(),mandatory_cast_target='creature')
def variants(s):return [f'{k}_{p}' for k in MODES for p in (0,1)]
def spec(d,o):
 s=classify(o,CSVID)
 if d.get('family')!=FAMILY or d.get('version')!=2 or not exact(d.get('params'),s) or d.get('oracle_text')!=o['oracle_text'] or d.get('variants')!=variants(s):raise ValueError('Exact Channel Harm target/scope matrix required')
 return dict(s,family=FAMILY)
def validate_witnesses(oracle,rows):
 for n,p in profiles()['witnesses'].items():
  if not exact(p,dict(oracle=oracle.get(n),registry=rows.get(n))):raise ValueError('Changed Channel Harm witness '+n)
 p=profiles()['source'];n=p['registry']['name']
 if not exact(p,dict(oracle=oracle.get(n),registry=rows.get(n))):raise ValueError('Changed Channel Harm primary')
class Board(Ledger):
 def build(self):
  p,q,k=self.owner,self.foe,self.mode
  if k not in ('no_creature','shroud_only'):self.add('target','Hill Giant',p if k=='own_target' else q,'battlefield')
  if k=='shroud_only':self.add('shrouded','Blastoderm',q,'battlefield')
  if k=='target_lost_before':self.add('kill','Murder',q,'hand');self.add('external','Shock',q,'hand')
  if k=='target_lost_after':
   self.add('kill','Murder',p,'hand');self.add('external','Shock',q,'hand');self.add('own_damage','Shock',p,'hand');self.add('expired','Shock',q,'hand')
  if k=='permanent_scope':
   self.add('protected','Blastoderm',p,'battlefield');self.add('walker','Jace Beleren',p,'hand');self.add('kill','Murder',p,'hand')
   self.add('external','Volcanic Fallout',q,'hand');self.add('own_damage','Volcanic Fallout',p,'hand');self.add('walker_hit','Shock',q,'hand');self.add('expired','Shock',q,'hand')
  for seat,names in ((0,('Island','Plains','Swamp')),(1,('Forest','Mountain','Island'))):
   for i,n in enumerate(names):self.add(f'deck{seat}_{i}',n,seat,'library')
 def cost(self,r):return cost_from_oracle(self.oracle[self.objects[r]['name']])
 def next_turn(self,p):self.emit('advance_turn');self.emit('untap_step',player=p);self.emit('turn',player=p)
 def shoot(self,r,*,target=None,player_target=None):
  self.cast_paid(r,targets=(target,) if target else (),player_target=player_target);self.settle();self.move(r,'graveyard')
 def source(self):
  p,k=self.owner,self.mode;fee=self.cost('source');self.fund(p,fee)
  self.emit('choose_target_if_offered','target',player=p,prop='Select target creature.',value=self.rows['Hill Giant']['csvid']);self.emit('seal_conditional_choice');self.emit('cast','source',value=1);self.emit('finish_conditional_choice',value=-1)
  self.emit('require_card','source',prop='in_hand',value=0);self.move('source','stack');self.stack=1;self.wallet[p]=list(ZERO)
  # Admission-only pilots stop here on the genuine missing-target bug. Scope
  # cases keep it nonfatal so independent physical outcomes remain observable.
  self.emit('require_spell_target_count' if k in ('cast_target','own_target') else 'assert_spell_target_count','source',value=1)
  self.emit('assert_stack',value=1);self.mana('assert_mana',p);self.emit('assert_unused_choices',value=0);self.emit('assert_choices_consumed')
 def run(self):
  p,q,k=self.owner,self.foe,self.mode;self.emit('turn',player=p);self.emit('present_ai_dialogs',value=1);self.fund(0,ZERO);self.fund(1,ZERO);self.done()
  if k in ('no_creature','shroud_only'):
   self.wallet[p]=self.cost('source');self.fund(p,self.wallet[p]);self.emit('cast','source',value=0);self.emit('require_card','source',prop='in_hand',value=1);self.done();return
  if k=='permanent_scope':
   self.cast_paid('walker');self.settle();self.move('walker','battlefield');self.tapped['walker']=0;self.emit('bind_permanent','walker',player=p,value=self.rows['Jace Beleren']['csvid'],index=-1);self.emit('assert_counter','walker',prop='loyalty',value=3);self.done()
  self.source()
  if k=='target_lost_before':
   self.cast_paid('kill',response=True,targets=('target',));self.settle(response=True)
   for r in ('source','kill','target'):self.move(r,'graveyard')
   self.done();self.shoot('external',player_target=p);self.life[p]-=2;self.done();return
  self.settle();self.move('source','graveyard');self.done()
  if k in ('cast_target','own_target'):return
  self.shoot('kill',target='target');self.move('target','graveyard');self.done()
  if k=='target_lost_after':
   self.shoot('external',player_target=p);self.done()
   self.shoot('own_damage',player_target=p);self.life[p]-=2;self.done();self.next_turn(q)
   self.shoot('expired',player_target=p);self.life[p]-=2;self.done();return
  # The only surviving creature has printed shroud. Thus no legal native late
  # target picker exists; nothing is queued or invented at prevention time.
  self.shoot('external');self.life[q]-=2;self.observe('protected','damage',0);self.emit('assert_counter','walker',prop='loyalty',value=3);self.done()
  self.shoot('own_damage');self.life[p]-=2;self.life[q]-=2;self.observe('protected','damage',2);self.done()
  self.shoot('walker_hit',target='walker');self.emit('assert_counter','walker',prop='loyalty',value=3);self.done()
  self.next_turn(q);self.observe('protected','damage',0);self.shoot('expired',target='walker');self.emit('assert_counter','walker',prop='loyalty',value=1);self.done()
def operations(raw):
 for s in raw:
  if s[0]=='choose_target_if_offered':yield dict(op=s[0],ref=s[1],player=s[4],prompt=s[3],value=s[5])
  elif s[0]=='seal_conditional_choice':yield dict(op=s[0])
  elif s[0]=='finish_conditional_choice':yield dict(op=s[0],value=s[5])
  elif s[0] in ('require_spell_target_count','assert_spell_target_count'):yield dict(op=s[0],ref=s[1],value=s[5])
  elif s[0]=='assert_counter':yield dict(op=s[0],ref=s[1],counter_kind=s[3],value=s[5])
  else:yield from inherited_operations([s])
def expand(name,c,d,s,selected,rows,oracle):
 validate_witnesses(oracle,rows);names={r['csvid']:n for n,r in rows.items()};zones={v:k for k,v in ZONES.items()};out=[]
 for v in selected:
  k,p=v.rsplit('_',1);b=Board(c,name,k,int(p),rows,oracle);b.run()
  out.append(dict(name=f'{PREFIX}_{c}_{v}',card=name,fixture='empty_main',seed=SEED,setup=[dict(ref=r,name=names[i],player=p,zone=zones[z],**({'state':['tapped' if f==1 else 'untapped']} if z==1 else {})) for r,p,z,i,f in b.setup],steps=list(operations(b.steps)),_recipe=dict(family=FAMILY,version=2,variant=v,params=d['params'],oracle_text=d['oracle_text'],covered_clauses=['Mandatory creature target at announcement, including own creature; no creature or only a shrouded creature denies casting. Actual paid removal before resolution prevents all shield effects. Removal after resolution leaves player/permanent protection, opponent-vs-own source exclusion and real end-of-turn expiry. Target counts, exact payments, source/helper/target graves, loyalty, damage and life are independently observed.'],untested_components=['Uncalibrated until actual runtime. No late native target chooser is queued or treated as the Oracle cast target. Positive optional reflection to a live target and source-characteristic reflection contrasts remain held until faithfully observable. Fatal admission-target guards stop unexecuted tails; nonfatal target-count assertions in scope cases expose the same binding bug without manufacturing any state.'])))
 return out


_AnnouncementBoard=Board
MODES=MODES+('reflect_live','decline_reflect')
class ReflectionBoard(_AnnouncementBoard):
 def build(self):
  super().build();self.add('external','Shock',self.foe,'hand')
 def run(self):
  p,q=self.owner,self.foe;self.emit('turn',player=p);self.emit('present_ai_dialogs',value=1);self.fund(0,ZERO);self.fund(1,ZERO);self.done()
  # This always declares and diagnoses the Oracle cast-time target first.
  self.source();self.settle();self.move('source','graveyard');self.done()
  self.cast_paid('external',player_target=p)
  if self.mode=='reflect_live':
   # Same fixed declared target, supplied only to the actual native late picker.
   # It is never counted as the missing Oracle announcement target.
   self.emit('choose_target_if_offered','target',player=p,prop='Select target creature.',value=self.rows['Hill Giant']['csvid']);self.emit('seal_conditional_choice');self.emit('resolve');self.emit('finish_conditional_choice',value=-1);self.emit('refresh');self.stack=0
   self.emit('assert_stack',value=0);self.emit('assert_unused_choices',value=0);self.emit('assert_choices_consumed');self.observe('target','damage',2)
  else:
   # The inspected native legacy permits cancellation of this actual picker.
   self.emit('choose_cancel_target',player=p);self.settle();self.observe('target','damage',0)
  self.move('external','graveyard');self.done()
def Board(c,name,mode,owner,rows,oracle):
 return (ReflectionBoard if mode in ('reflect_live','decline_reflect') else _AnnouncementBoard)(c,name,mode,owner,rows,oracle)
_reflection_expand=expand
def expand(name,c,d,s,selected,rows,oracle):
 out=_reflection_expand(name,c,d,s,selected,rows,oracle)
 for row in out:
  if row['_recipe']['variant'].startswith(('reflect_live_','decline_reflect_')):
   row['_recipe']['covered_clauses']=['The target creature is declared before ordinary source casting and the expected pending target-count1 assertion stays nonfatal, exposing the actual native binding defect. After source resolution a real opposing paid Shock targets the protected player. Its2 damage must be prevented. For the inspected actual native legacy picker, the same fixed declared creature is selected through a conditional exact target intent, or the actual optional picker is cancelled to decline reflection. Target damage is respectively2 or0, both players remain20, and exact source/helper costs and owner zones are observed. Native late input is diagnostic transport, never treated as correct Oracle announcement targeting.']
   row['_recipe']['untested_components']=['Uncalibrated positive optional-reflection pilot until actual runtime. Source-characteristic/protection contrasts remain follow-up scope. Original14 BODY/FULL preserved.']
 return out
