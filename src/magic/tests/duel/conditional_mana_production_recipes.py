"""Whole pinned conditional and granted mana sources."""
from pathlib import Path
from functools import lru_cache
import json
from death_counter_trigger_recipes import exact
from instant_sorcery_copy_effects_recipes import _EarlyBoard as Ledger
from upkeep_mandatory_payments_recipes import ZERO,ZONES
from modal_selected_effect_sets_recipes import operations as inherited_operations
from recipes import cost_from_oracle
FAMILY='conditional_mana_production';PREFIX='ConditionalManaProductionRecipe';SEED=9046
PROFILE=Path(__file__).parent/'data/conditional_mana_production_wave9_profiles.json'
IDS={12681:'lantern_land_grant',16803:'artifact_life_gate',16863:'five_color_filter',18910:'dragon_gold_draw'}
MODES=('printed_modes',)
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
  if c==12681:self.add('land','Forest',p,'battlefield');self.add('spender0','Shock',p,'hand');self.add('spender1','Shock',p,'hand')
  if c==16803:
   if p==0:self.add('artifact','Spellbook',p,'battlefield')
   self.add('spender','Shock' if p==0 else 'Expedition Map',p,'hand')
  if c==16863:self.add('spender','Maelstrom Archangel',p,'hand')
  if c==18910:self.add('dragon','Shivan Dragon',p,'hand')
  for seat,names in ((0,('Island','Plains','Swamp')),(1,('Forest','Mountain','Island'))):
   for i,n in enumerate(names):self.add(f'deck{seat}_{i}',n,seat,'library')
 def state(self):
  self.receipts(self.wallet)
  for p in (0,1):self.assert_top(p)
 def opening(self):
  p,c=self.owner,self.csvid;self.emit('turn',player=p);self.emit('present_ai_dialogs',value=1);self.fund(0,ZERO);self.fund(1,ZERO);self.done()
  if c in (12681,18910):self.cast_paid('source');self.settle();self.move('source','battlefield')
  else:self.emit('play_land','source',value=1);self.move('source','battlefield')
  self.tapped['source']=0;self.emit('bind_permanent','source',player=p,value=c,index=-1);self.observe('source','tapped',0);self.done()
 def mana_red(self,r='source'):
  self.emit('choose_color',player=self.owner,value=4);self.emit('activate',r,value=1);self.wallet[self.owner][4]+=1;self.tapped[r]=1;self.emit('assert_stack',value=0);self.observe(r,'tapped',1);self.mana('assert_mana',self.owner,self.wallet[self.owner])
 def spend(self,r,shock=False):
  p=self.owner
  if shock:self.emit('choose_player',player=p,value=self.foe)
  self.emit('cast',r,value=1);self.move(r,'stack');self.wallet[p]=list(ZERO);self.emit('assert_stack',value=1);self.mana('assert_mana',p);self.settle()
  if shock:self.move(r,'graveyard');self.life[self.foe]-=2
  else:self.move(r,'battlefield');self.tapped[r]=0
  self.done()
 def run(self):
  p,q,c=self.owner,self.foe,self.csvid;self.opening()
  if c==12681:
   self.mana_red();self.done();self.spend('spender0',True);self.mana_red('land');self.observe('source','tapped',1);self.done();self.spend('spender1',True)
  elif c==16803:
   if p==0:self.mana_red();self.life[p]-=1
   else:self.emit('activate','source',value=1);self.wallet[p][0]+=1;self.tapped['source']=1;self.emit('assert_stack',value=0)
   self.done();self.spend('spender',p==0)
  elif c==16863:
   self.wallet[p]=[5,0,0,0,0,0];self.fund(p,self.wallet[p]);self.emit('choose_activation_mode','source',player=p,prop='Get 5 mana any compination',color=4,value=0)
   for color in (5,2,1,4,3):self.emit('choose_color',player=p,value=color)
   self.emit('activate','source',value=1);self.emit('require_activation_mode',value=1);self.wallet[p]=[0,1,1,1,1,1];self.tapped['source']=1;self.emit('assert_stack',value=0);self.mana('assert_mana',p,self.wallet[p]);self.done();self.spend('spender')
  else:
   self.emit('assert_counter','source',prop='gold',value=0);self.cast_paid('dragon');self.settle();self.move('dragon','battlefield');self.tapped['dragon']=0;self.emit('bind_permanent','dragon',player=p,value=self.rows['Shivan Dragon']['csvid'],index=-1);self.emit('assert_counter','source',prop='gold',value=1);self.observe('source','tapped',0);self.done();self.emit('choose_activation_mode','source',player=p,prop='Draw a card',color=4,value=1);self.emit('activate','source',value=1);self.emit('require_activation_mode',value=1);self.tapped['source']=1;self.emit('assert_stack',value=1);self.emit('assert_counter','source',prop='gold',value=0);self.state();self.settle()
   # Observe owner-zone/library receipts without binding a potentially absent
   # hand object. This safely retains a genuine missing-draw bug as assertions.
   drawn=self.library[p][0];self.move(drawn,'hand');self.done()
