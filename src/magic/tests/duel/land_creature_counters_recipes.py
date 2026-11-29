"""Whole pinned conditional and granted mana sources."""
from pathlib import Path
from functools import lru_cache
import json
from death_counter_trigger_recipes import exact
from instant_sorcery_copy_effects_recipes import _EarlyBoard as Ledger
from upkeep_mandatory_payments_recipes import ZERO,ZONES
from modal_selected_effect_sets_recipes import operations as inherited_operations
from recipes import cost_from_oracle
FAMILY='land_creature_counters';PREFIX='LandCreatureCountersRecipe';SEED=9048
PROFILE=Path(__file__).parent/'data/land_creature_counters_wave9_profiles.json'
IDS={8243:'all_fresh',10629:'green_fresh',15671:'colorless_fresh_target',16926:'sorcery_desert_cost'}
MODES=('counter',)
@lru_cache(maxsize=1)
def profiles():return json.loads(PROFILE.read_bytes())
def parameters(o,c):return dict(csvid=c,printed_cost=o['mana_cost'],whole_clauses=o['oracle_text'].splitlines(),effect=IDS[c],printed_keywords=o['keywords'])
def classify(o,c):
 p=profiles()['sources'].get((o or {}).get('name'))
 if c not in IDS or not p or p['registry']['csvid']!=c or not exact(p['oracle'],o) or o.get('layout')!='normal':raise ValueError('Exact whole conditional mana source required')
 return parameters(o,c)
def variants(s):return [f'{k}_{p}' for k in MODES for p in (0,1)]
def spec(d,o):
 p=profiles()['sources'].get((o or {}).get('name'));s=classify(o,p['registry']['csvid']) if p else None
 if not s or d.get('family')!=FAMILY or d.get('version')!=2 or not exact(d.get('params'),s) or d.get('oracle_text')!=o['oracle_text'] or d.get('variants')!=variants(s):raise ValueError('Exact whole conditional mana matrix required')
 return dict(s,family=FAMILY)
def validate_witnesses(oracle,rows):
 for group in ('sources','witnesses'):
  for n,p in profiles()[group].items():
   if not exact(p,dict(oracle=oracle.get(n),registry=rows.get(n))):raise ValueError('Changed pinned conditional mana source/witness '+n)




class Board(Ledger):
 def build(self):
  p,q,c=self.owner,self.foe,self.csvid
  self.add('recipient','Darksteel Myr' if c==15671 else 'Grizzly Bears',p,'battlefield' if c==16926 else 'hand')
  if c in (8243,10629):self.add('older','Hill Giant',q,'battlefield')
  for seat,names in ((0,('Island','Plains','Swamp')),(1,('Forest','Mountain','Island'))):
   for i,n in enumerate(names):self.add(f'deck{seat}_{i}',n,seat,'library')
 def state(self):
  self.receipts(self.wallet)
  for p in (0,1):self.assert_top(p)
 def next_turn(self):
  assert self.wallet==[list(ZERO),list(ZERO)]
  self.emit('advance_turn');self.current=1-self.current;self.emit('untap_step',player=self.current);self.emit('turn',player=self.current)
  for r,o in self.objects.items():
   if o['zone']=='battlefield' and o['player']==self.current:self.tapped[r]=0
  self.done()
 def stats(self,count):
  c=self.csvid;self.observe('recipient','plus1_counters' if c!=16926 else 'minus1_counters',count)
  o=self.oracle[self.objects['recipient']['name']];sign=-1 if c==16926 else 1
  for stat in ('power','toughness'):self.observe('recipient',stat,int(o[stat])+sign*count)
  if 'older' in self.objects:self.observe('older','plus1_counters',0);self.observe('older','power',3);self.observe('older','toughness',3)
 def run(self):
  p,q,c=self.owner,self.foe,self.csvid;self.current=p;self.emit('turn',player=p);self.emit('present_ai_dialogs',value=1);self.fund(0,ZERO);self.fund(1,ZERO);self.done()
  self.emit('play_land','source',value=1);self.move('source','battlefield');self.tapped['source']=int(c in (10629,15671));self.emit('bind_permanent','source',player=p,value=c,index=-1);self.emit('require_card','source',prop='tapped',value=self.tapped['source']);self.done()
  # A real turn cycle establishes the ready source and old-entry contrast.
  self.next_turn();self.next_turn();self.emit('require_card','source',prop='tapped',value=0)
  if c!=16926:
   self.cast_paid('recipient');self.settle();self.move('recipient','battlefield');self.tapped['recipient']=0;self.emit('bind_permanent','recipient',player=p,value=self.rows[self.objects['recipient']['name']]['csvid'],index=-1);self.observe('recipient','sick',1)
  self.stats(0);self.done()
  self.wallet[p]=[1,0,0,0,0,0] if c==16926 else [0,0,1,1,0,0] if c==8243 else list(ZERO);self.fund(p,self.wallet[p]);self.emit('choose_activation_mode','source',player=p,prop='Pump Creatures' if c==8243 else 'Pump creatures' if c==10629 else 'Pump target creature' if c==15671 else 'Sacrifice for a counter',color=3 if c==10629 else 0,value=1)
  if c in (15671,16926):self.emit('choose_target','recipient',player=p)
  self.emit('activate','source',value=1);self.emit('require_activation_mode',value=1);self.wallet[p]=list(ZERO);self.tapped['source']=1
  if c==16926:self.move('source','graveyard');self.emit('require_card','source',prop='in_play',value=0)
  else:self.emit('require_card','source',prop='tapped',value=1)
  self.emit('assert_stack',value=1);self.stats(0);self.state();self.emit('assert_choices_consumed');self.settle();self.stats(1);self.done()
