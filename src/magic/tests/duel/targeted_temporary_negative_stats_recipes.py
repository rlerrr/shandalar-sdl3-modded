"""Actual paid temporary negative-stat controls; source/Oracle exact."""
from pathlib import Path
from functools import lru_cache
import json
from library_search_recipes import wave6_exact as exact
from mass_owner_hand_return_recipes import Board as Ledger,price
FAMILY='targeted_temporary_negative_stats';PREFIX='TargetedTemporaryNegativeStatsRecipe'
PROFILE=Path(__file__).parent/'data/targeted_temporary_negative_stats_wave9_profiles.json'
KINDS={9909:'ordered_axes',12340:'X_symmetric',11592:'Phyrexian',9233:'Faerie_draw',12602:'other_opposing_team'}
WITNESSES={'Hill Giant','Armored Cancrix','Scaled Wurm','Spined Wurm','Grizzly Bears','Faerie Miscreant','Forest','Island','Swamp'}
STATIC={'Hill Giant','Armored Cancrix','Scaled Wurm','Spined Wurm','Grizzly Bears'}
GAPS=['Five sparse positive controls only; complete matrix awaits actual root payment/target/effect calibration. Every printed clause stays pinned, no source-inferred knowns.',
 'No direct negative-power getter expectations: supported surviving witnesses retain nonnegative P/T. Negative-stat intent remains held; actual toughness SBA, combat and cleanup will provide separate safe receipts.',
 'Agony Warp has two mandatory ordered targets, may target one creature twice, and validates each independently. Initial distinct survivor axes are measured; same-object/partial/all-invalid responses await controls.',
 'Death Wind actual printedXB uses core X then generic GS_X_SPELL info capture; control X2/2B. Do not invent a second fee or assume unoffered AI X decisions.',
 'Dismember control pays actual generic1 and4life via real NUMBER2, then mandatory target. Fully-fundedB/life0 and mixedB/life2 remain independent Oracle intentions pending actual offered numeric bounds; no guessed unoffered answer or AI strategy known. Life payment is not damage.',
 'Peppersmoke uses exactly one real normal Faerie Miscreant, avoiding its another-copy ETB draw. Printed Faerie means permanents, so authentic Bitterblossom noncreature-Faerie intentions remain for matrix; no named subtype_Faerie getter assumed.',
 'Public Execution target is opponent-controlled and every OTHER creature of that controller gets -2/-0. Initial target dies; surviving-target exclusion via indestructible/regeneration, owner/controller/team and later entry remain distinct matrix intentions.',
 'No terminal empty-library or exact-life exit claims, unsupported sentinel/counter reads, forged callback/history/type/state, optional AI-policy or strict unused-choice knowns. Root alone runs engines.']
@lru_cache(None)
def profiles():return json.loads(PROFILE.read_bytes())
def classify(o,cid=None):
 pin=profiles()['sources'].get(o.get('name'))
 if not pin or not exact(pin['oracle'],o) or o.get('layout')!='normal':raise ValueError('whole pinned normal source required')
 c=pin['registry']['csvid']
 if c not in KINDS or cid not in (None,c):raise ValueError('source identity mismatch')
 return dict(schema=1,csvid=c,kind=KINDS[c],printed_cost=o['mana_cost'],control_mana=[1,0,0,0,0,0] if c==11592 else price(o,x=2 if c==12340 else 0),control_life_payment=4 if c==11592 else 0,control_X=2 if c==12340 else None,Phyrexian_options=[dict(mana=[1,2,0,0,0,0],life=0),dict(mana=[1,1,0,0,0,0],life=2),dict(mana=[1,0,0,0,0,0],life=4)] if c==11592 else [],clauses=[o['oracle_text']])
def variants(p):return ['effect_0']
def spec(d,o):
 p=classify(o)
 if d.get('family')!=FAMILY or type(d.get('version')) is not int or d['version']!=2 or not exact(d.get('params'),p) or d.get('oracle_text')!=o['oracle_text']:raise ValueError('whole exact declaration required')
 return dict(p,family=FAMILY)
def validate_witnesses(o,rows):
 data=profiles()
 if set(data)!={'sources','witnesses'} or set(data['witnesses'])!=WITNESSES:raise ValueError('complete source/witness pins required')
 for group,pins in data.items():
  for n,pin in pins.items():
   r=rows.get(n,{})
   if not exact(pin['oracle'],o.get(n)) or not exact(pin['registry'],r) or r.get('kind')!='card' or r.get('handler') in (None,'NULL','0') or r.get('handler')=='card_dummy' and n not in STATIC or o[n].get('layout')!='normal':raise ValueError('source/witness changed: '+n)
   if group=='sources':classify(o[n])
