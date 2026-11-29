"""Real Dash payment, temporary Haste, owner return and printed riders."""
from pathlib import Path
from functools import lru_cache
from collections import Counter
import json,re
from death_counter_trigger_recipes import exact
from buyback_remaining_compositions_recipes import Board as PaidBoard
from upkeep_mandatory_payments_recipes import ZERO,ZONES
from activated_graveyard_retrieval_recipes import setup_record,action
from recipes import cost_from_oracle
FAMILY='dash_creature_payment_riders';PREFIX='DashCreaturePaymentRidersRecipe';SEED=9021
PROFILE=Path(__file__).with_name('data')/'dash_creature_payment_riders_wave9_profiles.json'
SHAMAN,FORERUNNERS,IMP,WARBRINGER,ZURGO=14667,14945,14988,15065,15068
SOURCES=(SHAMAN,FORERUNNERS,IMP,WARBRINGER,ZURGO)
VARIANTS={c:('dash_0',) for c in SOURCES}
GAPS=['Actual own-main paid Dash, real offered mode0, temporary Haste and native end-step return are explicit. No synthetic Dash/legacy/history flags or seeded cost reduction. AI optional mode is scripted only when actually offered.','Initial actual controls observe whole printed entry stats, fresh Dash attack and next-end-step owner return. Independent normal-cast, richer rider/block/reducer and actual owner/control-change contrasts follow in a separate matrix preserving captured controls.','There is no claimed arbitrary pause inside the nested Dash trigger or pre-cleanup phase selector. Correct Oracle expectation remains if real production ordering is wrong; physical return after real boundary is distinct from any unsupported exact UI timing claim.']
@lru_cache(maxsize=1)
def profiles():return json.loads(PROFILE.read_bytes())
def classify(r,c):
 p=profiles()['sources'].get(r.get('name',''));fee=re.search(r'Dash ((?:\{[^}]+\})+)',r.get('oracle_text',''))
 if c not in SOURCES or not p or p['registry']['csvid']!=c or not exact(p['oracle'],r) or r['layout']!='normal' or 'Dash' not in r['keywords'] or not fee:raise ValueError('whole pinned Dash creature required')
 return dict(csvid=c,printed_cost=r['mana_cost'],payment=cost_from_oracle(r),dash_cost=fee[1],dash_payment=cost_from_oracle(dict(mana_cost=fee[1])),power=r['power'],toughness=r['toughness'],keywords=r['keywords'],oracle_text=r['oracle_text'])
def variants(s):return list(VARIANTS[s['csvid']])
def require_variants(s,v):
 if not exact(v,variants(s)):raise ValueError('exact Dash scope required')
def spec(d,r):
 p=profiles()['sources'].get(r.get('name','')) if r else None
 if not p:raise ValueError('source pin required')
 s=classify(r,p['registry']['csvid'])
 if d.get('family')!=FAMILY or type(d.get('version')) is not int or d['version']!=2 or not exact(d.get('params'),s) or d.get('oracle_text')!=r['oracle_text']:raise ValueError('exact version2 Dash declaration required')
 require_variants(s,d.get('variants'));return dict(s,family=FAMILY)
def validate_witnesses(o,rows):
 p=profiles()
 if set(p)!={'sources','witnesses'} or {v['registry']['csvid'] for v in p['sources'].values()}!=set(SOURCES):raise ValueError('whole five-card profile required')
 for n,v in (p['sources']|p['witnesses']).items():
  if not exact(v,dict(oracle=o.get(n),registry=rows.get(n))) or rows[n]['kind']!='card' or o[n]['layout']!='normal':raise ValueError('source/witness drift '+n)
  if n in p['sources']:classify(o[n],rows[n]['csvid'])