def operations(raw):
 for s in raw:
  if s[0]=='choose_activation_mode':yield dict(op=s[0],ref=s[1],player=s[4],mode_label=s[3],fallback_color=s[8],allow_auto_nonmana=bool(s[5]))
  elif s[0]=='require_activation_mode':yield dict(op=s[0],value=s[5])
  elif s[0]=='choose_mana_source':yield dict(op=s[0],ref=s[1])
  elif s[0]=='assert_counter':yield dict(op=s[0],ref=s[1],counter_kind=s[3],value=s[5])
  else:yield from inherited_operations([s])
def expand(name,c,d,s,selected,rows,oracle):
 validate_witnesses(oracle,rows);names={r['csvid']:n for n,r in rows.items()};zones={v:k for k,v in ZONES.items()};out=[]
 for v in selected:
  k,p=v.rsplit('_',1);b=Board(c,name,k,int(p),rows,oracle);b.run()
  out.append(dict(name=f'{PREFIX}_{c}_{v}',card=name,fixture='empty_main',seed=SEED,setup=[dict(ref=r,name=names[i],player=p,zone=zones[z],**({'state':['tapped' if f==1 else 'untapped']} if z==1 else {})) for r,p,z,i,f in b.setup],steps=list(operations(b.steps)),_recipe=dict(family=FAMILY,version=2,variant=v,params=d['params'],oracle_text=d['oracle_text'],covered_clauses=['Transport pilots only. Actual paid artifacts/land plays. Lantern makesR itself and its actually controlled Forest makesR while Lantern remains tapped, with both outputs spent on real Shock. Spire controller0 pays1life and makesR only with an actual artifact; controller1 has no controlled artifact and must makeC, spent on Map. Cataracts pays exactly5 and produces one each WUBRG, really spent on a five-color creature. Hoard observes real Dragon cast/entry and gold1, real nonmana draw activation removing gold as cost, then correct owner hand/library draw expectations without a missing-object lookup. Exact pools, life, zones, libraries and tap state are independent.'],untested_components=['Full matrix required before enrollment. Lantern foreign/new lands and provider removal, Spire artifact changes/colored controller1 and life/ordinary modes, Cataracts indestructible/ordinaryC/all combinations/fee boundaries, Hoard its mana mode, Dragon control/type/entry/countering/lifecycle and repeated draw remain expansion tasks. No unoffered color or arbitrary AI choice is Known.'])))
 return out