class Board(Ledger):
 def build(self):
  p,q,k=self.owner,self.foe,self.p['kind'];self.add('Scaled Wurm' if k=='Phyrexian' else 'Grizzly Bears' if k=='other_opposing_team' else 'Hill Giant','victim',q)
  if k=='ordered_axes':self.add('Armored Cancrix','second',q)
  if k=='Faerie_draw':self.add('Faerie Miscreant','qualifier',p)
  if k=='other_opposing_team':self.add('Spined Wurm','team_other',q);self.add('Hill Giant','own_control',p)
  for seat in (0,1):
   for i,n in enumerate(('Forest','Island','Swamp')):self.add(n,'library'+str(seat)+'_'+str(i),seat,'library')
  self.seen={(self.zone_player(c),c['zone'],self.rows[c['name']]['csvid']) for c in self.cards.values()}
 def stats(self,c,prop):return super().stats(c,prop)+c.get('delta_power' if prop=='power' else 'delta_toughness',0)
 def source_price(self):return list(self.p['control_mana'])
 def cast_source(self):
  p,k=self.owner,self.p['kind'];self.fund(p,self.source_price())
  if k=='X_symmetric':self.emit('choose_x',player=p,value=2)
  if k=='Phyrexian':self.emit('choose_number',player=p,value=2)
  self.emit('choose_target',player=p,ref='victim')
  if k=='ordered_axes':self.emit('choose_target',player=p,ref='second')
  self.emit('cast',ref='source',value=1);self.emit('assert_choices_consumed');self.emit('require_card',ref='source',property='in_hand',value=0);self.cards['source']['zone']='stack';self.stack=1;self.pools[p]=[0]*6;self.life[p]-=self.p['control_life_payment'];self.emit('assert_stack',value=1);self.money();self.emit('assert_life',player=p,value=self.life[p])
 def apply(self):
  self.emit('announce_spell',ref='source');self.settle();k=self.p['kind'];p=self.owner;v=self.cards['victim']
  if k=='ordered_axes':v['delta_power']=-3;self.cards['second']['delta_toughness']=-3
  elif k=='X_symmetric':v.update(delta_power=-2,delta_toughness=-2)
  elif k=='Phyrexian':v.update(delta_power=-5,delta_toughness=-5)
  elif k=='Faerie_draw':
   v.update(delta_power=-1,delta_toughness=-1);self.cards['library'+str(p)+'_0']['zone']='hand'
  elif k=='other_opposing_team':v.update(zone='graveyard',tapped=False,damage=0);self.cards['team_other']['delta_power']=-2
  self.finish('source');self.receipts()
def expand(name,cid,d,p,selected,rows,o):
 if cid!=p['csvid'] or selected!=['effect_0']:raise ValueError('positive controls only until calibration')
 validate_witnesses(o,rows);b=Board(name,p,'control',0,rows,o);b.emit('turn',player=0,value=0);b.fund(0,[0]*6);b.fund(1,[0]*6);b.receipts();b.cast_source();b.apply()
 return [dict(name=f'{PREFIX}_{cid}_effect_0',card=name,fixture='empty_main',seed=123,setup=b.setup,steps=b.steps,_recipe=dict(family=FAMILY,version=2,variant='effect_0',params=d['params'],oracle_text=d['oracle_text'],covered_clauses=p['clauses'],untested_components=GAPS))]

