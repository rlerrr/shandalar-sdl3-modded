"""Real paid ordered damage controls, complete pinned Oracle and source types."""
from pathlib import Path
from functools import lru_cache
import json
from library_search_recipes import wave6_exact as exact
from mass_owner_hand_return_recipes import Board as Ledger,price
FAMILY='fixed_multi_recipient_damage_spells';PREFIX='FixedMultiRecipientDamageSpellsRecipe'
PROFILE=Path(__file__).parent/'data/fixed_multi_recipient_damage_spells_wave9_profiles.json'
KINDS={11198:'two_any',2957:'three_any',4525:'creature2_player2',13197:'player3_creature3',16724:'creature3_player2',7463:'creature1_controller1'}
AMOUNTS={11198:[2,1],2957:[1,2,3],4525:[2,2],13197:[3,3],16724:[3,2],7463:[1,1]}
ROLES={11198:['any','any'],2957:['any','any','any'],4525:['creature','player_or_planeswalker'],13197:['player_or_planeswalker','creature'],16724:['creature','player_or_planeswalker'],7463:['creature','derived_controller_not_target']}
WITNESSES={'Hill Giant','Armored Cancrix','Forest','Island','Mountain'}
STATIC={'Hill Giant','Armored Cancrix'}
GAPS=['Six actual paid positive controls only. Full matrix awaits root calibration of ordered target pickers and Arcane lifecycle; no source-only failure or Native result is inferred.',
 'Whole printed any-target includes creatures, players and planeswalkers. Arc Trail requires two distinct targets; Cone requires three distinct targets. Positive controls select legal distinct objects. Original duplicate/insufficient-target negative intents remain held unless a safe real admission/offer observer is qualified; no forced illegal target or guessed optional Done.',
 'Lunge and Hungry Flames pick creature first, then player/planeswalker, even though storage swaps the creature to slot1. Punish the Enemy picks player/planeswalker first, then creature. All targets are mandatory and revalidate independently; partial/all-illegal response intentions remain for calibrated matrix.',
 'First Volley targets only a creature, then damages its actual current controller. No second player input is queued. Its whole printed Arcane subtype is retained; real ARCANE wrapper handles source resolution/grave. Initial hand contains no unrelated Splice card; unrelated external Splice composition is held.',
 'No direct damage-object response priority hook is assumed. Actual cast_response/resolve_response drains response AND parent; do not fabricate halfway stack/damage receipts.',
 'Live planeswalker targets require actual paid entry and live guard before supported loyalty observations. Dead/unentered counter sentinel values, generic offturn Sorcery negatives, terminal loss and optional AI strategy are held, never knowns.',
 'No source/history/type/state/counter setters, synthetic callbacks, result tokens or unconsumed-choice knowns. Real source mana, target identity/controller, marked damage, life, physical owner zones and exact source grave are measured.']
@lru_cache(None)
def profiles():return json.loads(PROFILE.read_bytes())
def classify(o,cid=None):
 pin=profiles()['sources'].get(o.get('name'))
 if not pin or not exact(pin['oracle'],o) or o.get('layout')!='normal':raise ValueError('whole exact normal source required')
 c=pin['registry']['csvid']
 if c not in KINDS or cid not in (None,c):raise ValueError('source identity mismatch')
 return dict(schema=1,csvid=c,kind=KINDS[c],printed_cost=o['mana_cost'],printed_type=o['type_line'],normal_mana=price(o),amounts=AMOUNTS[c],recipient_roles=ROLES[c],mandatory_target_count=3 if c==2957 else 1 if c==7463 else 2,distinct_targets=c in (11198,2957),clauses=[o['oracle_text']])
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
   if not exact(pin['oracle'],o.get(n)) or not exact(pin['registry'],r) or r.get('kind')!='card' or r.get('handler') in (None,'NULL','0') or r.get('handler')=='card_dummy' and n not in STATIC or o[n].get('layout')!='normal':raise ValueError('implemented source/witness changed: '+n)
   if group=='sources':classify(o[n])