def operations(raw):
 for s in raw:
  if s[0]=='choose_activation_mode':yield dict(op=s[0],ref=s[1],player=s[4],mode_label=s[3],fallback_color=s[8],allow_auto_nonmana=bool(s[5]))
  elif s[0]=='require_activation_mode':yield dict(op=s[0],value=s[5])
  elif s[0]=='assert_counter':yield dict(op=s[0],ref=s[1],counter_kind=s[3],value=s[5])
  else:yield from inherited_operations([s])
def expand(name,c,d,s,selected,rows,oracle):
 validate_witnesses(oracle,rows);names={r['csvid']:n for n,r in rows.items()};zones={v:k for k,v in ZONES.items()};out=[]
 for v in selected:
  k,p=v.rsplit('_',1);b=Board(c,name,k,int(p),rows,oracle);b.run()
  out.append(dict(name=f'{PREFIX}_{c}_{v}',card=name,fixture='empty_main',seed=SEED,setup=[dict(ref=r,name=names[i],player=p,zone=zones[z],**({'state':['tapped' if f==1 else 'untapped']} if z==1 else {})) for r,p,z,i,f in b.setup],steps=list(operations(b.steps)),_recipe=dict(family=FAMILY,version=2,variant=v,params=d['params'],oracle_text=d['oracle_text'],covered_clauses=['Transport pilot only: actual source land play/tapped entry, real complete turn cycle/own untap, and actual paid creature spell entry/sickness establish history. Novijen paysGU and Oran-Rief taps to give a real fresh green Bear one+1 counter while an older foreign Hill Giant remains unchanged. Ruins targets the only freshly cast colorless Myr and must give exactly one+1 counter. Dunes pays1/taps/self-sacrifices at legal-main timing to give a real Bear one-1 counter. Counters remain absent while the ability is pending and apply only on resolution. Exact costs, pools, life, physical owner zones, P/T and ordered libraries are independent.'],untested_components=['Full matrices required before enrollment: ordinary mana modes, source costs/lifecycle, multiple/foreign/old entries and color/type/target restrictions, late entries and source/recipient responses, cleanup history, tax and repeated use. Dunes sorcery restriction, target death and actual Desert cost remain expansion work. No synthetic entry flags, counters/history, unavailable input or AI preference is Known.'])))
 return out