# Captured controls keep their literal BODY/FULL metadata and parameters.
pilot_expand=expand
WITNESSES|={'Counterspell','Boomerang','Heroic Intervention','Giant Growth','Bitterblossom','Darksteel Sentinel','Clergy of the Holy Nimbus','Safe Passage','Elvish Mystic'}
EXTRA={9909:('same_sba_0','first_removed_0','second_removed_0','split_controllers_0','second_growth_0'),12340:('X_zero_0','X_one_0','X_three_0','toughness_response_0','indestructible_sba_0','regeneration_sba_0'),11592:('mixed_life_0','voluntary_life_0','mixed_voluntary_0','payment_prevention_0','lethal_0','indestructible_sba_0','regeneration_sba_0'),9233:('no_Faerie_0','foe_Faerie_0','noncreature_Faerie_0','qualifier_removed_0','lethal_draw_0','self_qualifier_0'),12602:('target_indestructible_0','regeneration_1','new_entry_0')}
MATRIX_GAPS=['Exact five calibrated controls remain unchanged. Novel cases exercise real payment, target validation, duration/cleanup, combat, controller/owner, response and snapshot replay; no source-only failures inferred.',
 'Dismember NUMBER2/life4 is calibrated on Human0. New Human0 NUMBER1/mixed and voluntary life paths stay within source numeric bounds. All-mana NUMBER0 may be outside a real offered minimum despite correct Oracle option: original intent remains held until a clean observable cancellation/admission contract is available. AI numeric choice and terminal exact-life payment are held; no forced strategic choice or protocol known.',
 'Negative live power/toughness getters are never asserted. Exact nonnegative surviving witnesses plus real SBA/grave zones, paid damage/combat and cleanup retain printed effects; token team-negative and direct negative scalar drafts stay explicitly held, no weakened Oracle replacement.',
 'Peppersmoke noncreature Faerie is actual paid Bitterblossom. No Faerie alias or Kindred metadata assumption substitutes for actual draw. A target that is the only Faerie still exists while the spell resolves even at0toughness; SBA happens after complete resolution, so the correct draw is retained.',
 'Public Execution target exclusion is measured when Darksteel Sentinel survives destroy or Human0 Clergy regenerates. Team follows target controller, and a real creature cast later in the same legal opposing main is unaffected. Creature-entry turn enforcement is never bypassed.',
 'Generic offturn Sorcery negatives, unsupported forced illegal selectors, arbitrary AI optional/ordering choices and terminal draw exits remain held. All source cards are Instants; noninstant witness casts select real own main.',
 'resolve_response drains both response and parent. Replay captures an actual paid pending spell after its choices, then resolves/restores the same suffix; no state/counter/history/callback setters or strict-unused baselines.']
def variants(p):
 common=['unfunded_0','countered_0','target_hexproof_0','foreign_0','cleanup_0','replay_0','combat_0']
 if p['csvid']!=11592:common+=['effect_1','wrong_color_1']
 if p['csvid']!=9909:common+=['target_removed_0']
 if p['csvid']!=12602:common+=['own_target_0']
 return ['effect_0']+common+list(EXTRA[p['csvid']])
