"""Actual typed hand/BF alternate payments; whole printed creatures retained."""
from pathlib import Path
from functools import lru_cache
from collections import Counter
import json
from death_counter_trigger_recipes import exact
from buyback_remaining_compositions_recipes import Board as PaidBoard
from upkeep_mandatory_payments_recipes import ZERO,ZONES
from activated_graveyard_retrieval_recipes import setup_record,action
from recipes import cost_from_oracle
FAMILY='hand_nonmana_creature_alternative_payments';PREFIX='HandNonmanaCreatureAlternativePaymentsRecipe';SEED=9022
PROFILE=Path(__file__).with_name('data')/'hand_nonmana_creature_alternative_payments_wave9_profiles.json'
RIDER,DELRAICH,DEMON,ZAHID=8330,4453,11113,18568
SOURCES=(RIDER,DELRAICH,DEMON,ZAHID)
VARIANTS={c:('alternative_0',) for c in SOURCES}
GAPS=['Initial real positive controls calibrate two-green hand exile, three-black creature sacrifices(+6life for Demon), and3U+artifact tap; all whole printed Oracle records/characteristics remain pinned. These sparse controls are not complete pilot closure.','Independent normal-fee/typed negative/countered-cost and printed Flying/Trample/land-count-transition scenes await root capture/calibration before a larger matrix. No full rider claim from an unexecuted prefix.','Only actual offered human cost menus and legal source-backed choices are supplied. No forced automatic AI identity, guessed fee enum, synthetic life/counter/tap/permission history, or inferred known failure. Partial cancellation/terminal-life branches remain held pending a genuine observable route.']
@lru_cache(maxsize=1)
def profiles():return json.loads(PROFILE.read_bytes())
def classify(r,c):
 p=profiles()['sources'].get(r.get('name',''))
 if c not in SOURCES or not p or p['registry']['csvid']!=c or not exact(p['oracle'],r) or r['layout']!='normal' or 'Creature' not in r['type_line']:raise ValueError('whole pinned hand-cast alternate creature required')
 return dict(csvid=c,model={RIDER:'exile_two_green_hand_cards',DELRAICH:'sacrifice_three_black_creatures',DEMON:'pay_six_life_and_sacrifice_three_black_creatures',ZAHID:'pay_three_U_and_tap_owned_untapped_artifact'}[c],printed_cost=r['mana_cost'],base=cost_from_oracle(r),alternative_mana=[3,0,1,0,0,0] if c==ZAHID else list(ZERO),life_fee=6 if c==DEMON else 0,power=r['power'],toughness=r['toughness'],keywords=r['keywords'],oracle_text=r['oracle_text'])
def variants(s):return list(VARIANTS[s['csvid']])
def require_variants(s,v):
 if not exact(v,variants(s)):raise ValueError('exact alternate-cost scope required')
def spec(d,r):
 p=profiles()['sources'].get(r.get('name','')) if r else None
 if not p:raise ValueError('source pin required')
 s=classify(r,p['registry']['csvid'])
 if d.get('family')!=FAMILY or type(d.get('version')) is not int or d['version']!=2 or not exact(d.get('params'),s) or d.get('oracle_text')!=r['oracle_text']:raise ValueError('exact version2 alternate-payment declaration required')
 require_variants(s,d.get('variants'));return dict(s,family=FAMILY)
def validate_witnesses(o,rows):
 p=profiles()
 if set(p)!={'sources','witnesses'} or {v['registry']['csvid'] for v in p['sources'].values()}!=set(SOURCES):raise ValueError('complete four-source profile required')
 for n,v in (p['sources']|p['witnesses']).items():
  if not exact(v,dict(oracle=o.get(n),registry=rows.get(n))) or rows[n]['kind']!='card' or o[n]['layout']!='normal':raise ValueError('whole source/witness drift '+n)
  if n in p['sources']:classify(o[n],rows[n]['csvid'])