class Board(PaidBoard):
 def build(self):
  self.pumps={};self.dashed=False
  for p in (0,1):
   for i,n in enumerate(('Forest','Island','Mountain','Plains')*2):self.add(f'deck_{p}_{i}',n,p,'library')
  self.add('companion','Grizzly Bears',self.owner,'battlefield');self.add('foe_creature','Hill Giant',self.foe,'battlefield')
 def pt(self,r):
  o=self.objects[r];rec=self.oracle[o['name']]
  if o['name']=='Kolaghan Forerunners':power=sum(x['zone']=='battlefield' and x['player']==o['player'] and 'Creature' in self.oracle[x['name']]['type_line'] for x in self.objects.values())
  else:power=int(rec['power'])
  extra=self.counters[r]+self.pumps.get(r,0);return power+extra,int(rec['toughness'])+extra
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
 def play(self):
  s=classify(self.oracle[self.name],self.csvid);wallet=[max(a,b) for a,b in zip(s['payment'],s['dash_payment'])];p=self.owner;self.fund(p,wallet);self.emit('choose_dialog',player=p,value=0);self.emit('cast',ref='source',value=1);self.emit('require_card',ref='source',prop='in_hand',value=0);self.pools[p]=[a-b for a,b in zip(wallet,s['dash_payment'])];self.move('source','pending');self.dashed=True;self.emit('assert_stack',value=1);self.emit('announce_spell',ref='source');self.state();self.settle();self.move('source','battlefield');self.emit('bind_permanent_copy',ref='source',player=p,value=self.csvid)
  if self.csvid==SHAMAN:self.pumps['source']=2
  self.state()
 def fresh_combat(self):
  p=self.owner;power=self.pt('source')[0];self.emit('begin_attackers');self.emit('attack',ref='source',value=1);self.tapped['source']=True;self.emit('finish_attackers');self.settle();self.emit('begin_blockers');self.emit('advance_combat');self.emit('combat_damage');self.settle();self.emit('end_combat');self.life[self.foe]-=power;self.state()
 def next_end(self):
  self.turn_next();self.pumps.clear()
  if self.dashed:self.move('source','hand');self.dashed=False
  self.state()
 def run(self):self.begin();self.play();self.fresh_combat();self.next_end()
def trial(c,n,v,rows,o):
 mode,p=v.rsplit('_',1);b=Board(c,n,mode,int(p),rows,o);b.run();return b
def expand(n,c,d,s,chosen,rows,o):
 require_variants(s,chosen);validate_witnesses(o,rows);names={r['csvid']:n for n,r in rows.items()};zones={i:z for z,i in ZONES.items()};out=[]
 for v in chosen:
  b=trial(c,n,v,rows,o);out.append(dict(name=f'{PREFIX}_{c}_{v}',card=n,fixture='empty_main',seed=SEED,setup=[setup_record(r,zones,names) for r in b.setup],steps=[action(r,zones) for r in b.steps],_recipe=dict(family=FAMILY,version=2,variant=v,params=d['params'],oracle_text=d['oracle_text'],untested_components=list(GAPS))))
 return out


# Captured dash0 remains the original exact control implementation above.
_CONTROL_TRIAL=trial
COMMON=('dash_0','dash_1','normal_0','normal_1','short_0','wrong_color_0','counter_0','bounce_0','destroy_0','owner_return_0','recast_0','snapshot_0')
VARIANTS={c:COMMON for c in SOURCES}
VARIANTS[SHAMAN]+=('own_entry_0','foe_entry_0','noncreature_entry_0','repeat_entry_0')
VARIANTS[FORERUNNERS]+=('own_count_0','foe_count_0','remove_companion_0','trample_0')
VARIANTS[IMP]+=('ground_block_0','air_block_0','cannot_block_0')
VARIANTS[WARBRINGER]+=('discount_0','two_discounts_0','foe_discount_0','discount_removed_0','normal_not_discounted_0')
VARIANTS[ZURGO]+=('block_one_0','block_two_0')