class MatrixBoard(Board):
 def remove(self,ref):self.cards.pop(ref,None);self.setup=[x for x in self.setup if x['ref']!=ref]
 def replace(self,ref,name):
  self.cards[ref].update(name=name,power=int(self.o[name].get('power','0') or '0'),toughness=int(self.o[name].get('toughness','0') or '0'));next(x for x in self.setup if x['ref']==ref)['name']=name
 def build(self):
  super().build();p,q,k,m=self.owner,self.foe,self.p['kind'],self.mode;self.x={'X_zero':0,'X_one':1,'X_three':3,'indestructible_sba':3,'regeneration_sba':1}.get(m,2);self.first='victim';self.second='second' if k=='ordered_axes' else None
  if m in ('own_target','split_controllers') or m=='combat' and k!='other_opposing_team':self.cards['victim'].update(player=p,owner=p);next(x for x in self.setup if x['ref']=='victim')['player']=p
  if m=='foreign':
   self.cards['victim']['owner']=p;next(x for x in self.setup if x['ref']=='victim')['state']=['opponent_owned']
   if k in ('X_symmetric','Phyrexian'):self.replace('victim','Grizzly Bears')
   if k=='Faerie_draw':self.replace('victim','Elvish Mystic')
   if k=='ordered_axes':self.replace('victim','Grizzly Bears');self.remove('second');self.second='victim'
  if m=='same_sba':self.replace('victim','Grizzly Bears');self.remove('second');self.second='victim'
  if m in ('indestructible_sba','target_indestructible'):self.replace('victim','Darksteel Sentinel')
  if m in ('regeneration_sba','regeneration'):
   self.replace('victim','Clergy of the Holy Nimbus');self.cards['victim'].update(player=0,owner=0);next(x for x in self.setup if x['ref']=='victim')['player']=0
  if m=='lethal':self.replace('victim','Grizzly Bears')
  if m=='lethal_draw':self.replace('victim','Elvish Mystic')
  if m in ('no_Faerie','noncreature_Faerie'):self.remove('qualifier')
  if m=='foe_Faerie':self.cards['qualifier'].update(player=q,owner=q);next(x for x in self.setup if x['ref']=='qualifier')['player']=q
  if m=='noncreature_Faerie':self.add('Bitterblossom','kindred',p,'hand')
  if m=='self_qualifier':self.remove('victim');self.first='qualifier'
  if m=='qualifier_removed':self.add('Boomerang','response',q,'hand')
  if m=='payment_prevention':self.add('Safe Passage','life_guard',p,'hand')
  if m=='countered':self.add('Counterspell','response',q,'hand')
  if m in ('target_removed','first_removed','second_removed'):self.add('Boomerang','response',q,'hand')
  if m=='target_hexproof':self.add('Heroic Intervention','response',self.cards[self.first]['player'],'hand')
  if m in ('toughness_response','second_growth'):self.add('Giant Growth','response',q,'hand')
  if m=='new_entry':self.add('Hill Giant','newcomer',q,'hand')
  self.seen={(self.zone_player(c),c['zone'],self.rows[c['name']]['csvid']) for c in self.cards.values()}
 def stats(self,c,prop):return super().stats(c,prop)+c.get('growth',0)
 def prepare(self):
  p,q,k,m=self.owner,self.foe,self.p['kind'],self.mode
  if m=='noncreature_Faerie':self.play('kindred',destination='battlefield')
  if m=='payment_prevention':self.play('life_guard')
  if m=='combat':
   for seat in (q,p):self.emit('advance_scheduled_turn',value=seat);self.emit('untap_step',player=seat)
   actor=q if k=='other_opposing_team' else p;self.emit('turn',player=actor,value=0)
   if k=='other_opposing_team':self.emit('begin_attackers');self.emit('attack',ref='team_other',value=1);self.cards['team_other']['tapped']=True;self.emit('finish_attackers');self.settle();self.emit('require_card',ref='team_other',property='attacking',value=1)
  if m=='new_entry':self.emit('turn',player=q,value=0)
 def costs(self):
  k,m=self.p['kind'],self.mode;due=price(self.o[self.name],x=self.x) if k=='X_symmetric' else list(self.p['control_mana']);pool=list(due);life=self.p['control_life_payment'];symbols=2
  if k=='Phyrexian':
   if m in ('mixed_life','mixed_voluntary'):due=[1,1,0,0,0,0];pool=list(due);life=2;symbols=1
   if m in ('voluntary_life','mixed_voluntary'):pool=[1,2,0,0,0,0]
  if m=='unfunded':pool=[0]*6
  if m=='wrong_color':c=next(i for i in range(1,6) if pool[i]);pool[4 if c!=4 else 2]+=pool[c];pool[c]=0
  return due,pool,life,symbols
 def cast_source(self):
  p,k,m=self.owner,self.p['kind'],self.mode;due,pool,life,symbols=self.costs();denied=m in ('unfunded','wrong_color');self.fund(p,pool)
  if not denied:
   if k=='X_symmetric':self.emit('choose_x',player=p,value=self.x)
   if k=='Phyrexian':self.emit('choose_number',player=p,value=symbols)
   self.emit('choose_target',player=p,ref=self.first)
   if k=='ordered_axes':self.emit('choose_target',player=p,ref=self.second)
  self.emit('cast',ref='source',value=int(not denied));self.emit('assert_choices_consumed');self.emit('require_card',ref='source',property='in_hand',value=int(denied))
  if not denied:self.cards['source']['zone']='stack';self.stack=1;self.pools[p]=[a-b for a,b in zip(pool,due)];self.life[p]-=life
  self.emit('assert_stack',value=self.stack);self.money();self.emit('assert_life',player=p,value=self.life[p]);return not denied
 def pump(self,ref,power,toughness):
  c=self.cards[ref];c['delta_power']=c.get('delta_power',0)+power;c['delta_toughness']=c.get('delta_toughness',0)+toughness
 def sba(self):
  for c in self.cards.values():
   if c['zone']=='battlefield' and self.typ(c,'Creature') and self.stats(c,'toughness')<=0:c.update(zone='graveyard',tapped=False,damage=0,delta_power=0,delta_toughness=0,growth=0)
 def apply(self):
  p,q,k,m=self.owner,self.foe,self.p['kind'],self.mode;self.emit('announce_spell',ref='source');illegal=set();countered=m=='countered'
  if 'response' in self.cards:
   ref='second' if m in ('second_removed','second_growth') else 'qualifier' if m=='qualifier_removed' else self.first
   self.cast('response',target=None if m in ('countered','target_hexproof') else ref,response=True);self.settle(response=True);self.finish('response')
   if m in ('target_removed','first_removed','second_removed','qualifier_removed'):
    self.cards[ref].update(zone='hand',tapped=False,damage=0,delta_power=0,delta_toughness=0,growth=0)
    if m!='qualifier_removed':illegal.add(ref)
   if m=='target_hexproof':illegal|={r for r in (self.first,self.second) if r and self.cards[r]['player']==self.cards['response']['player']}
   if m in ('toughness_response','second_growth'):self.cards[ref]['growth']=3
  else:self.settle()
  legal=lambda r:not countered and r not in illegal and self.cards[r]['zone']=='battlefield'
  if k=='ordered_axes':
   if legal(self.first):self.pump(self.first,-3,0)
   if legal(self.second):self.pump(self.second,0,-3)
  elif legal(self.first):
   if k=='X_symmetric':self.pump(self.first,-self.x,-self.x)
   elif k=='Phyrexian':self.pump(self.first,-5,-5)
   elif k=='Faerie_draw':
    self.pump(self.first,-1,-1)
    # No SBA inside a resolving spell: a zero-toughness Faerie still qualifies.
    if any(c['zone']=='battlefield' and c['player']==p and c['name'] in ('Faerie Miscreant','Bitterblossom') for c in self.cards.values()):next(c for c in self.cards.values() if c['owner']==p and c['zone']=='library')['zone']='hand'
   elif k=='other_opposing_team':
    target=self.cards[self.first];controller=target['player'];kept=m in ('target_indestructible','regeneration')
    if not kept:target.update(zone='graveyard',damage=0,tapped=False)
    elif m=='regeneration':target['tapped']=True
    for ref,c in self.cards.items():
     if ref!=self.first and c['zone']=='battlefield' and c['player']==controller and self.typ(c,'Creature'):self.pump(ref,-2,0)
  self.sba();self.finish('source');self.receipts()
 def after(self):
  p,q,k,m=self.owner,self.foe,self.p['kind'],self.mode
  if m=='cleanup':
   self.emit('cleanup');self.emit('refresh')
   for c in self.cards.values():c['delta_power']=c['delta_toughness']=c['growth']=0
   self.receipts()
  if m=='new_entry':self.play('newcomer',destination='battlefield');self.receipts()
  if m=='combat':
   attacker='team_other' if k=='other_opposing_team' else self.first
   if k!='other_opposing_team':self.emit('begin_attackers');self.emit('attack',ref=attacker,value=1);self.cards[attacker]['tapped']=True;self.emit('finish_attackers')
   self.emit('begin_blockers');self.emit('advance_combat');self.emit('combat_damage');self.settle();self.emit('end_combat');defender=p if k=='other_opposing_team' else q;self.life[defender]-=max(0,self.stats(self.cards[attacker],'power'));self.receipts()