class Board(PaidBoard):
 def build(self):
  p,q=self.owner,self.foe
  for s in (0,1):
   for i,n in enumerate(('Forest','Island','Mountain','Plains')*2):self.add(f'deck_{s}_{i}',n,s,'library')
  self.add('land0','Forest',p,'battlefield');self.add('land1','Mountain',p,'battlefield');self.add('foe_land','Plains',q,'battlefield')
  if self.csvid==RIDER:self.add('pitch0','Grizzly Bears',p,'hand');self.add('pitch1','Giant Growth',p,'hand')
  elif self.csvid in (DELRAICH,DEMON):
   for i in range(3):self.add('payer'+str(i),'Walking Corpse',p,'battlefield')
  else:self.add('payer','Spellbook',p,'battlefield')
 def pt(self,r):
  o=self.objects[r];record=self.oracle[o['name']]
  if o['name']=='Allosaurus Rider':n=1+sum(x['zone']=='battlefield' and x['player']==o['player'] and 'Land' in self.oracle[x['name']]['type_line'] for x in self.objects.values());return n,n
  return int(record['power']),int(record['toughness'])
 def state(self):
  self.emit('assert_unused_choices',value=0);universe=sorted({self.rows[o['name']]['csvid'] for o in self.objects.values()})
  for p in (0,1):
   self.emit('assert_life',player=p,value=self.life[p]);self.mana('assert_mana',p,self.pools[p]);self.emit('assert_shuffle_count',player=p,value=self.shuffles[p]);counts=Counter((self.rows[o['name']]['csvid'],'hand' if o['zone']=='pending' else o['zone']) for o in self.objects.values() if o['player']==p)
   for c in universe:
    for z,num in ZONES.items():self.emit('assert_zone_multiplicity',player=p,zone=num,index=c,value=counts[c,z])
   for i,r in enumerate(self.library[p]):self.emit('assert_zone_card',player=p,zone=2,index=i,value=self.rows[self.objects[r]['name']]['csvid'])
  for r,o in self.objects.items():
   if o['zone']!='battlefield':continue
   self.observe(r,'in_play',1);self.observe(r,'tapped',int(self.tapped[r]))
   if 'Creature' in self.oracle[o['name']]['type_line']:
    power,toughness=self.pt(r);self.observe(r,'power',power);self.observe(r,'toughness',toughness);self.observe(r,'damage',self.damage.get(r,0))
 def run(self):
  self.begin();p,c=self.owner,self.csvid;s=classify(self.oracle[self.name],c);self.fund(p,s['base'])
  # Full printed fee is genuinely available, so the actual source normal vs
  # alternate dialog is offered; the alternative still pays its own exact law.
  self.emit('choose_dialog',player=p,value=1 if c==ZAHID else 0)
  if c==RIDER:
   for r in ('pitch0','pitch1'):self.emit('choose_zone_card',player=p,value=self.rows[self.objects[r]['name']]['csvid'])
  elif c in (DELRAICH,DEMON):
   for i in range(3):self.emit('choose_target',ref='payer'+str(i),player=p)
  else:self.emit('choose_target',ref='payer',player=p)
  self.emit('cast',ref='source',value=1);self.emit('require_card',ref='source',prop='in_hand',value=0);self.pools[p]=[a-b for a,b in zip(s['base'],s['alternative_mana'])];self.life[p]-=s['life_fee']
  if c==RIDER:
   for r in ('pitch0','pitch1'):self.move(r,'exile')
  elif c in (DELRAICH,DEMON):
   for i in range(3):self.move('payer'+str(i),'graveyard')
  else:self.tapped['payer']=True
  self.move('source','pending');self.emit('assert_stack',value=1);self.emit('announce_spell',ref='source');self.state();self.settle();self.move('source','battlefield');self.tapped['source']=False;self.emit('bind_permanent_copy',ref='source',player=p,value=c);self.state()
def trial(c,n,v,rows,o):
 mode,p=v.rsplit('_',1);b=Board(c,n,mode,int(p),rows,o);b.run();return b
def expand(n,c,d,s,chosen,rows,o):
 require_variants(s,chosen);validate_witnesses(o,rows);names={r['csvid']:n for n,r in rows.items()};zones={i:z for z,i in ZONES.items()};out=[]
 for v in chosen:
  b=trial(c,n,v,rows,o);out.append(dict(name=f'{PREFIX}_{c}_{v}',card=n,fixture='empty_main',seed=SEED,setup=[setup_record(r,zones,names) for r in b.setup],steps=[action(r,zones) for r in b.steps],_recipe=dict(family=FAMILY,version=2,variant=v,params=d['params'],oracle_text=d['oracle_text'],untested_components=list(GAPS))))
 return out