_CounterPilotBoard=Board
def variants(s):return [f'{k}_{p}' for k in MODES+(('two_fresh',) if s['csvid']==15671 else ()) for p in (0,1)]
class RuinsMultiplicityBoard(_CounterPilotBoard):
 def build(self):super().build();self.add('second','Hedron Crawler',self.owner,'hand')
 def cost(self,r):return list(ZERO) if self.oracle[self.objects[r]['name']]['mana_cost']=='{0}' else super().cost(r)
 def stats(self,count):
  super().stats(count);self.observe('second','plus1_counters',0);self.observe('second','power',0);self.observe('second','toughness',1)
 def run(self):
  p,q,c=self.owner,self.foe,self.csvid;self.current=p;self.emit('turn',player=p);self.emit('present_ai_dialogs',value=1);self.fund(0,ZERO);self.fund(1,ZERO);self.done()
  self.emit('play_land','source',value=1);self.move('source','battlefield');self.tapped['source']=int(c in (10629,15671));self.emit('bind_permanent','source',player=p,value=c,index=-1);self.emit('require_card','source',prop='tapped',value=self.tapped['source']);self.done()
  # A real turn cycle establishes the ready source and old-entry contrast.
  self.next_turn();self.next_turn();self.emit('require_card','source',prop='tapped',value=0)
  if c!=16926:
   self.cast_paid('recipient');self.settle();self.move('recipient','battlefield');self.tapped['recipient']=0;self.emit('bind_permanent','recipient',player=p,value=self.rows[self.objects['recipient']['name']]['csvid'],index=-1);self.observe('recipient','sick',1)
  self.cast_paid('second');self.settle();self.move('second','battlefield');self.tapped['second']=0;self.emit('bind_permanent','second',player=p,value=self.rows['Hedron Crawler']['csvid'],index=-1);self.observe('second','sick',1)
  self.stats(0);self.done()
  self.wallet[p]=[1,0,0,0,0,0] if c==16926 else [0,0,1,1,0,0] if c==8243 else list(ZERO);self.fund(p,self.wallet[p]);self.emit('choose_activation_mode','source',player=p,prop='Pump Creatures' if c==8243 else 'Pump creatures' if c==10629 else 'Pump target creature' if c==15671 else 'Sacrifice for a counter',color=3 if c==10629 else 0,value=1)
  if c in (15671,16926):self.emit('choose_target','recipient',player=p)
  self.emit('activate','source',value=1);self.emit('require_activation_mode',value=1);self.wallet[p]=list(ZERO);self.tapped['source']=1
  if c==16926:self.move('source','graveyard');self.emit('require_card','source',prop='in_play',value=0)
  else:self.emit('require_card','source',prop='tapped',value=1)
  self.emit('assert_stack',value=1);self.stats(0);self.state();self.emit('assert_choices_consumed');self.settle();self.stats(1);self.done()
def Board(c,name,mode,owner,rows,oracle):return (RuinsMultiplicityBoard if mode=='two_fresh' else _CounterPilotBoard)(c,name,mode,owner,rows,oracle)
_CounterPilotExpand=expand
def expand(name,c,d,s,selected,rows,oracle):
 out=_CounterPilotExpand(name,c,d,s,selected,rows,oracle)
 for row in out:
  if row['_recipe']['variant'].startswith('two_fresh_'):
   row['_recipe']['covered_clauses']=['Transport multiplicity control only: real Ruins land play/tapped entry and actual next-own untap, followed by actual paid Darksteel Myr and Hedron Crawler casts in the same turn. The actual Pump target creature mode selects only the newly entered Myr. Its printed targeted ability must add exactly ONE+1 counter to that Myr, independently of how many other creatures entered. Crawler must remain0 counters/0/1. Pending Myr counters remain0; after actual resolution correct Myr is1 counter/1/2. Costs, life, pools, both actual creature entries/sickness, physical zones and ordered libraries remain independent. No manually assigned fresh flags, counters or callback history.']
   row['_recipe']['untested_components']=['Pilot only: the complete four-card counter-land matrices remain required. Actual runtime must qualify any multiplicity failure before Known; source-loop inspection alone is insufficient. Other old/colored/foreign and late-entry targets, cleanup, costs/tax, source/recipient lifecycle and countering remain expansion.']
 return out


_OriginalCounterBoard=Board
COMMON=('entry','wrong_turn_land','second_land_denied','ordinary_mana','ordinary_with_fee','mana_tax','bounce_replay','removed','tax','opposing_turn','tapped_denied','ability_countered','recipient_bounced_pending')
HISTORY=('old_only','no_creatures','noncreature','countered_creature','wrong_color','foreign','multiple','mixed_colors','late_entry','late_foreign','late_colorless','repeat','source_bounced_pending')
DUNES=('no_creatures','noncreature','countered_creature','wrong_color','foreign','short_fee','combat_denied','pending_stack','one_toughness','indestructible')
def variants(s):
 c=s['csvid'];modes=MODES+(('two_fresh',) if c==15671 else ())+COMMON+(DUNES if c==16926 else HISTORY)+(('shroud',) if c in (8243,10629) else ())+(('missing_green','missing_blue') if c==8243 else ())
 return [f'{k}_{p}' for k in modes for p in ((0,) if c==16926 and k=='ordinary_with_fee' else (0,1))]

