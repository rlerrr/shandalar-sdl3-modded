"""Real Ripple library casts and printed spell effects; sparse calibration controls."""
from pathlib import Path
from functools import lru_cache
from collections import Counter
import json
from death_counter_trigger_recipes import exact
from buyback_remaining_compositions_recipes import Board as PaidBoard
from upkeep_mandatory_payments_recipes import ZERO,ZONES
from activated_graveyard_retrieval_recipes import setup_record,action
from recipes import cost_from_oracle
FAMILY='ripple_library_spell_casting';PREFIX='RippleLibrarySpellCastingRecipe';SEED=9028
PROFILE=Path(__file__).with_name('data')/'ripple_library_spell_casting_wave9_profiles.json'
AETHER,DEMENTIA,FLAME,MIGHT,SENTINELS,STONE=8452,8453,8454,8455,8456,8462
SOURCES=(AETHER,DEMENTIA,FLAME,MIGHT,SENTINELS,STONE)
VARIANTS={c:('grant_0',) if c==STONE else ('ripple_0',) for c in SOURCES}
GAPS=['Six Human0 positive controls only; this is not full matrix closure. The original pays its whole printed cost and one same-name real library card is cast free through the native helper. No copy/token substitute or injected cast history.',
 'The actual info-only show_deck request is acknowledged with ordinary zone index0; it has no optional-zone policy. The Play dialog uses actual option0. Every mandatory bottom selector names a known remaining card; the final card moves automatically.',
 'The accepted reveal path is covered. Intrinsic Ripple executes within native EVENT_CAST_SPELL; Thrumming Stone grants it at real spell announcement. No new hook invents a rules priority boundary.',
 'Actor1 optional policy and hardcoded Human info-display contexts, reveal-decline without an exposed native choice, arbitrary multi-match recursion, interrupted inner responses and library-changing child spells are held original clause intents. They require separate native calibration, not guessed inputs or known failures.',
 'Aura attachment and First strike use actual targets, live paid/free entries and ordinary aged combat. The five intrinsic cards and Stone retain complete printed Oracle records; no fake counters, stats, history, ownership or availability are injected.']
@lru_cache(maxsize=1)
def profiles():return json.loads(PROFILE.read_bytes())
def classify(r,c):
 pin=profiles()['sources'].get(r.get('name',''))
 if c not in SOURCES or not pin or pin['registry']['csvid']!=c or not exact(pin['oracle'],r) or r['layout']!='normal':raise ValueError('whole pinned Ripple primary required')
 return dict(csvid=c,model={AETHER:'Ripple4_permanent_owner_bounce',DEMENTIA:'Ripple4_player_discard',FLAME:'Ripple4_any_target_damage2',MIGHT:'Ripple4_Aura_plus2_plus2',SENTINELS:'Ripple4_creature_First_strike',STONE:'own_spells_granted_Ripple4'}[c],printed_cost=r['mana_cost'],base=cost_from_oracle(r),oracle_text=r['oracle_text'],keywords=r['keywords'],power=r.get('power'),toughness=r.get('toughness'))
def variants(s):return list(VARIANTS[s['csvid']])
def require_variants(s,v):
 if not exact(v,variants(s)):raise ValueError('exact Ripple control scope required')
def spec(d,r):
 pin=profiles()['sources'].get(r.get('name','')) if r else None
 if not pin:raise ValueError('source pin required')
 s=classify(r,pin['registry']['csvid'])
 if d.get('family')!=FAMILY or type(d.get('version')) is not int or d['version']!=2 or not exact(d.get('params'),s) or d.get('oracle_text')!=r['oracle_text']:raise ValueError('exact version2 Ripple recipe required')
 require_variants(s,d.get('variants'));return dict(s,family=FAMILY)