_ManaPilotBoard=Board
COMMON=('entry','bounce_replay','removed','tax','opposing_turn','tapped_denied')
LAND=('wrong_turn_land','second_land_denied','ordinary_mana')
EXTRA={12681:('insufficient_cast','countered','black','blue','green','white','land_black','land_blue','land_green','land_white','new_land','foreign_land','provider_removed','provider_bounced','artifact_land','repeat'),
16803:LAND+('no_artifact','foreign_artifact','artifact_added','artifact_removed','black','blue','green','white','ordinary_with_artifact','payment_red','repeat'),
16863:LAND+('five_black','five_blue','five_green','five_red','five_white','mixed','reserve','short_four','ordinary_reserve'),
18910:('insufficient_cast','countered','mana_red','mana_black','mana_blue','mana_green','mana_white','foreign_dragon','non_dragon','prior_dragon','countered_dragon','tapped_trigger','two_dragons','repeat_draw','reset_gold','mana_preserves_gold','draw_tax','ability_countered','source_bounced_pending')}
HUMAN_ONLY={(16803,k) for k in ('black','blue','green','white','ordinary_with_artifact','repeat')}
def variants(s):return [f'{k}_{p}' for k in MODES+COMMON+EXTRA[s['csvid']] for p in ((0,) if (s['csvid'],k) in HUMAN_ONLY else (0,1))]