# Only additive variants. The four alternative0 controls remain exact.
_CONTROL_TRIAL=trial
COMMON=('alternative_0','alternative_1','normal_0','normal_1','short_0','wrong_color_0','cancel_0','counter_0','replay_0','fresh_attack_0')
VARIANTS={c:COMMON for c in SOURCES}
VARIANTS[RIDER]+=('one_pitch_0','wrong_pitch_0','foe_pitch_0','multicolor_0','own_land_0','foe_land_0','remove_land_0','foreign_land_0','control_change_0','ground_block_0')
for c in (DELRAICH,DEMON):VARIANTS[c]+=('two_payers_0','wrong_payer_0','noncreature_payer_0','foe_payers_0','foreign_payers_0','trample_0')
VARIANTS[DEMON]+=('flight_ground_0',)
VARIANTS[ZAHID]+=('no_artifact_0','tapped_artifact_0','foe_artifact_0','short_alternative_0','fresh_artifact_0','foreign_payer_0','flight_ground_0','air_block_0')
NEGATIVE={'short','wrong_color','one_pitch','wrong_pitch','foe_pitch','two_payers','wrong_payer','noncreature_payer','foe_payers','no_artifact','tapped_artifact','foe_artifact','short_alternative'}
class MatrixBoard(Board):
 def drop(self,r):
  self.setup=[s for s in self.setup if s[0]!=r];o=self.objects.pop(r)
  if o['zone']=='library':self.library[o['player']].remove(r)
  for ledger in (self.true_owner,self.tapped,self.counters):ledger.pop(r,None)
 def change(self,r,*,name=None,player=None,zone=None,foreign=False,tapped=False):
  o=self.objects[r];o.update(name=name or o['name'],player=o['player'] if player is None else player,zone=zone or o['zone']);self.true_owner[r]=1-o['player'] if foreign else o['player'];self.tapped[r]=tapped;flags=(16 if foreign else 0)|(1 if tapped else 0);self.setup=[(s[0],o['player'],ZONES[o['zone']],self.rows[o['name']]['csvid'],flags) if s[0]==r else s for s in self.setup]
 def build(self):
  super().build();c,m,p,q=self.csvid,self.mode,self.owner,self.foe
  if m in NEGATIVE:
   for r in ('land0','land1'):self.change(r,tapped=True)
  if m in ('short','wrong_color'):
   if c==RIDER:self.change('pitch1',name='Forest')
   elif c in (DELRAICH,DEMON):self.drop('payer2')
   else:self.change('payer',name='Grizzly Bears')
  if c==RIDER:
   if m=='one_pitch':self.drop('pitch1')
   elif m=='wrong_pitch':self.change('pitch1',name='Forest')
   elif m=='foe_pitch':
    for r in ('pitch0','pitch1'):self.change(r,player=q)
   elif m=='multicolor':self.change('pitch0',name='Raging Kavu')
   if m in ('own_land','foe_land'):self.add('new_land','Island',q if m=='foe_land' else p,'hand')
   if m=='remove_land':self.add('remove','Stone Rain',p,'hand')
   if m=='foreign_land':self.change('land0',foreign=True)
   if m=='control_change':self.add('gift','Donate',p,'hand')
  elif c in (DELRAICH,DEMON):
   if m=='two_payers':self.drop('payer2')
   elif m=='wrong_payer':self.change('payer2',name='Grizzly Bears')
   elif m=='noncreature_payer':self.change('payer2',name='Phyrexian Arena')
   elif m=='foe_payers':
    for i in range(3):self.change('payer'+str(i),player=q)
   elif m=='foreign_payers':
    for i in range(3):self.change('payer'+str(i),foreign=True)
  elif c==ZAHID:
   if m=='no_artifact':self.change('payer',name='Grizzly Bears')
   elif m=='tapped_artifact':self.change('payer',tapped=True)
   elif m=='foe_artifact':self.change('payer',player=q)
   elif m=='fresh_artifact':self.change('payer',name='Memnite',zone='hand')
   elif m=='foreign_payer':self.change('payer',foreign=True)
  if m=='counter':self.add('answer','Counterspell',q,'hand')
  if m in ('ground_block','trample','flight_ground','air_block'):self.add('blocker','Air Elemental' if m=='air_block' or (c==DEMON and m=='trample') else 'Runeclaw Bear',q,'battlefield')
 def cost(self,r):
  if self.objects[r]['name']=='Memnite':
   if self.oracle['Memnite']['mana_cost']!='{0}':raise ValueError('exact printed zero-cost artifact required')
   return list(ZERO)
  return super().cost(r)
 def negative_cast(self):
  s=classify(self.oracle[self.name],self.csvid);wallet=list(ZERO)
  if self.mode in ('short','wrong_color'):
   wallet=list(s['base'])
   if self.mode=='short':wallet[0]-=1
   else:i=next(i for i in range(1,6) if wallet[i]);wallet[i]-=1;wallet[0]+=1
  elif self.csvid==ZAHID:
   wallet=list(s['alternative_mana'])
   if self.mode=='short_alternative':wallet[0]-=1
  self.fund(self.owner,wallet);self.emit('cast',ref='source',value=0);self.emit('assert_stack',value=0);self.observe('source','in_hand',1);self.state()
 def play(self):
  p,c=self.owner,self.csvid;s=classify(self.oracle[self.name],c);normal=self.mode=='normal';cancel=self.mode=='cancel';self.fund(p,s['base']);self.emit('choose_dialog',player=p,value=2 if cancel else (0 if c==ZAHID else 1) if normal else (1 if c==ZAHID else 0))
  if not normal and not cancel:
   if c==RIDER:
    for r in ('pitch0','pitch1'):self.emit('choose_zone_card',player=p,value=self.rows[self.objects[r]['name']]['csvid'])
   elif c in (DELRAICH,DEMON):
    # Exactly three interchangeable legal black bodies; native seat1 scans
    # and marks them automatically, with no unoffered TARGET input.
    if p==0:
     for i in range(3):self.emit('choose_target',ref='payer'+str(i),player=p)
   elif p==0:self.emit('choose_target',ref='payer',player=p)
  self.emit('cast',ref='source',value=0 if cancel else 1)
  if cancel:self.emit('assert_stack',value=0);self.observe('source','in_hand',1);self.state();return False
  self.emit('require_card',ref='source',prop='in_hand',value=0);fee=s['base'] if normal else s['alternative_mana'];self.pools[p]=[a-b for a,b in zip(s['base'],fee)]
  if not normal:
   self.life[p]-=s['life_fee']
   if c==RIDER:
    for r in ('pitch0','pitch1'):self.move(r,'exile')
   elif c in (DELRAICH,DEMON):
    for i in range(3):self.move('payer'+str(i),'graveyard')
   else:self.tapped['payer']=True
  self.move('source','pending');self.emit('assert_stack',value=1);self.emit('announce_spell',ref='source');self.state()
  if self.mode=='counter':
   q=self.foe;self.fund(q,self.cost('answer'));self.emit('cast_response',ref='answer',value=1);self.pools[q]=list(ZERO);self.emit('resolve_response');self.emit('refresh');self.move('answer','graveyard');self.move('source','graveyard');self.emit('assert_stack',value=0);self.state();return False
  self.settle();self.move('source','battlefield');self.tapped['source']=False;self.emit('bind_permanent_copy',ref='source',player=p,value=c);self.state();return True
 def age(self):
  for _ in range(2):
   for p in (0,1):self.fund(p,ZERO)
   self.emit('advance_scheduled_turn',value=1-self.current);self.current=1-self.current;self.emit('untap_step',player=self.current)
   for r,o in self.objects.items():
    if o['zone']=='battlefield' and o['player']==self.current:self.tapped[r]=False
  self.emit('turn',player=self.owner);self.state()
 def combat(self):
  self.age();m,c=self.mode,self.csvid;power,toughness=self.pt('source');self.emit('begin_attackers');self.emit('attack',ref='source',value=1);self.tapped['source']=True;self.emit('finish_attackers');self.settle();self.emit('begin_blockers');blocked=m in ('ground_block','trample','air_block');self.emit('block',ref='blocker',other='source',value=int(blocked));self.emit('advance_combat');self.emit('combat_damage');self.settle();self.emit('end_combat')
  if blocked:
   bp,bt=self.pt('blocker');self.move('blocker','graveyard');self.damage['source']=bp
   if 'Trample' in self.oracle[self.name]['keywords']:self.life[self.foe]-=max(0,power-bt)
  else:self.life[self.foe]-=power
  self.state()
 def land_action(self):
  p,q,m=self.owner,self.foe,self.mode
  if m=='foe_land':
   for seat in (0,1):self.fund(seat,ZERO)
   self.emit('advance_scheduled_turn',value=q);self.current=q;self.emit('untap_step',player=q);self.emit('turn',player=q)
  if m in ('own_land','foe_land'):
   self.emit('play_land',ref='new_land',value=1);self.move('new_land','battlefield');self.emit('refresh');seat=self.objects['new_land']['player'];self.emit('bind_permanent_copy',ref='new_land',player=seat,value=self.rows['Island']['csvid']);self.state()
  elif m=='remove_land':
   self.fund(p,self.cost('remove'));self.emit('choose_target',ref='land0',player=p);self.emit('cast',ref='remove',value=1);self.pools[p]=list(ZERO);self.settle();self.move('remove','graveyard');self.move('land0','graveyard');self.state()
  else:
   self.fund(p,self.cost('gift'));self.emit('choose_player',player=p,value=q);self.emit('choose_target',ref='source',player=p);self.emit('cast',ref='gift',value=1);self.pools[p]=list(ZERO);self.settle();self.move('gift','graveyard');self.objects['source']['player']=q;self.emit('bind_permanent_copy',ref='source',player=q,value=self.csvid);self.state()
 def run(self):
  self.begin();m=self.mode
  if m in NEGATIVE:self.negative_cast();return
  if m=='fresh_artifact':self.witness('payer');self.emit('bind_permanent_copy',ref='payer',player=self.owner,value=self.rows['Memnite']['csvid']);self.observe('payer','sick',1);self.state()
  if not self.play():return
  if m=='fresh_attack':self.emit('begin_attackers');self.emit('attack',ref='source',value=0);self.emit('finish_attackers');self.settle();self.state()
  elif m in ('own_land','foe_land','remove_land','control_change'):self.land_action()
  elif m in ('ground_block','trample','flight_ground','air_block'):self.combat()