class MatrixBoard(_CounterPilotBoard):
 def build(self):
  c,k,p,q=self.csvid,self.mode,self.owner,self.foe;self.counters={};self.fresh=set()
  if k not in ('no_creatures','entry','wrong_turn_land','second_land_denied'):
   name='Spellbook' if k=='noncreature' else 'Blastoderm' if k=='shroud' else 'Raging Goblin' if k=='one_toughness' else 'Darksteel Myr' if c==16926 and k=='indestructible' else 'Hill Giant' if k=='wrong_color' else 'Shimmer Myr' if c==15671 and k in ('foreign','opposing_turn') else 'Darksteel Myr' if c==15671 else 'Ashcoat Bear' if k in ('foreign','opposing_turn') else 'Grizzly Bears'
   self.add('recipient',name,q if k=='foreign' else p,'battlefield' if c==16926 and k not in ('noncreature','countered_creature') else 'hand')
  if k in ('multiple','mixed_colors','repeat'):self.add('second','Hedron Crawler' if c==15671 else 'Hill Giant' if k=='mixed_colors' else 'Ashcoat Bear',p,'hand')
  if k in ('late_entry','late_foreign','late_colorless'):self.add('late','Shimmer Myr' if k=='late_colorless' else 'Ashcoat Bear',q if k=='late_foreign' else p,'hand')
  if k in ('bounce_replay','source_bounced_pending','recipient_bounced_pending'):self.add('answer','Boomerang',q if k.endswith('_pending') else p,'hand')
  if k=='removed':self.add('answer','Stone Rain',p,'hand')
  if k in ('ability_countered','countered_creature'):self.add('counter','Voidslime' if k=='ability_countered' else 'Counterspell',q,'hand')
  if k in ('tax','mana_tax'):self.add('taxer','Suppression Field',p,'hand')
  if k=='tapped_denied':self.add('carrier','Icy Manipulator',q,'battlefield')
  if k=='second_land_denied':self.add('second_land','Forest',p,'hand')
  if k=='pending_stack':self.add('parent','Shock',q,'hand')
  for seat,names in ((0,('Island','Plains','Swamp')),(1,('Forest','Mountain','Island'))):
   for i,n in enumerate(names):self.add(f'deck{seat}_{i}',n,seat,'library')
 def cost(self,r):
  o=self.oracle[self.objects[r]['name']]
  return list(ZERO) if o['mana_cost'] in ('','{0}') else cost_from_oracle(o)
 def is_creature(self,r):return 'Creature' in self.oracle[self.objects[r]['name']]['type_line']
 def state(self):
  super().state()
  if self.objects['source']['zone']=='battlefield':self.observe('source','tapped',self.tapped['source'])
  for r,o in self.objects.items():
   if o['zone']=='battlefield' and self.is_creature(r):
    n=self.counters.get(r,0);sign=-1 if self.csvid==16926 else 1;self.observe(r,'minus1_counters' if sign==-1 else 'plus1_counters',n)
    for stat in ('power','toughness'):self.observe(r,stat,int(self.oracle[o['name']][stat])+sign*n)
 def next_turn(self):super().next_turn();self.fresh.clear()
 def own_next(self):self.next_turn();self.next_turn()
 def opening(self):
  self.current=self.owner;self.emit('turn',player=self.current);self.emit('present_ai_dialogs',value=1);self.fund(0,ZERO);self.fund(1,ZERO);self.done()
 def enter(self,r):
  self.move(r,'battlefield');self.tapped[r]=0;self.counters[r]=0;self.fresh.add(r);self.emit('bind_permanent',r,player=self.objects[r]['player'],value=self.rows[self.objects[r]['name']]['csvid'],index=-1)
  if self.is_creature(r):self.observe(r,'sick',1)
 def entry(self):
  self.emit('play_land','source',value=1);self.move('source','battlefield');self.tapped['source']=int(self.csvid in (10629,15671));self.emit('bind_permanent','source',player=self.owner,value=self.csvid,index=-1);self.emit('require_card','source',prop='tapped',value=self.tapped['source']);self.done()
 def cast_recipient(self,r='recipient'):
  self.cast_paid(r)
  if self.mode=='countered_creature' and r=='recipient':self.cast_paid('counter',response=True);self.settle(response=True);self.move(r,'graveyard');self.move('counter','graveyard');self.done();return
  self.settle();self.enter(r);self.done()
 def bounce(self,r):
  self.cast_paid('answer',targets=(r,));self.settle();self.move('answer','graveyard');self.move(r,'hand');self.counters[r]=0;self.fresh.discard(r);self.emit('bind_hand',r,player=self.objects[r]['player'],value=self.rows[self.objects[r]['name']]['csvid'],index=-1);self.done()
 def label(self):return 'Pump Creatures' if self.csvid==8243 else 'Pump creatures' if self.csvid==10629 else 'Pump target creature' if self.csvid==15671 else 'Sacrifice for a counter'
 def fallback(self,*,short=None,pending=False):
  p,c=self.owner,self.csvid;self.wallet[p]=list(ZERO)
  if short=='missing_green':self.wallet[p][2]=1
  elif short=='missing_blue':self.wallet[p][3]=1
  elif c==16926 and short!='short_fee':self.wallet[p][0]=1
  self.fund(p,self.wallet[p]);self.emit('choose_activation_mode','source',player=p,prop=self.label(),color=0,value=1)
  if c in (15671,16926) and 'recipient' in self.objects:self.emit('choose_target','recipient',player=p)
  self.emit('activate','source',value=1);self.emit('require_activation_mode',value=0);self.emit('require_card','source',prop='tapped',value=1);self.tapped['source']=1;self.wallet[p][0]+=1;self.emit('assert_stack',value=1 if pending else 0)
  if pending:self.state();self.emit('assert_choices_consumed')
  else:self.done()
 def mana_mode(self):
  p,c,k=self.owner,self.csvid,self.mode;fee=k in ('ordinary_with_fee','mana_tax');intent=c==10629
  self.wallet[p]=list(ZERO)
  if fee and c!=16926:
   self.wallet[p]=[2,0,1 if c==8243 else 0,1 if c==8243 else 0,0,0];intent=True
  if k=='ordinary_with_fee' and c==16926:self.wallet[p][0]=1;intent=True
  self.fund(p,self.wallet[p])
  if intent:self.emit('choose_activation_mode','source',player=p,prop='Get mana',color=3 if c==10629 else 0,value=0)
  self.emit('activate','source',value=1)
  if intent:self.emit('require_activation_mode',value=1)
  self.emit('require_card','source',prop='tapped',value=1);self.tapped['source']=1;self.wallet[p][3 if c==10629 else 0]+=1;self.emit('assert_stack',value=0);self.done()
 def effect(self,target='recipient'):
  c=self.csvid
  if c in (15671,16926):rs=[target] if target in self.objects and self.objects[target]['zone']=='battlefield' else []
  else:rs=[r for r in self.fresh if self.objects[r]['zone']=='battlefield' and self.is_creature(r) and (c==8243 or 'G' in self.oracle[self.objects[r]['name']]['colors'])]
  for r in rs:
   self.counters[r]=self.counters.get(r,0)+1
   if c==16926 and int(self.oracle[self.objects[r]['name']]['toughness'])<=self.counters[r]:self.move(r,'graveyard');self.fresh.discard(r);self.emit('require_card',r,prop='in_play',value=0)
 def value(self,target='recipient'):
  p,q,c,k=self.owner,self.foe,self.csvid,self.mode;self.wallet[p]=[1 if c==16926 else 0,0,1 if c==8243 else 0,1 if c==8243 else 0,0,0]
  if k=='tax':self.wallet[p][0]+=2
  self.fund(p,self.wallet[p]);self.emit('choose_activation_mode','source',player=p,prop=self.label(),color=3 if c==10629 else 0,value=1)
  if c in (15671,16926):self.emit('choose_target',target,player=p)
  self.emit('activate','source',value=1);self.emit('require_activation_mode',value=1);self.wallet[p]=list(ZERO);self.tapped['source']=1;self.stack=1
  if c==16926:self.move('source','graveyard');self.emit('require_card','source',prop='in_play',value=0)
  else:self.emit('require_card','source',prop='tapped',value=1)
  self.emit('assert_stack',value=1);self.state();self.emit('assert_choices_consumed')
  if k=='ability_countered':self.cast_paid('counter');self.settle();self.move('counter','graveyard')
  elif k in ('source_bounced_pending','recipient_bounced_pending'):
   r='source' if k=='source_bounced_pending' else target;self.cast_paid('answer',targets=(r,));self.settle();self.move('answer','graveyard');self.move(r,'hand');self.counters[r]=0;self.fresh.discard(r);self.emit('bind_hand',r,player=self.objects[r]['player'],value=self.rows[self.objects[r]['name']]['csvid'],index=-1)
  elif k in ('late_entry','late_foreign','late_colorless'):
   self.cast_paid('late');self.settle();self.enter('late')
  else:self.settle()
  if k!='ability_countered':self.effect(target)
  self.done()
 def run(self):
  p,q,c,k=self.owner,self.foe,self.csvid,self.mode;self.opening()
  if k=='wrong_turn_land':self.current=q;self.emit('turn',player=q);self.emit('play_land','source',value=0);self.emit('require_card','source',prop='in_hand',value=1);self.done();return
  self.entry()
  if k=='entry':return
  if k=='second_land_denied':self.emit('play_land','second_land',value=0);self.emit('require_card','second_land',prop='in_hand',value=1);self.done();return
  self.own_next();self.emit('require_card','source',prop='tapped',value=0)
  if k=='removed':self.cast_paid('answer',targets=('source',));self.settle();self.move('answer','graveyard');self.move('source','graveyard');self.done();return
  if k=='bounce_replay':self.bounce('source');self.own_next();self.entry();self.own_next()
  if k in ('tax','mana_tax'):self.cast_paid('taxer');self.settle();self.move('taxer','battlefield');self.tapped['taxer']=0;self.done()
  if k=='opposing_turn':self.next_turn()
  if k=='tapped_denied':
   self.wallet[q]=[1,0,0,0,0,0];self.fund(q,self.wallet[q]);self.emit('choose_target','source',player=q);self.emit('activate','carrier',value=1);self.wallet[q]=list(ZERO);self.tapped['carrier']=1;self.emit('assert_stack',value=1);self.settle();self.tapped['source']=1;self.done();self.emit('activate','source',value=0);self.done();return
  if k=='ordinary_mana':self.mana_mode();return
  if 'recipient' in self.objects and self.objects['recipient']['zone']=='hand':self.cast_recipient()
  if k in ('ordinary_with_fee','mana_tax'):self.mana_mode();return
  if k=='old_only':self.own_next()
  if k in ('multiple','mixed_colors'):self.cast_recipient('second')
  if k=='combat_denied':self.emit('begin_attackers');self.emit('finish_attackers')
  if k=='pending_stack':self.cast_paid('parent',player_target=p);self.fallback(pending=True);self.settle();self.move('parent','graveyard');self.life[p]-=2;self.done();return
  unavailable=c in (15671,16926) and k in ('no_creatures','noncreature','countered_creature') or c==15671 and k in ('old_only','wrong_color') or c==16926 and k in ('opposing_turn','short_fee','combat_denied') or k in ('missing_green','missing_blue')
  if unavailable:self.fallback(short=k);return
  self.value()
  if k=='repeat':self.own_next();self.cast_recipient('second');self.value('second')