class Board(Ledger):
 def build(self):
  p,q,c=self.owner,self.foe,self.p['csvid'];self.add('Armored Cancrix' if c in (2957,13197,16724) else 'Hill Giant','victim',q)
  if c==2957:self.add('Hill Giant','second',q)
  for seat in (0,1):
   for i,n in enumerate(('Forest','Island','Mountain')):self.add(n,'library'+str(seat)+'_'+str(i),seat,'library')
  self.seen={(self.zone_player(c),c['zone'],self.rows[c['name']]['csvid']) for c in self.cards.values()}
 def source_price(self):return list(self.p['normal_mana'])
 def targets(self):
  c,p,q=self.p['csvid'],self.owner,self.foe
  if c==13197:self.emit('choose_player',player=p,value=q);self.emit('choose_target',player=p,ref='victim')
  else:
   self.emit('choose_target',player=p,ref='victim')
   if c==2957:self.emit('choose_target',player=p,ref='second')
   if c!=7463:self.emit('choose_player',player=p,value=q)
 def cast_source(self):
  p=self.owner;self.fund(p,self.source_price());self.targets();self.emit('cast',ref='source',value=1);self.emit('assert_choices_consumed');self.emit('require_card',ref='source',property='in_hand',value=0);self.cards['source']['zone']='stack';self.stack=1;self.pools[p]=[0]*6;self.emit('assert_stack',value=1);self.money()
 def hit(self,ref,n):
  c=self.cards[ref];c['damage']+=n
  if c['damage']>=self.stats(c,'toughness'):c.update(zone='graveyard',tapped=False,damage=0)
 def apply(self):
  c,q=self.p['csvid'],self.foe;self.emit('announce_spell',ref='source');self.settle()
  if c==11198:self.hit('victim',2);self.life[q]-=1
  elif c==2957:self.hit('victim',1);self.hit('second',2);self.life[q]-=3
  elif c==4525:self.hit('victim',2);self.life[q]-=2
  elif c==13197:self.life[q]-=3;self.hit('victim',3)
  elif c==16724:self.hit('victim',3);self.life[q]-=2
  elif c==7463:controller=self.cards['victim']['player'];self.hit('victim',1);self.life[controller]-=1
  self.finish('source');self.receipts()
def expand(name,cid,d,p,selected,rows,o):
 if cid!=p['csvid'] or selected!=['effect_0']:raise ValueError('positive controls only until calibration')
 validate_witnesses(o,rows);b=Board(name,p,'control',0,rows,o);b.emit('turn',player=0,value=0);b.fund(0,[0]*6);b.fund(1,[0]*6);b.receipts();b.cast_source();b.apply()
 return [dict(name=f'{PREFIX}_{cid}_effect_0',card=name,fixture='empty_main',seed=123,setup=b.setup,steps=b.steps,_recipe=dict(family=FAMILY,version=2,variant='effect_0',params=d['params'],oracle_text=d['oracle_text'],covered_clauses=p['clauses'],untested_components=GAPS))]

# The six captured controls remain literal BODY/FULL authorities.
pilot_expand=expand
WITNESSES|={'Grizzly Bears','Scaled Wurm','Darksteel Myr','Jace Beleren','Counterspell','Boomerang','Heroic Intervention','Safe Passage','Gilded Light','Vampire Nighthawk','Elite Vanguard'}
STATIC|={'Grizzly Bears','Scaled Wurm','Elite Vanguard'}
COMMON=('effect_1','unfunded_0','wrong_color_1','countered_0','creature_removed_0','creature_hexproof_0','player_shroud_0','prevention_0','own_creature_0','foreign_0','indestructible_0','cleanup_0','combat_0','replay_0')
EXTRA={11198:('two_players_0','two_creatures_0','second_removed_0','walker_0','all_illegal_0'),2957:('three_creatures_0','second_removed_0','third_removed_0','walker_0','players_and_walker_0','all_illegal_0'),4525:('walker_0',),13197:('walker_0',),16724:('walker_0',),7463:('lethal_0','foreign_lethal_0','lifelink_recipient_0')}
MATRIX_GAPS=['Exact six calibrated controls remain unchanged. Novel cases add actual legal target shape/order, independent validity, linked current controller, real spell source damage, fees, protection/prevention, cleanup/combat and snapshot replay; no source-inferred knowns.',
 'Arc Trail/Cone distinct target admission is retained. No duplicate/insufficient illegal selections, unoffered Done, or guessed callback query is forced. Original impossible-admission intentions stay held; legal all-player/three-creature fixtures cover the printed range.',
 'Actual Gilded Light response makes only a targeted player illegal; First Volley still damages that controller because it is not a second target. Heroic Intervention response makes controlled creature targets illegal but leaves player targets legal. Mixed creature/player all-illegal requires a separately qualified multiple-response or phasing path, held rather than replaced. Arc/Cone actual all-creature targets can all become illegal through one real Heroic response.',
 'Planeswalkers enter by real paid Jace on their controller main. Live loyalty reads have fatal in_play guards. Expected lethal loyalty is proved by owner grave/battlefield receipts; no dead-counter sentinel expectation. Generic offturn Sorcery negative, exact terminal loss and arbitrary midway damage response window remain held.',
 'First Volley uses the real ARCANE wrapper and only one actual target. There are no other Splice cards in initial hands. Borrowed-owner lethal target and a real native lifelink recipient separately test current controller and actual spell-source attribution, not recipient ability transfer.',
 'resolve_response drains both response and parent; no intermediate parent-pending result is invented. Actual mana/life/zone/damage/counter outcomes remain Oracle-correct. AI menus/strategy and unused/unsupported observations never become knowns.']