def trial(c,n,v,rows,o):
 if v=='alternative_0':return _CONTROL_TRIAL(c,n,v,rows,o)
 mode,p=v.rsplit('_',1);b=MatrixBoard(c,n,mode,int(p),rows,o);b.run()
 if mode=='replay':
  run=list(b.steps);blank=('','','',0,0,0,0,0);b.steps=[('capture',*blank),*run,('record_state',*blank),('restore',*blank),*run,('assert_recorded_state',*blank)]
 return b
def typed_setup(row,zones,names):
 if row[4]:
  flags=[]
  if row[4]&1:flags.append('tapped')
  if row[4]&16:flags.append('opponent_owned')
  if row[4]&~17:raise ValueError('unsupported fixture state')
  return dict(ref=row[0],player=row[1],zone=zones[row[2]],name=names[row[3]],state=flags)
 return setup_record(row,zones,names)
def expand(n,c,d,s,chosen,rows,o):
 require_variants(s,chosen);validate_witnesses(o,rows);names={r['csvid']:n for n,r in rows.items()};zones={i:z for z,i in ZONES.items()};out=[]
 for v in chosen:
  b=trial(c,n,v,rows,o);out.append(dict(name=f'{PREFIX}_{c}_{v}',card=n,fixture='empty_main',seed=SEED,setup=[typed_setup(r,zones,names) for r in b.setup],steps=[action(r,zones) for r in b.steps],_recipe=dict(family=FAMILY,version=2,variant=v,params=d['params'],oracle_text=d['oracle_text'],untested_components=list(GAPS))))
 return out