def validate_witnesses(o,rows):
 p=profiles()
 if set(p)!={'sources','witnesses'} or {v['registry']['csvid'] for v in p['sources'].values()}!=set(SOURCES):raise ValueError('complete six-primary profile required')
 for n,v in (p['sources']|p['witnesses']).items():
  if not exact(v,dict(oracle=o.get(n),registry=rows.get(n))) or rows[n]['kind']!='card' or o[n]['layout']!='normal':raise ValueError('whole source/witness drift '+n)
  if n in p['sources']:classify(o[n],rows[n]['csvid'])
class Board(PaidBoard):
 def build(self):
  self.damage={};self.attachments={};p,q,c=self.owner,self.foe,self.csvid
  self.add('copy','Lightning Bolt' if c==STONE else self.name,p,'library')
  for seat in (0,1):
   for i,n in enumerate(('Forest','Island','Mountain')):self.add(f'deck_{seat}_{i}',n,seat,'library')
  if c==AETHER:self.add('parent_target','Runeclaw Bear',q,'battlefield');self.add('child_target','Grizzly Bears',q,'battlefield')
  elif c==DEMENTIA:
   for i in range(2):self.add('discard'+str(i),'Forest',q,'hand')
  elif c==MIGHT:self.add('host','Runeclaw Bear',p,'battlefield')
  elif c==SENTINELS:self.add('guard','Grizzly Bears',q,'battlefield')
  elif c==STONE:self.add('carrier','Lightning Bolt',p,'hand')
 def stats(self,r):
  rec=self.oracle[self.objects[r]['name']];bonus=2*sum(host==r and self.objects[aura]['zone']=='battlefield' for aura,host in self.attachments.items())
  return [int(rec[k])+bonus for k in ('power','toughness')]
 def state(self):
  self.emit('assert_unused_choices',value=0);universe=sorted({self.rows[o['name']]['csvid'] for o in self.objects.values()})
  for p in (0,1):
   if not (self.csvid==FLAME and p==self.foe and self.objects['source']['zone']=='pending'):self.emit('assert_life',player=p,value=self.life[p])
   self.mana('assert_mana',p,self.pools[p]);self.emit('assert_shuffle_count',player=p,value=self.shuffles[p]);counts=Counter((self.rows[o['name']]['csvid'],'hand' if o['zone']=='pending' else o['zone']) for o in self.objects.values() if o['player']==p)
   self.emit('assert_zone',player=p,zone=0,value=sum(o['player']==p and o['zone'] in ('hand','pending') for o in self.objects.values()))
   for c in universe:
    for z,num in ZONES.items():self.emit('assert_zone_multiplicity',player=p,zone=num,index=c,value=counts[c,z])
   for i,r in enumerate(self.library[p]):self.emit('assert_zone_card',player=p,zone=2,index=i,value=self.rows[self.objects[r]['name']]['csvid'])
  for r,obj in self.objects.items():
   if obj['zone']!='battlefield':continue
   self.observe(r,'in_play',1);self.observe(r,'tapped',int(self.tapped[r]))
   if 'Creature' in self.oracle[obj['name']]['type_line']:
    power,toughness=self.stats(r);self.observe(r,'power',power);self.observe(r,'toughness',toughness);self.observe(r,'damage',self.damage.get(r,0))
 def target(self,child=False):
  if self.csvid==AETHER:self.emit('choose_target',ref='child_target' if child else 'parent_target',player=self.owner)
  elif self.csvid==MIGHT:self.emit('choose_target',ref='host',player=self.owner)
  elif self.csvid in (DEMENTIA,FLAME,STONE):self.emit('choose_player',player=self.owner,value=self.foe)
 def bottom(self):
  for n in ('Forest','Island'):self.emit('choose_zone_card',player=self.owner,value=self.rows[n]['csvid'])
 def ripple_plan(self):
  self.emit('choose_zone',player=0,value=0);self.emit('choose_dialog',player=self.owner,value=0);self.target(child=True)
  self.emit('choose_zone',player=0,value=0);self.bottom();self.bottom()
 def destination(self,r):return 'battlefield' if any(t in self.oracle[self.objects[r]['name']]['type_line'] for t in ('Creature','Enchantment','Artifact')) else 'graveyard'
 def effect(self,r,child=False):
  c=self.csvid
  if c==AETHER:
   target='child_target' if child else 'parent_target';self.move(target,'hand')
  elif c==DEMENTIA:self.move('discard0' if child else 'discard1','graveyard')
  elif c in (FLAME,STONE):self.life[self.foe]-=2 if c==FLAME else 3
  elif c==MIGHT:self.attachments[r]='host'
 def enter(self,r,child=False):
  self.move(r,self.destination(r));self.effect(r,child)
  if self.objects[r]['zone']=='battlefield':self.emit('bind_permanent_copy',ref=r,player=self.owner,value=self.rows[self.objects[r]['name']]['csvid'],index=0);self.tapped[r]=False
 def provider(self):
  p=self.owner;self.fund(p,self.cost('source'));self.emit('cast',ref='source',value=1);self.emit('require_card',ref='source',prop='in_hand',value=0);self.pools[p]=list(ZERO);self.move('source','pending');self.emit('assert_stack',value=1);self.state();self.emit('announce_spell',ref='source');self.settle();self.move('source','battlefield');self.emit('bind_permanent_copy',ref='source',player=p,value=self.csvid);self.state()
 def play(self):
  p=self.owner;r='carrier' if self.csvid==STONE else 'source';self.fund(p,self.cost(r));self.target()
  if self.csvid!=STONE:self.ripple_plan()
  self.emit('cast',ref=r,value=1);self.emit('require_card',ref=r,prop='in_hand',value=0);self.pools[p]=list(ZERO);self.move(r,'pending');self.emit('assert_stack',value=1)
  if self.csvid!=STONE:self.enter('copy',child=True)
  self.state()
  if self.csvid==STONE:self.ripple_plan()
  if self.csvid in (SENTINELS,STONE):self.emit('announce_spell',ref=r)
  if self.csvid==STONE:self.enter('copy',child=True);self.emit('assert_stack',value=1);self.state()
  self.settle();self.enter(r);self.state()
 def advance(self,actor):
  for p in (0,1):self.fund(p,ZERO)
  self.emit('advance_scheduled_turn',value=actor);self.current=actor;self.emit('untap_step',player=actor);self.emit('turn',player=actor);self.damage.clear()
  for r,o in self.objects.items():
   if o['zone']=='battlefield' and o['player']==actor:self.tapped[r]=False
 def first_strike(self):
  self.advance(self.foe);self.advance(self.owner);self.emit('begin_attackers');self.emit('attack',ref='source',value=1);self.tapped['source']=True;self.emit('finish_attackers');self.settle();self.emit('begin_blockers');self.emit('block',ref='guard',other='source',value=1);self.emit('advance_combat');self.emit('combat_damage');self.settle();self.emit('end_combat');self.move('guard','graveyard');self.damage['source']=0;self.state()
 def run(self):
  self.begin()
  if self.csvid==STONE:self.provider()
  self.play()
  if self.csvid==SENTINELS:self.first_strike()