def Board(c,name,mode,owner,rows,oracle):return _OriginalCounterBoard(c,name,mode,owner,rows,oracle) if mode in ('counter','two_fresh') else MatrixBoard(c,name,mode,owner,rows,oracle)
_FullCounterExpand=expand
def expand(name,c,d,s,selected,rows,oracle):
 out=_FullCounterExpand(name,c,d,s,selected,rows,oracle)
 for row in out:
  if row['_recipe']['variant'].rsplit('_',1)[0] not in ('counter','two_fresh'):
   row['_recipe']['covered_clauses']=['Whole pinned Oracle and independent printed costs/effects. Actual land play/tapped entry, own next untap, wrong/second land play, removal/bounce/replay, ordinary mana/fee reserve and tax exception, exact taxed nonmana abilities, tap denial and opposing turn. Real paid creature entries/countered spells, old/empty/noncreature/color/foreign/shroud histories, multiple mixed entries, actual Flash entries while the ability is pending, real cleanup and repeat. Novijen all fresh creatures; Oran-Rief only green fresh creatures; Ruins exactly one counter on the selected fresh colorless creature independently from other entries; Dunes1/T/self-sacrifice at own legal sorcery timing, contrasting actual opposing turn/combat/pending spell and target death despite indestructible. Actual paid source/recipient bounce or ability countering, pending-versus-resolution counter timing, exact counters/P/T, mana, life, physical owner zones and ordered libraries. Conditional mode guards stop unavailable actions before unexecuted tails; no history/counter flags are assigned.']
   row['_recipe']['untested_components']=['Arbitrary source control/color/type changes, multiplayer and broader replacement/multiplier effects remain later work. Dunes funded optional ordinary mode is explicit only for human0; no unoffered AI preference is asserted. Correct unavailable-target modes use a qualified actual source-bound request and legal mana fallback, with conditional followups discarded on denial; no raw availability probe or H may be Known. Full matrices retain the original10 literal pilot BODY/FULL rows.']
 return out