def variants(p):return ['effect_0']+list(COMMON)+list(EXTRA[p['csvid']])
class MatrixBoard(Board):
 def remove(self,ref):self.cards.pop(ref,None);self.setup=[x for x in self.setup if x['ref']!=ref]
 def replace(self,ref,name):
  self.cards[ref].update(name=name,power=int(self.o[name].get('power','0') or '0'),toughness=int(self.o[name].get('toughness','0') or '0'));next(x for x in self.setup if x['ref']==ref)['name']=name
 def build(self):
  super().build();p,q,c,m=self.owner,self.foe,self.p['csvid'],self.mode
  self.recipients=['victim',q] if c in (11198,4525,16724) else ['victim','second',q] if c==2957 else [q,'victim'] if c==13197 else ['victim'];self.amounts=list(self.p['amounts']);self.response_target=None
  if m in ('own_creature','different_controller','combat'):
   self.cards['victim'].update(player=p,owner=p);next(x for x in self.setup if x['ref']=='victim')['player']=p
  if m in ('foreign','foreign_lethal'):
   self.cards['victim']['owner']=p;next(x for x in self.setup if x['ref']=='victim')['state']=['opponent_owned']
  if m=='indestructible':self.replace('victim','Darksteel Myr')
  if m in ('lethal','foreign_lethal'):self.replace('victim','Elite Vanguard')
  if m=='lifelink_recipient':self.replace('victim','Vampire Nighthawk')
  if m=='two_players':self.remove('victim');self.recipients=[q,p]
  if m in ('two_creatures','three_creatures','second_removed','third_removed','all_illegal'):
   if 'second' not in self.cards:self.add('Armored Cancrix','second',q)
   self.recipients=['victim','second']
   if c==2957:self.add('Scaled Wurm','third',q);self.recipients.append('third')
  if m in ('walker','players_and_walker'):
   self.add('Jace Beleren','walker',p if m=='players_and_walker' else q,'hand');self.cards['walker']['loyalty']=3
   if c==11198:self.recipients=['victim','walker']
   elif c==2957:self.recipients=[p,q,'walker'] if m=='players_and_walker' else ['walker','victim',q]
   elif c in (4525,16724):self.recipients=['victim','walker']
   elif c==13197:self.recipients=['walker','victim']
  if m=='countered':self.add('Counterspell','response',q,'hand')
  if m in ('creature_removed','second_removed','third_removed'):
   self.add('Boomerang','response',q,'hand');self.response_target='second' if m=='second_removed' else 'third' if m=='third_removed' else 'victim'
  if m in ('creature_hexproof','all_illegal'):self.add('Heroic Intervention','response',self.cards['victim']['player'],'hand')
  if m=='player_shroud':self.add('Gilded Light','response',q,'hand')
  if m=='prevention':self.add('Safe Passage','response',q,'hand')
  self.seen={(self.zone_player(x),x['zone'],self.rows[x['name']]['csvid']) for x in self.cards.values()}
 def prepare(self):
  p,q,m=self.owner,self.foe,self.mode
  if 'walker' in self.cards:
   actor=self.cards['walker']['player'];self.emit('turn',player=actor,value=0);self.play('walker',destination='battlefield');self.emit('require_card',ref='walker',property='in_play',value=1);self.emit('assert_counter',ref='walker',counter_kind='loyalty',value=3);self.emit('turn',player=p,value=0)
  if m=='combat':
   for seat in (q,p):self.emit('advance_scheduled_turn',value=seat);self.emit('untap_step',player=seat)
   self.emit('turn',player=p,value=0)
  if m=='lifelink_recipient':
   # No named lifelink getter: qualify this real ability through actual combat.
   for seat in (q,p):self.emit('advance_scheduled_turn',value=seat);self.emit('untap_step',player=seat)
   self.emit('turn',player=q,value=0);self.emit('begin_attackers');self.emit('attack',ref='victim',value=1);self.cards['victim']['tapped']=True;self.emit('finish_attackers');self.emit('begin_blockers');self.emit('advance_combat');self.emit('combat_damage');self.settle();self.emit('end_combat');self.life[p]-=2;self.life[q]+=2;self.receipts()
 def receipts(self):
  super().receipts()
  if 'walker' in self.cards and self.cards['walker']['zone']=='battlefield':self.emit('require_card',ref='walker',property='in_play',value=1);self.emit('assert_counter',ref='walker',counter_kind='loyalty',value=self.cards['walker']['loyalty'])
 def targets(self):
  for target in self.recipients:
   if isinstance(target,int):self.emit('choose_player',player=self.owner,value=target)
   else:self.emit('choose_target',player=self.owner,ref=target)
 def cast_source(self):
  p,m=self.owner,self.mode;due=self.source_price();pool=[0]*6 if m=='unfunded' else [sum(due),0,0,0,0,0] if m=='wrong_color' else list(due);denied=m in ('unfunded','wrong_color');self.fund(p,pool)
  if not denied:self.targets()
  self.emit('cast',ref='source',value=int(not denied));self.emit('assert_choices_consumed');self.emit('require_card',ref='source',property='in_hand',value=int(denied))
  if not denied:self.cards['source']['zone']='stack';self.stack=1;self.pools[p]=[0]*6
  self.emit('assert_stack',value=self.stack);self.money();return not denied
 def hit(self,ref,n):
  c=self.cards[ref]
  if 'loyalty' in c:
   c['loyalty']-=n
   if c['loyalty']<=0:c.update(zone='graveyard',tapped=False)
   return
  c['damage']+=n
  if c['damage']>=self.stats(c,'toughness') and 'Indestructible' not in self.o[c['name']].get('keywords',[]):c.update(zone='graveyard',tapped=False,damage=0)
 def apply(self):
  p,q,c,m=self.owner,self.foe,self.p['csvid'],self.mode;self.emit('announce_spell',ref='source');illegal=set();shield=None
  if 'response' in self.cards:
   self.cast('response',target=self.response_target,response=True);self.settle(response=True);self.finish('response')
   if self.response_target:
    self.cards[self.response_target].update(zone='hand',tapped=False,damage=0);illegal.add(self.response_target)
   if m in ('creature_hexproof','all_illegal'):
    actor=self.cards['response']['player'];illegal|={r for r in self.recipients if isinstance(r,str) and self.cards[r]['player']==actor and self.typ(self.cards[r],'Creature')}
   if m=='player_shroud':illegal.add(q)
   if m=='prevention':shield=q
  else:self.settle()
  def damage(target,n):
   if isinstance(target,int):
    if target!=shield:self.life[target]-=n
   elif not(self.cards[target]['player']==shield and self.typ(self.cards[target],'Creature')):self.hit(target,n)
  if m!='countered':
   if c==7463:
    target=self.recipients[0]
    if target not in illegal:
     controller=self.cards[target]['player'];damage(target,1);damage(controller,1)
   else:
    for target,n in zip(self.recipients,self.amounts):
     if target not in illegal:damage(target,n)
  self.finish('source');self.receipts()
 def after(self):
  if self.mode=='cleanup':
   self.emit('cleanup');self.emit('refresh')
   for x in self.cards.values():
    if x['zone']=='battlefield':x['damage']=0
   self.receipts()
  if self.mode=='combat':
   self.emit('begin_attackers');self.emit('attack',ref='victim',value=1);self.cards['victim']['tapped']=True;self.emit('finish_attackers');self.emit('begin_blockers');self.emit('advance_combat');self.emit('combat_damage');self.settle();self.emit('end_combat');self.life[self.foe]-=self.stats(self.cards['victim'],'power');self.receipts()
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