class MatrixBoard(_ManaPilotBoard):
 def build(self):
  p,q,c,k=self.owner,self.foe,self.csvid,self.mode;self.gold=0
  if c==12681:
   self.add('land','Darksteel Citadel' if k=='artifact_land' else 'Forest',p,'hand' if k=='new_land' else 'battlefield')
   if k=='foreign_land':self.add('foreign','Forest',q,'battlefield')
   if k in ('provider_removed','provider_bounced','foreign_land'):self.add('red_spell','Raging Goblin',q if k=='foreign_land' else p,'hand')
   if k=='repeat':self.add('spender','Shock',p,'hand');self.add('spender2','Shock',p,'hand')
  if c==16803:
   if k not in ('no_artifact','foreign_artifact','artifact_added','artifact_removed','ordinary_mana','wrong_turn_land','second_land_denied'):
    self.add('artifact','Spellbook',p,'battlefield')
   if k in ('foreign_artifact','artifact_added','artifact_removed'):self.add('artifact','Spellbook',q if k=='foreign_artifact' else p,'hand' if k=='artifact_added' else 'battlefield')
   if k in ('payment_red','repeat'):self.add('spender','Raging Goblin' if k=='payment_red' else 'Shock',p,'hand')
   if k=='repeat':self.add('spender2','Shock',p,'hand')
  if c==18910:
   if k not in ('entry','insufficient_cast','countered','tax','tapped_denied','mana_red','mana_black','mana_blue','mana_green','mana_white'):
    self.add('dragon','Grizzly Bears' if k=='non_dragon' else 'Shivan Dragon',q if k=='foreign_dragon' else p,'hand')
   if k in ('two_dragons','repeat_draw'):self.add('dragon2','Furnace Whelp',p,'hand')
   if k=='tapped_trigger':self.add('spender','Shock',p,'hand')
   if k=='countered_dragon':self.add('counter','Counterspell',q,'hand')
  if k in ('bounce_replay','provider_bounced','reset_gold','source_bounced_pending'):self.add('answer','Boomerang',q if k=='source_bounced_pending' else p,'hand')
  if k in ('removed','provider_removed','artifact_removed'):self.add('answer','Shatter' if c in (12681,18910) or k=='artifact_removed' else 'Stone Rain',p,'hand')
  if k=='ability_countered':self.add('answer','Voidslime',q,'hand')
  if k=='countered':self.add('counter','Counterspell',q,'hand')
  if k in ('tax','draw_tax'):self.add('taxer','Suppression Field',p,'hand')
  if k=='tapped_denied':self.add('carrier','Icy Manipulator',q,'battlefield')
  if k=='second_land_denied':self.add('second','Forest',p,'hand')
  for seat,names in ((0,('Island','Plains','Swamp')),(1,('Forest','Mountain','Island'))):
   for i,n in enumerate(names):self.add(f'deck{seat}_{i}',n,seat,'library')
 def cost(self,r):
  o=self.oracle[self.objects[r]['name']]
  return list(ZERO) if o['mana_cost'] in ('','{0}') else cost_from_oracle(o)
 def state(self):
  super().state()
  for r in ('source','land','foreign'):
   if r in self.objects and self.objects[r]['zone']=='battlefield':self.observe(r,'tapped',self.tapped[r])
  if self.csvid==18910 and self.objects['source']['zone']=='battlefield':self.emit('assert_counter','source',prop='gold',value=self.gold)
 def opening(self):
  self.current=self.owner;self.emit('turn',player=self.current);self.emit('present_ai_dialogs',value=1);self.fund(0,ZERO);self.fund(1,ZERO);self.done()
 def enter(self,r):
  self.move(r,'battlefield');self.tapped[r]=0;self.emit('bind_permanent',r,player=self.objects[r]['player'],value=self.rows[self.objects[r]['name']]['csvid'],index=-1)
 def entry(self):
  if self.csvid in (12681,18910):self.cast_paid('source');self.settle()
  else:self.emit('play_land','source',value=1)
  self.enter('source');self.gold=0;self.done()
 def next_turn(self):
  assert self.wallet==[list(ZERO),list(ZERO)]
  self.emit('advance_turn');self.current=1-self.current;self.emit('untap_step',player=self.current);self.emit('turn',player=self.current)
  for r,o in self.objects.items():
   if o['zone']=='battlefield' and o['player']==self.current:self.tapped[r]=0
  self.done()
 def own_next(self):self.next_turn();self.next_turn()
 def spell_permanent(self,r):self.cast_paid(r);self.settle();self.enter(r);self.done()
 def bounce(self,r='source'):
  self.cast_paid('answer',targets=(r,));self.settle();self.move('answer','graveyard');self.move(r,'hand');self.emit('bind_hand',r,player=self.objects[r]['player'],value=self.rows[self.objects[r]['name']]['csvid'],index=-1);self.done()
 def remove(self,r='source'):
  self.cast_paid('answer',targets=(r,));self.settle();self.move('answer','graveyard')
  if r=='source' and self.csvid==16863:self.emit('require_card','source',prop='in_play',value=1)
  else:self.move(r,'graveyard')
  self.done()
 def produce(self,color=4,r='source',*,menu=None,seat=None):
  p=self.owner if seat is None else seat
  if menu:self.emit('choose_activation_mode',r,player=p,prop=menu,color=color,value=0)
  if color and not (r in ('land','foreign') and self.mode in ('provider_removed','provider_bounced','foreign_land')) or self.csvid==16803 and color==0 and p==0 and 'artifact' in self.objects and self.objects['artifact']['zone']=='battlefield' and self.objects['artifact']['player']==p:self.emit('choose_color',player=p,value=color)
  self.emit('activate',r,value=1)
  if menu:self.emit('require_activation_mode',value=1)
  self.emit('require_card',r,prop='tapped',value=1);self.tapped[r]=1;self.wallet[p][color]+=1
  if self.csvid==16803 and color:self.life[p]-=1
  self.emit('assert_stack',value=0);self.done()
 def filter(self):
  p,k=self.owner,self.mode;reserve=7 if k in ('reserve','tax') else 4 if k=='short_four' else 5
  self.wallet[p]=[reserve,0,0,0,0,0];self.fund(p,self.wallet[p]);self.emit('choose_activation_mode','source',player=p,prop='Get 5 mana any compination',color=0,value=0)
  colors=(1,1,1,1,1) if k=='five_black' else (2,2,2,2,2) if k=='five_blue' else (3,3,3,3,3) if k=='five_green' else (4,4,4,4,4) if k=='five_red' else (5,5,5,5,5) if k=='five_white' else (4,4,3,2,1) if k=='mixed' else (5,2,1,4,3)
  if k!='short_four':
   for color in colors:self.emit('choose_color',player=p,value=color)
  self.emit('activate','source',value=1);self.emit('require_activation_mode',value=0 if k=='short_four' else 1);self.emit('require_card','source',prop='tapped',value=1);self.tapped['source']=1
  if k=='short_four':self.wallet[p][0]+=1
  else:
   self.wallet[p][0]-=5
   for color in colors:self.wallet[p][color]+=1
  self.emit('assert_stack',value=0);self.done()
 def dragon(self,r='dragon'):
  self.cast_paid(r)
  if self.mode=='countered_dragon':
   self.cast_paid('counter',response=True);self.settle(response=True);self.move(r,'graveyard');self.move('counter','graveyard');self.done();return
  self.settle();self.enter(r)
  if 'Dragon' in self.oracle[self.objects[r]['name']]['type_line'] and self.objects[r]['player']==self.owner and self.objects['source']['zone']=='battlefield':self.gold+=1
  self.done()
 def draw_gold(self):
  p,k=self.owner,self.mode
  if k=='draw_tax':self.wallet[p]=[2,0,0,0,0,0];self.fund(p,self.wallet[p])
  self.emit('choose_activation_mode','source',player=p,prop='Draw a card',color=4,value=1);self.emit('activate','source',value=1);self.emit('require_activation_mode',value=1);self.emit('require_card','source',prop='tapped',value=1);self.tapped['source']=1;self.gold-=1
  if k=='draw_tax':self.wallet[p][0]-=2
  self.stack=1;self.emit('assert_stack',value=1);self.state();self.emit('assert_choices_consumed')
  if k in ('source_bounced_pending','ability_countered'):
   self.cast_paid('answer',targets=('source',) if k=='source_bounced_pending' else ());self.settle();self.move('answer','graveyard')
   if k=='source_bounced_pending':self.move('source','hand');self.emit('bind_hand','source',player=p,value=self.csvid,index=-1)
  else:self.settle()
  if k!='ability_countered':self.move(self.library[p][0],'hand')
  self.done()
 def run(self):
  p,q,c,k=self.owner,self.foe,self.csvid,self.mode;self.opening()
  if k=='wrong_turn_land':self.current=q;self.emit('turn',player=q);self.emit('play_land','source',value=0);self.emit('require_card','source',prop='in_hand',value=1);self.done();return
  if k=='insufficient_cast':self.emit('cast','source',value=0);self.emit('require_card','source',prop='in_hand',value=1);self.done();return
  if k=='countered':self.cast_paid('source');self.cast_paid('counter',response=True);self.settle(response=True);self.move('source','graveyard');self.move('counter','graveyard');self.done();return
  if k=='prior_dragon':self.dragon()
  self.entry()
  if k=='entry':return
  if k=='second_land_denied':self.emit('play_land','second',value=0);self.emit('require_card','second',prop='in_hand',value=1);self.done();return
  if k=='removed':
   self.remove()
   if c==16863:self.produce(0)
   return
  if k=='bounce_replay':
   self.bounce()
   if c in (16803,16863):self.own_next()
   self.entry()
  if k in ('tax','draw_tax'):self.spell_permanent('taxer')
  if k=='opposing_turn':
   if c==18910:self.dragon()
   self.next_turn()
  if k=='tapped_denied':
   self.wallet[q]=[1,0,0,0,0,0];self.fund(q,self.wallet[q]);self.emit('choose_target','source',player=q);self.emit('activate','carrier',value=1);self.wallet[q]=list(ZERO);self.tapped['carrier']=1;self.emit('assert_stack',value=1);self.settle();self.tapped['source']=1;self.done();self.emit('activate','source',value=0);self.done();return
  color={'black':1,'blue':2,'green':3,'white':5,'land_black':1,'land_blue':2,'land_green':3,'land_white':5,'mana_black':1,'mana_blue':2,'mana_green':3,'mana_white':5}.get(k,4)
  if c==12681:
   if k in ('provider_removed','provider_bounced'):
    if k=='provider_removed':self.remove()
    else:self.bounce()
    self.emit('cast','red_spell',value=0);self.emit('require_card','red_spell',prop='in_hand',value=1);self.done();self.produce(3,'land');return
   if k=='foreign_land':
    self.next_turn();self.emit('cast','red_spell',value=0);self.emit('require_card','red_spell',prop='in_hand',value=1);self.done();self.produce(3,'foreign',seat=q);return
   if k=='new_land':self.emit('play_land','land',value=1);self.enter('land');self.done()
   if k=='repeat':self.produce();self.spend('spender',True);self.own_next();self.produce();self.spend('spender2',True);return
   self.produce(color,'land' if k.startswith('land_') or k in ('new_land','artifact_land') else 'source');return
  if c==16803:
   if k=='artifact_added':self.spell_permanent('artifact')
   if k=='artifact_removed':self.remove('artifact')
   if k=='payment_red':
    # Required red payment selects the color automatically; only the actual
    # human payment-source prompt is offered. Never queue a color picker here.
    if p==0:self.emit('choose_mana_source','source',player=p)
    self.emit('cast','spender',value=1);self.emit('require_card','spender',prop='in_hand',value=0);self.move('spender','stack');self.tapped['source']=1;self.life[p]-=1;self.emit('assert_stack',value=1);self.state();self.settle();self.enter('spender');self.done();return
   color=0 if k in ('no_artifact','foreign_artifact','artifact_removed','ordinary_mana','ordinary_with_artifact') or p==1 else color
   self.produce(color)
   if k=='repeat':self.spend('spender',True);self.own_next();self.produce();self.spend('spender2',True)
   return
  if c==16863:
   if k in ('ordinary_mana','ordinary_reserve'):
    if k=='ordinary_reserve':self.wallet[p]=[5,0,0,0,0,0];self.fund(p,self.wallet[p])
    self.produce(0,menu='Get mana' if k=='ordinary_reserve' else None)
   else:self.filter()
   return
  if k in ('tax','tapped_denied') or k.startswith('mana_') and k!='mana_preserves_gold':self.produce(color);return
  if k=='foreign_dragon':self.next_turn()
  if k=='tapped_trigger':self.produce();self.spend('spender',True)
  if k not in ('prior_dragon','opposing_turn'):self.dragon()
  if k in ('foreign_dragon','non_dragon','prior_dragon','countered_dragon'):self.done();return
  if k=='tapped_trigger':self.emit('activate','source',value=0);self.done();return
  if k=='two_dragons':self.dragon('dragon2')
  if k=='reset_gold':self.bounce();self.entry();self.produce();return
  if k=='mana_preserves_gold':self.produce(menu='Add mana');return
  self.draw_gold()
  if k=='repeat_draw':self.own_next();self.dragon('dragon2');self.draw_gold()