class MatrixBoard(Board):
 def build(self):
  super().build();m,p,q=self.mode,self.owner,self.foe;self.dash_refs=set()
  if m=='counter':self.add('answer','Counterspell',q,'hand')
  if m in ('bounce','destroy'):self.add('answer','Unsummon' if m=='bounce' else 'Murder',q,'hand')
  if m in ('owner_return','foe_discount'):self.add('gift','Donate',p,'hand')
  if m in ('own_entry','repeat_entry','own_count'):self.add('entrant','Grizzly Bears',p,'hand')
  if m=='repeat_entry':self.add('entrant2','Runeclaw Bear',p,'hand')
  if m in ('foe_entry','foe_count'):self.add('entrant','Ashcoat Bear',q,'hand')
  if m=='noncreature_entry':self.add('entrant','Spellbook',p,'hand')
  if m=='remove_companion':self.add('answer','Murder',q,'hand')
  if m=='trample':self.add('extra','Runeclaw Bear',p,'battlefield');self.add('blocker','Runeclaw Bear',q,'battlefield')
  if m in ('ground_block','air_block'):self.add('blocker','Grizzly Bears' if m=='ground_block' else 'Air Elemental',q,'battlefield')
  if m in ('cannot_block','block_one','block_two'):self.add('attacker','Air Elemental' if m=='cannot_block' else 'Raging Goblin' if m=='block_one' else 'Grizzly Bears',q,'battlefield')
  if m in ('discount','two_discounts','foe_discount','discount_removed','normal_not_discounted'):
   self.add('dasher','Ambuscade Shaman',p,'hand')
   if m=='two_discounts':self.add('provider2','Warbringer',p,'hand')
   if m=='discount_removed':self.add('answer','Murder',q,'hand')
 def cost(self,r):
  if self.objects[r]['name']=='Spellbook':
   if self.oracle['Spellbook']['mana_cost']!='{0}':raise ValueError('exact printed zero-cost witness required')
   return list(ZERO)
  return super().cost(r)
 def dash_fee(self,r):
  rec=self.oracle[self.objects[r]['name']];fee=re.search(r'Dash ((?:\{[^}]+\})+)',rec['oracle_text']);assert fee;out=cost_from_oracle(dict(mana_cost=fee[1]));p=self.objects[r]['player'];providers=sum(o['zone']=='battlefield' and o['player']==p and o['name']=='Warbringer' for o in self.objects.values());out[0]=max(0,out[0]-2*providers);return out
 def entered(self,r):
  o=self.objects[r]
  if 'Creature' in self.oracle[o['name']]['type_line']:
   n=sum(x['zone']=='battlefield' and x['player']==o['player'] and x['name']=='Ambuscade Shaman' for x in self.objects.values())
   if n:self.pumps[r]=self.pumps.get(r,0)+2*n
 def play_ref(self,r='source',*,normal=False,exact_dash=False,counter=False):
  p=self.objects[r]['player'];base=self.cost(r);dash=self.dash_fee(r);wallet=list(base) if normal else list(dash) if exact_dash else [max(a,b) for a,b in zip(base,dash)];self.fund(p,wallet)
  # Native dash() only offers its normal/Dash menu if the printed cost is
  # also affordable. Exact discounted Dash-only wallets use its actual default.
  if all(a>=b for a,b in zip(wallet,dash)) and all(a>=b for a,b in zip(wallet,base)):self.emit('choose_dialog',player=p,value=1 if normal else 0)
  self.emit('cast',ref=r,value=1);self.emit('require_card',ref=r,prop='in_hand',value=0);self.pools[p]=[a-b for a,b in zip(wallet,base if normal else dash)];self.move(r,'pending');self.emit('assert_stack',value=1);self.emit('announce_spell',ref=r);self.state()
  if not normal:self.dash_refs.add(r)
  if counter:
   q=1-p;self.fund(q,self.cost('answer'));self.emit('cast_response',ref='answer',value=1);self.pools[q]=list(ZERO);self.emit('resolve_response');self.emit('refresh');self.move('answer','graveyard');self.move(r,'graveyard');self.emit('assert_stack',value=0);self.state();return False
  self.settle();self.move(r,'battlefield');self.tapped[r]=False;self.emit('bind_permanent_copy',ref=r,player=p,value=self.rows[self.objects[r]['name']]['csvid']);self.entered(r);self.state();return True
 def ordinary_spell(self,r,target=None):
  p=self.objects[r]['player'];self.fund(p,self.cost(r))
  if target:self.emit('choose_target',ref=target,player=p)
  self.emit('cast',ref=r,value=1);self.emit('require_card',ref=r,prop='in_hand',value=0);self.pools[p]=list(ZERO);self.settle();permanent=any(k in self.oracle[self.objects[r]['name']]['type_line'] for k in ('Creature','Artifact','Enchantment'));self.move(r,'battlefield' if permanent else 'graveyard')
  if permanent:self.emit('bind_permanent_copy',ref=r,player=p,value=self.rows[self.objects[r]['name']]['csvid'],index=1 if self.csvid==SHAMAN and r=='entrant' and self.mode in ('own_entry','repeat_entry') else 0);self.entered(r)
 def transfer(self):
  p,q=self.owner,self.foe;self.fund(p,self.cost('gift'));self.emit('choose_player',player=p,value=q);self.emit('choose_target',ref='source',player=p);self.emit('cast',ref='gift',value=1);self.emit('require_card',ref='gift',prop='in_hand',value=0);self.pools[p]=list(ZERO);self.settle();self.move('gift','graveyard');self.objects['source']['player']=q;self.emit('bind_permanent_copy',ref='source',player=q,value=self.csvid);self.state()
 def next_end(self):
  returning=[r for r in self.dash_refs if self.objects[r]['zone']=='battlefield'];self.turn_next();self.pumps.clear()
  for r in sorted(returning):self.move(r,'hand')
  self.dash_refs.clear();self.state()
 def age(self):
  for _ in range(2):self.turn_next();self.pumps.clear()
  self.emit('turn',player=self.owner);self.state()
 def own_combat(self,*,fresh_allowed=True):
  m,p,q=self.mode,self.owner,self.foe;power=self.pt('source')[0];self.emit('begin_attackers');self.emit('attack',ref='source',value=int(fresh_allowed));self.tapped['source']=fresh_allowed;self.emit('finish_attackers');self.settle();self.emit('begin_blockers')
  blocked=m in ('trample','air_block')
  if m in ('trample','ground_block','air_block'):self.emit('block',ref='blocker',other='source',value=int(blocked))
  self.emit('advance_combat');self.emit('combat_damage');self.settle();self.emit('end_combat')
  if fresh_allowed:
   if m=='trample':self.move('blocker','graveyard');self.damage['source']=2;self.life[q]-=power-2
   elif m=='air_block':self.move('source','graveyard');self.damage['blocker']=power
   else:self.life[q]-=power
  self.state()
 def defensive_combat(self):
  self.age();self.turn_next();self.pumps.clear();self.emit('turn',player=self.foe);self.current=self.foe;self.emit('begin_attackers');self.emit('attack',ref='attacker',value=1);self.tapped['attacker']=True;self.emit('finish_attackers');self.settle();self.emit('begin_blockers');legal=self.mode=='block_one';self.emit('block',ref='source',other='attacker',value=int(legal));self.emit('advance_combat');self.emit('combat_damage');self.settle();self.emit('end_combat')
  if legal:self.move('attacker','graveyard');self.damage['source']=1
  else:self.life[self.owner]-=int(self.oracle[self.objects['attacker']['name']]['power'])
  self.state();self.next_end()
 def reject(self,r,wallet):
  p=self.objects[r]['player'];self.fund(p,wallet);self.emit('cast',ref=r,value=0);self.emit('assert_stack',value=0);self.observe(r,'in_hand',1);self.state()
 def reducer(self):
  m=self.mode;self.play_ref(normal=True)
  if m=='two_discounts':self.play_ref('provider2',normal=True)
  elif m=='foe_discount':self.transfer()
  elif m=='discount_removed':self.ordinary_spell('answer','source');self.move('source','graveyard');self.state()
  if m in ('foe_discount','discount_removed'):self.reject('dasher',[1,1,0,0,0,0]);return
  self.play_ref('dasher',normal=m=='normal_not_discounted',exact_dash=m!='normal_not_discounted');self.next_end()
 def run(self):
  self.begin();m=self.mode
  if m in ('short','wrong_color'):
   shape=classify(self.oracle[self.name],self.csvid);wallet=[min(a,b) for a,b in zip(shape['payment'],shape['dash_payment'])]
   if m=='short':wallet[next(i for i in range(6) if wallet[i])]-=1
   else:i=next(i for i in range(1,6) if wallet[i]);wallet[i]-=1;wallet[0]+=1
   self.reject('source',wallet);return
  if m in ('discount','two_discounts','foe_discount','discount_removed','normal_not_discounted'):self.reducer();return
  normal=m in ('normal','cannot_block','block_one','block_two');entered=self.play_ref(normal=normal,counter=m=='counter')
  if not entered:self.next_end();return
  if m in ('normal','normal'):
   self.own_combat(fresh_allowed=False);self.next_end();return
  if m in ('cannot_block','block_one','block_two'):self.defensive_combat();return
  if m in ('bounce','destroy'):
   self.ordinary_spell('answer','source');self.move('source','hand' if m=='bounce' else 'graveyard');self.state();self.next_end();return
  if m=='owner_return':self.transfer();self.next_end();return
  if m in ('own_entry','own_count','repeat_entry','foe_entry','foe_count','noncreature_entry'):
   self.ordinary_spell('entrant')
   if m=='repeat_entry':self.ordinary_spell('entrant2')
   self.state();self.next_end();return
  if m=='remove_companion':self.ordinary_spell('answer','companion');self.move('companion','graveyard');self.state();self.next_end();return
  self.own_combat();self.next_end()
  if m=='recast':
   before=len(self.steps);self.turn_next()
   if self.csvid==FORERUNNERS:
    # Real init_turn refresh is needed before re-casting a bounced creature;
    # the lightweight phase convenience does not rebuild the native summary.
    i=next(i for i in range(before,len(self.steps)) if self.steps[i][0]=='advance_turn');self.steps[i]=('advance_scheduled_turn','','','',0,self.owner,0,0,0)
   self.pumps.clear();self.emit('turn',player=self.owner);self.emit('bind_hand_copy',ref='source',player=self.owner,value=self.csvid);self.play_ref();self.own_combat();self.next_end()

def trial(c,n,v,rows,o):
 if v=='dash_0':return _CONTROL_TRIAL(c,n,v,rows,o)
 mode,p=v.rsplit('_',1);b=MatrixBoard(c,n,mode,int(p),rows,o);b.run()
 if mode=='snapshot':
  run=list(b.steps);blank=('','','',0,0,0,0,0);b.steps=[('capture',*blank),*run,('record_state',*blank),('restore',*blank),*run,('assert_recorded_state',*blank)]
 return b