def matrix_case(name,cid,d,p,v,rows,o):
 mode,seat=v.rsplit('_',1);b=MatrixBoard(name,p,mode,int(seat),rows,o);b.emit('turn',player=b.owner,value=0);b.fund(0,[0]*6);b.fund(1,[0]*6);b.prepare();b.receipts()
 if b.cast_source():
  cut=len(b.steps);b.apply();b.after()
  if mode=='replay':suffix=b.steps[cut:];b.steps=b.steps[:cut]+[dict(op='capture')]+suffix+[dict(op='record_state'),dict(op='restore'),dict(op='ai_roundtrip')]+suffix+[dict(op='assert_recorded_state')]
 else:b.receipts()
 return dict(name=f'{PREFIX}_{cid}_{v}',card=name,fixture='empty_main',seed=123,setup=b.setup,steps=b.steps,_recipe=dict(family=FAMILY,version=2,variant=v,params=d['params'],oracle_text=d['oracle_text'],covered_clauses=p['clauses'],untested_components=GAPS+MATRIX_GAPS))
def expand(name,cid,d,p,selected,rows,o):
 if cid!=p['csvid'] or not selected or len(set(selected))!=len(selected) or set(selected)-set(variants(p)):raise ValueError('distinct declared variants required')
 validate_witnesses(o,rows);return [pilot_expand(name,cid,d,p,[v],rows,o)[0] if v=='effect_0' else matrix_case(name,cid,d,p,v,rows,o) for v in selected]