def Board(c,name,mode,owner,rows,oracle):return (_ManaPilotBoard if mode=='printed_modes' else MatrixBoard)(c,name,mode,owner,rows,oracle)
_ManaPilotExpand=expand
def expand(name,c,d,s,selected,rows,oracle):
 out=_ManaPilotExpand(name,c,d,s,selected,rows,oracle)
 for row in out:
  if not row['_recipe']['variant'].startswith('printed_modes_'):
   row['_recipe']['covered_clauses']=['Whole pinned Oracle. Actual paid source spells/land plays, insufficient costs, countering, bounce/replay, removal and indestructible survival, opposing turns and actual tap-cost denial. Lantern source and controlled basic/artifact/new lands produce all colors; foreign lands and removed/bounced provider retain their original Forest ability without the grant. Spire actual controlled/foreign/entered/destroyed artifact conditions, free ordinary C, colored life payment and real red-spell payment context. Cataracts exact5 fee and zero-cost C, five equal/mixed colors, preserved reserve, short-fee ordinary fallback and mana-ability tax exemption. Hoard Dragon control/type/entry versus casting, prior/countered entries, tapped triggers, real repeated gold accumulation/draw costs, reset, mana preserving gold, real nonmana tax and countered/source-lost pending activation. Exact independent pools, life, tap state, physical owner zones and ordered libraries.']
   row['_recipe']['untested_components']=['Controller1 unforced Spire colored preferences are deliberately unobserved; colored permission is tested by actual spell payment. Arbitrary AI choices are not rules. Spire at extreme life totals, grant/control transfer, animated sources, replacement/multiplier effects and larger arbitrary color combinations remain later work. Fatal guards stop refused legal actions before unexecuted tails. No synthetic history/counters or unoffered inputs may become Known.']
 return out