def trial(c,n,v,rows,o):
 mode,p=v.rsplit('_',1);b=Board(c,n,mode,int(p),rows,o);b.run();return b
def expand(n,c,d,s,chosen,rows,o):
 require_variants(s,chosen);validate_witnesses(o,rows);names={r['csvid']:n for n,r in rows.items()};zones={i:z for z,i in ZONES.items()};out=[]
 for v in chosen:
  b=trial(c,n,v,rows,o);out.append(dict(name=f'{PREFIX}_{c}_{v}',card=n,fixture='empty_main',seed=SEED,setup=[setup_record(r,zones,names) for r in b.setup],steps=[action(r,zones) for r in b.steps],_recipe=dict(family=FAMILY,version=2,variant=v,params=d['params'],oracle_text=d['oracle_text'],untested_components=list(GAPS if v in CONTROL_VARIANTS[c] else MATRIX_GAPS))))
 return out

# Previously calibrated control grammar remains unchanged above.
CONTROL_VARIANTS={c:tuple(v) for c,v in VARIANTS.items()}
COMMON=('no_match_0','no_match_1','decline_0','short_0','empty_library_0','one_match_0','small_library_0')
EXTRA={AETHER:('own_target_0','foreign_owner_0'),DEMENTIA:('empty_hand_0','self_target_0'),FLAME:('creature_lethal_0','surviving_targets_0','self_damage_0'),MIGHT:('foe_host_0','distinct_hosts_0','remove_aura_0','remove_host_0'),SENTINELS:('counter_0','remove_original_0'),STONE:('counter_0','remove_provider_0','foreign_cast_0','creature_carrier_0','land_play_0','opposing_provider_0')}
VARIANTS={c:CONTROL_VARIANTS[c]+COMMON+(() if c==STONE else ('wrong_color_0',))+EXTRA[c] for c in SOURCES}
MATRIX_GAPS=['Whole printed Oracle and all six calibrated controls remain authoritative. Real printed original payments, real same-name free library casts, Pass choices, mandatory bottom ordering, library-size boundaries and normal no-match casts are covered through existing production actions.',
 'Only one matching library card is accepted per scene. Arbitrary multi-match recursion, independent responses within the native synchronous free-child callback, combined intrinsic+granted multiple Ripple instances and library-changing child effects remain held. No copied token substitutes, fabricated history or synthetic stat mutation.',
 'Native no-match actor1 controls use the actual hardcoded Human0 information ACK and mandatory actor1 ordering, not an asserted optional AI policy. Matching-card acceptance/decline remains Human0; generalized AI optional selection is held.',
 'Reveal-decline lacks an actual native choice and remains a capability hold. Original exact pre-parent settled child damage intent is separately pinned in held-intermediate-intent.json; intermediate Damage901 is not interpreted as settled damage or a rules bug.',
 'Countering the exposed original after a real free child does not undo the child. This uses only calibrated vacant-context Sentinels/Stone announcement paths; responses over the four synchronous targeted intrinsic casts remain held rather than bypassing API guards.']
class VariantBoard(Board):
 def build(self):
  self.damage={};self.attachments={};self.discarded=0;self.child=False;self.actor=self.owner;self.recipient=self.foe;p,q,c,m=self.owner,self.foe,self.csvid,self.mode
  if c==STONE and m=='foreign_cast':self.actor=q
  self.carrier='carrier' if c==STONE else 'source';self.carrier_name='Runeclaw Bear' if c==STONE and m=='creature_carrier' else 'Forest' if c==STONE and m=='land_play' else 'Lightning Bolt' if c==STONE else self.name
  if c==STONE:self.add('carrier',self.carrier_name,self.actor,'hand')
  matching=m not in ('no_match','empty_library','small_library')
  if matching:self.add('copy',self.carrier_name,self.actor,'library')
  if m!='empty_library':
   names=('Forest',) if m=='small_library' else () if m=='one_match' else ('Forest','Island','Mountain','Plains') if m=='no_match' else ('Forest','Island','Mountain')
   for i,n in enumerate(names):self.add('deck_'+str(self.actor)+'_'+str(i),n,self.actor,'library')
  other=1-self.actor
  for i,n in enumerate(('Forest','Island','Mountain')):self.add('deck_'+str(other)+'_'+str(i),n,other,'library')
  if c==AETHER:
   seat=p if m in ('own_target','foreign_owner') else q
   self.add('parent_target','Runeclaw Bear',seat,'battlefield',opponent_owned=m=='foreign_owner');self.add('child_target','Grizzly Bears',seat,'battlefield',opponent_owned=m=='foreign_owner')
  elif c==DEMENTIA:
   if m=='self_target':self.recipient=p
   if m!='empty_hand':
    for i in range(2):self.add('discard'+str(i),'Forest',self.recipient,'hand')
  elif c==FLAME:
   if m=='self_damage':self.recipient=p
   if m=='creature_lethal':self.add('damage_target','Rumbling Baloth',q,'battlefield')
   elif m=='surviving_targets':self.add('parent_target','Hill Giant',p,'battlefield');self.add('child_target','Rumbling Baloth',q,'battlefield')
  elif c==MIGHT:
   self.add('host','Runeclaw Bear',q if m=='foe_host' else p,'battlefield')
   if m=='distinct_hosts':self.add('child_host','Grizzly Bears',q,'battlefield')
   if m=='remove_aura':self.add('removal','Disenchant',p,'hand')
   elif m=='remove_host':self.add('removal','Unsummon',p,'hand')
  elif c==SENTINELS:
   if m=='remove_original':self.add('removal','Lightning Bolt',p,'hand')
  elif c==STONE:
   if m=='remove_provider':self.add('removal','Disenchant',p,'hand')
   elif m=='opposing_provider':self.add('other_provider','Thrumming Stone',q,'battlefield')
  if m=='counter':self.add('answer','Counterspell',q,'hand')
 def target(self,child=False):
  c,m=self.csvid,self.mode
  if c==AETHER:self.emit('choose_target',ref='child_target' if child else 'parent_target',player=self.actor)
  elif c==MIGHT:self.emit('choose_target',ref='child_host' if child and m=='distinct_hosts' else 'host',player=self.actor)
  elif c==DEMENTIA:self.emit('choose_player',player=self.actor,value=self.recipient)
  elif c==FLAME:
   if m=='creature_lethal':self.emit('choose_target',ref='damage_target',player=self.actor)
   elif m=='surviving_targets':self.emit('choose_target',ref='child_target' if child else 'parent_target',player=self.actor)
   else:self.emit('choose_player',player=self.actor,value=self.recipient)
  elif c==STONE and self.carrier_name=='Lightning Bolt':self.emit('choose_player',player=self.actor,value=1-self.actor)
 def bottom_inputs(self,refs):
  for r in refs[:-1]:self.emit('choose_zone_card',player=self.actor,value=self.rows[self.objects[r]['name']]['csvid'])
 def discard_input(self):
  if self.csvid==DEMENTIA and self.recipient==0 and self.mode!='empty_hand':self.emit('choose_zone_card',player=0,value=self.rows['Forest']['csvid'])
 def ripple_inputs(self):
  refs=list(self.library[self.actor][:4]);matches=[r for r in refs if self.objects[r]['name']==self.carrier_name];assert len(matches)<=1
  if not refs:return
  self.emit('choose_zone',player=0,value=0)
  if matches:
   self.emit('choose_dialog',player=self.actor,value=int(self.mode=='decline'))
   if self.mode!='decline':
    self.child=True;self.target(child=True);rest=[r for r in refs if r not in matches]
    if rest:self.emit('choose_zone',player=0,value=0);self.bottom_inputs(rest)
    self.discard_input();refs=rest
  self.bottom_inputs(refs)
 def effect(self,r,child=False):
  c,m=self.csvid,self.mode
  if c==AETHER:self.move('child_target' if child else 'parent_target','hand')
  elif c==DEMENTIA:
   if m!='empty_hand':self.move('discard'+str(self.discarded),'graveyard');self.discarded+=1
  elif c==FLAME:
   if m=='creature_lethal':self.damage['damage_target']=self.damage.get('damage_target',0)+2
   elif m=='surviving_targets':self.damage['child_target' if child else 'parent_target']=2
   else:self.life[self.recipient]-=2
  elif c==MIGHT:self.attachments[r]='child_host' if child and m=='distinct_hosts' else 'host'
  elif c==STONE and self.carrier_name=='Lightning Bolt':self.life[1-self.actor]-=3
 def move_child(self):
  if not self.child:return
  self.move('copy',self.destination('copy'))
  if self.objects['copy']['zone']=='battlefield':self.emit('bind_permanent_copy',ref='copy',player=self.actor,value=self.rows[self.carrier_name]['csvid'],index=0)
 def supported_child_effect(self):
  if self.child:self.effect('copy',child=True)
 def finish_original(self,countered=False):
  self.move(self.carrier,'graveyard' if countered else self.destination(self.carrier))
  if not countered:
   self.effect(self.carrier)
   if self.objects[self.carrier]['zone']=='battlefield':self.emit('bind_permanent_copy',ref=self.carrier,player=self.actor,value=self.rows[self.carrier_name]['csvid'],index=0)
  if self.csvid==FLAME and self.mode=='creature_lethal' and self.damage.get('damage_target',0)>=4:self.move('damage_target','graveyard')
 def paid_removal(self,r,target):
  p=self.objects[r]['player'];self.fund(p,self.cost(r));self.emit('choose_target',ref=target,player=p);self.emit('cast',ref=r,value=1);self.emit('require_card',ref=r,prop='in_hand',value=0);self.pools[p]=list(ZERO);self.move(r,'pending')
  if self.csvid==STONE and self.mode=='remove_provider' and r=='removal':
   refs=list(self.library[self.actor][:4]);assert all(self.objects[x]['name']!='Disenchant' for x in refs);self.emit('choose_zone',player=0,value=0);self.bottom_inputs(refs)
  self.settle();self.move(r,'graveyard')
 def run(self):
  self.begin();p=self.owner;m=self.mode;c=self.csvid
  if m in ('short','wrong_color'):
   fee=list(self.cost('source'))
   if m=='short':fee[0]-=1
   else:
    color=next(i for i in range(1,6) if fee[i]);other=next(i for i in range(1,6) if i!=color);fee[other]+=fee[color];fee[color]=0
   self.fund(p,fee);self.emit('cast',ref='source',value=0);self.observe('source','in_hand',1);self.emit('assert_stack',value=0);self.state();return
  if c==STONE:
   self.provider()
   if m=='remove_provider':self.paid_removal('removal','source');self.move('source','graveyard');self.state()
  if c==STONE and m=='foreign_cast':self.emit('turn',player=self.actor);self.current=self.actor
  r=self.carrier;self.fund(self.actor,ZERO if c==STONE and m=='land_play' else self.cost(r))
  if c==STONE and m=='land_play':
   self.emit('play_land',ref=r,value=1);self.move(r,'battlefield');self.emit('bind_permanent_copy',ref=r,player=self.actor,value=self.rows[self.carrier_name]['csvid']);self.emit('assert_stack',value=0);self.state();return
  self.target()
  intrinsic=c!=STONE;grant=c==STONE and m not in ('remove_provider','foreign_cast')
  if intrinsic:self.ripple_inputs();self.discard_input()
  self.emit('cast',ref=r,value=1);self.emit('require_card',ref=r,prop='in_hand',value=0);self.pools[self.actor]=list(ZERO);self.move(r,'pending');self.emit('assert_stack',value=1);self.mana('assert_mana',self.actor,self.pools[self.actor])
  if intrinsic:self.move_child()
  if c in (SENTINELS,STONE):
   if grant:self.ripple_inputs()
   self.emit('announce_spell',ref=r)
   if grant:self.move_child()
  if m=='counter':
   self.fund(self.foe,self.cost('answer'));self.emit('cast_response',ref='answer',value=1);self.emit('resolve_response');self.emit('refresh');self.pools[self.foe]=list(ZERO);self.move('answer','graveyard');self.emit('assert_stack',value=0)
  else:self.settle()
  self.supported_child_effect();self.finish_original(countered=m=='counter');self.state()
  if c==MIGHT and m=='remove_aura':self.paid_removal('removal','source');self.move('source','graveyard');self.state()
  elif c==MIGHT and m=='remove_host':
   self.paid_removal('removal','host');self.move('host','hand');self.move('source','graveyard');self.move('copy','graveyard');self.state()
  elif c==SENTINELS and m=='remove_original':self.paid_removal('removal','source');self.move('source','graveyard');self.state()
def trial(c,n,v,rows,o):
 mode,p=v.rsplit('_',1);b=(Board if v in CONTROL_VARIANTS[c] else VariantBoard)(c,n,mode,int(p),rows,o);b.run();return b
