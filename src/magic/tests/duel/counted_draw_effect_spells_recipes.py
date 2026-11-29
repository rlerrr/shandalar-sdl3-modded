"""Whole-Oracle paid counted draws; exact public state, history and colors."""
from collections import Counter
from functools import lru_cache
from pathlib import Path
import json
from recipes import cost_from_oracle
from hand_and_library_choice_spells_recipes import _CalibratedScene as Board,exact,shaped_steps as base_steps
FAMILY='counted_draw_effect_spells';LABEL='CountedDrawEffectSpellsRecipe';SEED=9013
PROFILE=Path(__file__).with_name('data')/(FAMILY+'_wave9_profiles.json')
ZONE=dict(hand=0,battlefield=1,library=2,graveyard=3,exile=4);ZERO=(0,)*6
ZENITH,VORTEX,MELODY,MAJESTY,SANGUI,REVELATION,MACHINE,SPECTRUM=11422,8034,9345,10209,13793,14622,18974,15282
MODES={
 ZENITH:('x_zero','x_one','x_three','target_other','off_turn','short_mana','countered'),
 VORTEX:('no_prior','prior_three','own_target','turn_reset','off_turn','short_mana','countered'),
 MELODY:('faerie','both_permanent_types','opponent_only','other_type','hand_witness','short_mana','countered'),
 MAJESTY:('power_zero','power_two','pumped','target_lost','foe_only','short_mana','countered'),
 SANGUI:('zero','single','hybrid_three','opponent_only','foils','short_mana','countered'),
 REVELATION:('zero','one_small','ferocious_one','ferocious_two','pump_boundary','opponent_only','short_mana','countered'),
 MACHINE:('no_artifacts','zero','mixed_max','foe_only','target_removed','short_mana','countered'),
 SPECTRUM:('one_color','two_colors','three_colors','four_colors','old_hand','short_mana','countered'),
}
GAPS={
 ZENITH:['Real paid X0/1/3 and target either player, off-turn Instant, owner-specific source self-shuffle after success; countered source stays grave. Enough library cards exist. Terminal insufficient-library draws and no-target/all-player-protection interactions remain held; no result-1 terminal known.'],
 VORTEX:['Actual paid Ancestral Recall creates three prior draws for the selected player; actual complete turn transitions reset history, with no set-history/counter. Draw2 is included before damage. Final hand/life receipts do not independently witness arbitrary intra-resolution triggered ability ordering; no terminal draw cases.'],
 MELODY:['Real subtype dialog Pick it from a creature -> live Scryb Sprites target -> one-option Faerie subtype dialog. This native type-selection UI is not a claim that Oracle targets that creature. Own Bitterblossom is a noncreature Kindred Faerie and counts; opponent-only and actual hand witness contrast. Auto random type, card-list mode5, changeling/canceled target restart paths are explicitly held.'],
 MAJESTY:['Own creature target, actual zero power and real paid Giant Growth/Unsummon responses change the resolution-time count or fizzle the sole target. Foe-only target denial uses actual cast rejection, not preliminary can_cast. Full response resolver drains both spells; no intermediate stack-only receipt or negative/terminal power-draw case.'],
 SANGUI:['Black devotion derives from full printed mana costs of actually controlled permanents, including all three U/B symbols on Nightveil Specter. Opposing/colored-nonblack/colorless foils and the source on stack never add black devotion. No devotion/history injection, damage-prevention assumption or terminal life loss.'],
 REVELATION:['Creature count and number of own power>=4 creatures are distinct metrics. Real Giant Growth gives exact1->4 boundary and actual cleanup expiration; opposing qualifying creatures excluded. No forged P/T or counters, no terminal draws/life or unobserved intra-resolution ordering.'],
 MACHINE:['Greatest actual own artifact mana value, not sum/count; real0-MV artifact creature, mixed0/4/8 and opposing artifact foils. Actual Naturalize response removes the maximum before draw. Artifact witnesses have no mana abilities, so insufficient payment is genuinely short. No random/terminal draw results.'],
 SPECTRUM:['Real1/2/3/4 paid-color pools; human actual generic colored clicks follow the calibrated converge_trample helper, excluding the already-paid printed U pip. Actor1 uses native payment; no mana_spent/info_slot fabricated. Human required discard inputs are real post-draw cards; AI hands/decks homogeneous. No terminal draws, illegal color choice, unconsumed-plan or AI identity known.'],
}
@lru_cache(maxsize=1)
def pins():return json.loads(PROFILE.read_bytes())
def mode_seats(cid):
 for mode in MODES[cid]:
  for p in (0,1):yield mode,p
def variants(s):return [f'{m}_{p}' for m,p in mode_seats(s['csvid'])]
def classify(record,cid):
 pin=pins()['sources'].get(record.get('name'))
 if cid not in MODES or not pin or pin['registry']['csvid']!=cid or not exact(pin['oracle'],record) or record.get('layout')!='normal':raise ValueError('whole pinned counted-draw source required')
 return dict(csvid=cid,mana_cost=record['mana_cost'])
def spec(d,r):
 pin=pins()['sources'].get(r.get('name'))
 if not pin:raise ValueError('whole source required')
 s=classify(r,pin['registry']['csvid']);v=d.get('variants')
 if d.get('family')!=FAMILY or type(d.get('version'))is not int or d['version']!=2 or not exact(d.get('params'),s) or d.get('oracle_text')!=r['oracle_text']:raise ValueError('exact counted-draw declaration required')
 if type(v)is not list or not v or any(type(x)is not str for x in v) or len(v)!=len(set(v)) or set(v)-set(variants(s)):raise ValueError('distinct explicit reviewed variants required')
 return dict(s,family=FAMILY)
def validate_witnesses(oracle,rows):
 for group in ('sources','witnesses'):
  for n,p in pins()[group].items():
   if not exact(oracle.get(n),p['oracle']) or not exact(rows.get(n),p['registry']) or p['registry']['kind']!='card':raise ValueError('changed counted-draw identity: '+n)
class Scene(Board):
 def __init__(self,*a,**kw):self.shuffles=[0,0];self.pts={};super().__init__(*a,**kw)
 def creature(self,ref,name,p):self.add(ref,name,p,'battlefield');self.pts[ref]=[int(self.oracle[name]['power']),int(self.oracle[name]['toughness'])]
 def configure(self):
  p,cid,m=self.actor,self.cid,self.mode;self.target=p if cid==ZENITH and m!='target_other' or cid==VORTEX and m=='own_target' else self.foe;self.x=0 if m=='x_zero' else 3 if m in ('x_three','target_other') else 1
  for q in (0,1):self.hand(q,['Forest'] if cid!=SPECTRUM or q!=p else [],prefix='protected');self.deck(q,['Forest']*16 if cid==SPECTRUM and p==1 else ['Grizzly Bears','Island','Forest','Mountain','Plains','Swamp','Air Elemental','Fervor','Forest','Island','Mountain','Plains','Swamp','Forest','Island','Mountain']);self.add('grave'+str(q),'Hill Giant',q,'graveyard');self.add('exile'+str(q),'Ornithopter',q,'exile')
  if cid==VORTEX and m in ('prior_three','turn_reset'):self.add('history','Ancestral Recall',p,'hand')
  if cid==MELODY:
   owner=self.foe if m in ('opponent_only','other_type') else p
   if m=='hand_witness':self.add('type_witness','Scryb Sprites',p,'hand')
   else:self.creature('type_witness','Scryb Sprites',owner)
   if m=='both_permanent_types':self.add('kindred','Bitterblossom',p,'battlefield');self.creature('foe_sprite','Scryb Sprites',self.foe)
   if m in ('other_type','both_permanent_types'):self.creature('creature_foil','Grizzly Bears',p)
  if cid==MAJESTY:
   self.creature('mark','Ornithopter' if m=='power_zero' else 'Grizzly Bears',self.foe if m=='foe_only' else p)
   if m=='pumped':self.add('response','Giant Growth',p,'hand')
   if m=='target_lost':self.add('response','Unsummon',self.foe,'hand')
  if cid==SANGUI:
   if m in ('single','foils'):self.creature('black1','Walking Corpse',p)
   if m in ('hybrid_three','foils'):self.creature('black3','Nightveil Specter',p)
   self.creature('foe_black','Nightveil Specter',self.foe)
   if m in ('zero','opponent_only','foils'):self.creature('green_foil','Grizzly Bears',p);self.creature('zero_foil','Ornithopter',p)
  if cid==REVELATION:
   self.creature('foe_big','Colossal Dreadmaw',self.foe)
   if m=='one_small':self.creature('small','Grizzly Bears',p)
   if m=='ferocious_one':self.creature('below','Hill Giant',p);self.creature('threshold','Rumbling Baloth',p)
   if m=='ferocious_two':self.creature('threshold','Rumbling Baloth',p);self.creature('above','Colossal Dreadmaw',p);self.creature('small','Ornithopter',p)
   if m=='pump_boundary':self.creature('mark','Scryb Sprites',p);self.creature('below','Hill Giant',p);self.add('response','Giant Growth',p,'hand')
   if m=='opponent_only':self.add('noncreature','Spellbook',p,'battlefield')
  if cid==MACHINE:
   if m in ('zero','mixed_max','foe_only','target_removed'):self.add('zero','Ornithopter',p,'battlefield');self.pts['zero']=[0,2]
   if m in ('mixed_max','target_removed'):self.add('maximum','Icy Manipulator',p,'battlefield')
   if m in ('mixed_max','foe_only'):self.add('highest',"Aladdin's Ring",self.foe if m=='foe_only' else p,'battlefield')
   if m=='target_removed':self.add('response','Naturalize',self.foe,'hand')
  if cid==SPECTRUM and m=='old_hand':self.hand(p,['Forest','Forest'] if p==1 else ['Divination','Spellbook'],prefix='old')
  if m=='countered':self.add('reply','Counterspell',self.foe,'hand')
 def receipt(self):
  self.emit('assert_stack',value=0);names=sorted({n for n,_,_ in self.cards.values()})
  for p in (0,1):
   self.mana(p);self.emit('assert_life',player=p,value=self.life[p]);self.emit('assert_shuffle_count',player=p,value=self.shuffles[p])
   for z,refs in self.zones[p].items():
    counts=Counter(self.cards[r][0] for r in refs);self.emit('assert_zone',player=p,zone=z,value=len(refs))
    for n in names:self.emit('assert_zone_multiplicity',player=p,zone=z,index=self.rows[n]['csvid'],value=counts[n])
    if z=='library' and not self.shuffles[p]:
     for i,r in enumerate(refs):self.emit('assert_zone_card',player=p,zone=z,index=i,value=self.id(r))
  for r,pt in self.pts.items():
   if self.cards[r][2]=='battlefield':
    self.emit('assert_card',r,prop='in_play',value=1);self.emit('assert_card',r,prop='power',value=pt[0]);self.emit('assert_card',r,prop='toughness',value=pt[1])
 def fee(self):
  if self.cid==ZENITH:
   if self.oracle[self.name]['mana_cost']!='{X}{U}{U}{U}':raise ValueError('exact XUUU source required')
   return [self.x,0,3,0,0,0]
  if self.cid==SPECTRUM:return {'two_colors':[0,0,1,0,3,0],'three_colors':[0,0,1,2,1,0],'four_colors':[0,1,1,1,1,0]}.get(self.mode,[3,0,1,0,0,0])
  return list(cost_from_oracle(self.oracle[self.name]))
 def cast(self,ref='source',target=None,response=False):
  n,p,_=self.cards[ref];pool=self.fee() if ref=='source' else cost_from_oracle(self.oracle[n]);self.mana(p,pool,True);self.emit('refresh')
  if not response:self.emit('require_can_cast',ref,value=1)
  if ref=='source':
   if self.cid==ZENITH:self.emit('choose_x',player=p,value=self.x)
   if self.cid==SPECTRUM and p==0:
    for color in range(1,6):
     for _ in range(pool[color]-int(color==2)):self.emit('choose_mana',player=p,color=color)
   if self.cid in (ZENITH,VORTEX):self.emit('choose_player',player=p,value=self.target)
   elif self.cid==MAJESTY:self.emit('choose_target','mark',player=p)
  elif target is not None:self.emit('choose_player',player=p,value=target)
  self.emit('cast_response' if response else 'cast',ref,value=1);self.emit('assert_unused_choices',value=0);self.move(ref,'stack');self.emit('require_card',ref,prop='in_hand',value=0);self.mana(p);self.emit('assert_stack',value=2 if response else 1)
 def history(self):
  self.cast('history',target=self.target);self.resolve();self.move('history','graveyard');self.draw(self.target,3);self.receipt()
  if self.mode=='turn_reset':
   for q in (self.foe,self.actor):self.emit('advance_turn');self.emit('untap_step',player=q)
   self.emit('turn',player=self.actor);self.emit('refresh');self.receipt()
 def respond(self):
  ref='response';n,p,_=self.cards[ref];self.emit('announce_spell','source');self.mana(p,cost_from_oracle(self.oracle[n]),True);self.emit('refresh');self.emit('choose_target','maximum' if self.cid==MACHINE else 'mark',player=p);self.emit('cast_response',ref,value=1);self.emit('require_card',ref,prop='in_hand',value=0);self.mana(p);self.emit('assert_stack',value=2);self.move(ref,'stack')
 def effect(self,response=False):
  p,cid,m=self.actor,self.cid,self.mode
  if cid==ZENITH:self.draw(self.target,self.x);self.move('source','library');self.shuffles[p]+=1
  elif cid==VORTEX:self.draw(self.target,2);self.life[self.target]-=2+(3 if m=='prior_three' else 0)
  elif cid==MELODY:
   self.emit('choose_dialog',player=p,value=2);self.emit('choose_target','type_witness',player=p);self.emit('choose_dialog',player=p,value=0)
   amount=sum('Faerie' in self.oracle[self.cards[r][0]]['type_line'] for r in self.zones[p]['battlefield']);self.draw(p,amount)
  elif cid==MAJESTY:
   if m=='target_lost':self.move('mark','hand')
   else:self.draw(p,self.pts['mark'][0])
  elif cid==SANGUI:
   amount=sum(self.oracle[self.cards[r][0]]['mana_cost'].count('{B}')+self.oracle[self.cards[r][0]]['mana_cost'].count('{U/B}') for r in self.zones[p]['battlefield']);self.draw(p,amount);self.life[p]-=amount
  elif cid==REVELATION:
   creatures=[r for r in self.zones[p]['battlefield'] if 'Creature' in self.oracle[self.cards[r][0]]['type_line']];self.draw(p,len(creatures));self.life[p]+=4*sum(self.pts[r][0]>=4 for r in creatures)
  elif cid==MACHINE:
   amount=max([0]+[int(self.oracle[self.cards[r][0]]['cmc']) for r in self.zones[p]['battlefield'] if 'Artifact' in self.oracle[self.cards[r][0]]['type_line']]);self.draw(p,amount)
  else:
   amount=sum(v>0 for v in self.fee()[1:]);new=self.draw(p,amount);chosen=list(self.zones[p]['hand'])[:2]
   if p==0:
    for r in chosen:self.choose(r,player=p)
   else:assert len({self.cards[r][0] for r in self.zones[p]['hand']})<=1
   for r in chosen:self.move(r,'graveyard')
  if response:self.emit('resolve_response');self.emit('assert_unused_choices',value=0);self.emit('assert_forced_zone_choices',value=0);self.emit('assert_stack',value=0);self.emit('refresh');self.move('response','graveyard')
  else:self.resolve()
  if cid!=ZENITH:self.move('source','graveyard')
 def perform(self):
  p,cid,m=self.actor,self.cid,self.mode
  if m=='short_mana' or cid==MAJESTY and m=='foe_only':
   fee=self.fee()
   if m=='short_mana':fee[next(i for i,n in enumerate(fee) if n and i>0)]-=1
   self.mana(p,fee,True);self.emit('refresh');self.emit('cast','source',value=0);self.emit('assert_unused_choices',value=0);self.mana(p,fee);self.mana(p,write=True);return
  if cid==VORTEX and m in ('prior_three','turn_reset'):self.history()
  self.cast()
  if m=='countered':
   self.emit('announce_spell','source');self.cast('reply',response=True);self.emit('resolve_response');self.emit('assert_unused_choices',value=0);self.move('source','graveyard');self.move('reply','graveyard');return
  response=m in ('pumped','target_lost','pump_boundary','target_removed')
  if response:
   self.respond()
   if m in ('pumped','pump_boundary'):self.pts['mark']=[v+3 for v in self.pts['mark']]
   if m=='target_removed':self.move('maximum','graveyard')
  self.effect(response)
  if m in ('pumped','pump_boundary'):
   self.receipt();self.emit('cleanup');self.pts['mark']=[v-3 for v in self.pts['mark']];self.emit('refresh')
 def play(self):
  super().play()
  if self.mode=='off_turn':
   s=list(self.steps[0]);s[4]=self.foe;self.steps[0]=tuple(s)
def shaped_steps(raw):
 for row,d in zip(raw,base_steps(raw)):
  op,ref,other,prop,p,v,z,i,c=row
  if op=='choose_x':d=dict(op=op,player=p,value=v)
  elif op=='choose_target':d=dict(op=op,ref=ref,player=p)
  elif op=='choose_mana':d=dict(op=op,player=p,color=c)
  elif op=='untap_step':d=dict(op=op,player=p)
  yield d
def expand(name,csvid,d,s,selected,rows,oracle):
 validate_witnesses(oracle,rows)
 if csvid!=s['csvid']:raise ValueError('changed counted-draw identity')
 names={r['csvid']:n for n,r in rows.items() if r['kind']=='card'};out=[]
 for v in selected:
  mode,p=v.rsplit('_',1);b=Scene(rows[name],int(p),mode,rows,oracle);b.play();setup=[]
  for ref,player,z,cid,state in b.setup:
   item=dict(ref=ref,player=player,zone=tuple(ZONE)[z],name=names[cid])
   if state:item['state']=['tapped']
   setup.append(item)
  out.append(dict(name=f'{LABEL}_{csvid}_{v}',card=name,fixture='empty_main',seed=SEED,setup=setup,steps=list(shaped_steps(b.steps)),_recipe=dict(family=FAMILY,version=2,variant=v,params=d['params'],oracle_text=d['oracle_text'],untested_components=GAPS[csvid])))
 return out

# Exact additive followers. Calibrated pilot scenes and declarations are retained.
PILOT_IDS=frozenset(MODES)
BIOMANTIC,DREAM,GRIM,NATURE,WATCH,THEFT,ARROWS,CAMARADERIE,INVENTORY,TRUTHS=8176,9518,12195,3015,5962,3575,4240,19303,16209,15398
MODES.update({
 BIOMANTIC:('blue_two','green_two','reverse_first','zero','noncreature_foils','one_legal','short_mana','countered'),
 DREAM:('zero','one','two','own_only','turn_reset','blue_fee','opponent_hexproof','short_mana','countered'),
 GRIM:('zero','one','three','typed_foils','foe_only','short_mana','countered'),
 NATURE:('zero','asymmetric','own_only','foe_only','typed_foils','short_mana','countered'),
 WATCH:('zero','one','three','opponent_attack','tapped_foil','blockers_boundary','short_mana','countered'),
 THEFT:('zero','one','three','typed_foils','opponent_hexproof','target_removed','short_mana','countered'),
 ARROWS:('zero','one','three','typed_foils','opponent_hexproof','target_removed','short_mana','countered'),
 CAMARADERIE:('zero','one','three','opponent_only','cleanup','short_mana','countered'),
 INVENTORY:('zero','one','three','foe_only','nonmatching','two_casts','short_mana','countered'),
 TRUTHS:('one_color','two_colors','three_colors','duplicate_color','colorless_generic','short_mana','countered'),
})
GAPS.update({
 BIOMANTIC:['Whole4{G/U}{G/U}{G/U} paid all U or all G with exactly one affordable hybrid allocation, so no unoffered mode intent. One actual selected player; callback derives the other distinct duel seat. Counts creatures, not noncreature permanents. Final two-draw outcome does not independently observe arbitrary triggered abilities between the two draw instructions. Multiplayer and one-target-lost-during-resolution remain held.'],
 DREAM:['Real Mind Rot causes0/1/2 opponent discards; real paid Barren Moor cycling causes only own discard and draw. A genuine Searing Blaze grave card is scanned by prepare_graveyard_abilities, registering native discard traps before history. Real turn/untap transitions test native per-turn discard reset. No tracker setters or AI chosen-identity guesses: Mind Rot target hands are homogeneous Forest. Opponent-only automatic target receives no unoffered player intent.'],
 GRIM:['Own public grave creature-card count includes artifact creature and excludes noncreature artifact/Sorcery; opposing grave cards unchanged. Exact finite library/hand identities. No terminal or arbitrary draw-trigger-order coverage.'],
 NATURE:['Each owner draws for their own grave creature cards with asymmetric independent counts and artifact-creature foils; no grave movement. Final two-owner receipts do not independently observe arbitrary APNAP draw-trigger order. No terminal draw-loss branch.'],
 WATCH:['Real mature creature attack declarations, actual own or opposing current turn, and optional real blocker declaration boundary; no seeded attacking flags. Tapped nonattacker and untapped creature foils never count. Finite draw receipts during combat do not claim combat damage or a simultaneous two-team attacking board.'],
 THEFT:['Actual target opponent is selected automatically by GS_CAN_ONLY_TARGET_OPPONENT: no unused target hint. Public tapped creatures versus untapped/own/noncreature foils, real Unsummon response removes one before resolution; seeded tapped fixture condition is declared explicitly. No invented prior tap action/history.'],
 ARROWS:['Independent whole Oracle/registry identity maps substantively to card_theft_of_dreams. Same actual automatic opponent target, real response and tapped creature count. Seeded tapped conditions are explicit; no invented prior tap/combat event.'],
 CAMARADERIE:['Own creature count determines equal draw/life; all own actual creature P/T gets+1/+1, opposing creatures unchanged; real cleanup expires only temporary P/T and preserves life/hand. No counters, injected pump flags or terminal draws. Final receipts do not prove arbitrary intra-resolution trigger ordering.'],
 INVENTORY:['Draw1 then own exact-name grave count, excluding current source on stack and opposing/nonmatching cards. Two paid casts rebind the unique live remaining hand copy with bind_hand_copy before second payment; actual first source in grave increases only second result. No stale hand reference or fabricated cast history. Distinct trigger timing between two draw instructions is held.'],
 TRUTHS:['Actual2B pools provide1/2/3 distinct paid colors; generic colorless contributes none. Human colored generic choices exclude the already paid printed B pip, as calibrated Brilliant Spectrum payment. Life loss and exact draw independently observed. No synthetic mana_spent flag or terminal loss/draw.'],
})
_PilotScene=Scene
class ExpandedScene(_PilotScene):
 def configure(self):
  if self.cid in PILOT_IDS:return super().configure()
  p,cid,m=self.actor,self.cid,self.mode;self.target=self.foe;self.shuffles=[0,0];self.tapped=set();self.attack_refs=[];self.active_source='source'
  for q in (0,1):
   self.hand(q,['Forest'],prefix='protected');self.deck(q,['Grizzly Bears','Island','Forest','Mountain','Plains','Swamp','Air Elemental','Fervor','Forest','Island','Mountain','Plains','Swamp','Forest','Island','Mountain']);self.add('grave'+str(q),'Divination' if cid in (GRIM,NATURE) else 'Hill Giant',q,'graveyard');self.add('exile'+str(q),'Ornithopter',q,'exile')
  if cid==BIOMANTIC:
   self.target=self.foe if m=='reverse_first' else p
   if m not in ('zero','one_legal'):
    self.creature('own0','Grizzly Bears',p);self.creature('other0','Ornithopter',self.foe);self.creature('other1','Scryb Sprites',self.foe)
   if m in ('zero','noncreature_foils'):self.add('own_noncreature','Spellbook',p,'battlefield');self.add('other_noncreature','Icy Manipulator',self.foe,'battlefield')
   if m=='one_legal':self.creature('shroud_player','True Believer',self.foe)
  elif cid==DREAM:
   self.add('registration','Searing Blaze',p,'graveyard')
   if m in ('one','two','turn_reset'):
    self.add('history','Mind Rot',p,'hand')
    if m in ('two','turn_reset'):self.hand(self.foe,['Forest'],prefix='discard')
   if m=='own_only':self.add('own_cycle','Barren Moor',p,'hand')
   if m=='opponent_hexproof':self.add('hexproof','Leyline of Sanctity',self.foe,'battlefield')
  elif cid in (GRIM,NATURE):
   own=3 if m=='three' else 1 if m in ('one','asymmetric','own_only','typed_foils') else 0
   foe=3 if m in ('foe_only','asymmetric') else 1 if m=='typed_foils' else 0
   for q,num in ((p,own),(self.foe,foe)):
    for i in range(num):self.add(f'creature_grave{q}_{i}',('Ornithopter','Grizzly Bears','Walking Corpse')[i%3],q,'graveyard')
    if m=='typed_foils':self.add('artifact_grave'+str(q),'Spellbook',q,'graveyard')
  elif cid==WATCH:
   self.attacker=self.foe if m=='opponent_attack' else p
   number=3 if m=='three' else 0 if m in ('zero','tapped_foil') else 1
   for i in range(number):
    ref='attacker'+str(i);self.creature(ref,'Grizzly Bears',self.attacker);self.attack_refs.append(ref)
   self.creature('untapped_nonattacker','Ornithopter',self.attacker)
   if m=='tapped_foil':self.creature('tapped_nonattacker','Grizzly Bears',self.attacker);self.add('tap_tool','Icy Manipulator',p,'battlefield')
  elif cid in (THEFT,ARROWS):
   count=3 if m=='three' else 0 if m in ('zero','opponent_hexproof') else 1
   for i in range(count):
    ref='tapped'+str(i);self.add(ref,'Grizzly Bears',self.foe,'battlefield',state=1);self.pts[ref]=[2,2];self.tapped.add(ref)
   self.creature('untapped_foil','Grizzly Bears',self.foe)
   if m=='typed_foils':
    self.add('tapped_artifact','Spellbook',self.foe,'battlefield',state=1);self.tapped.add('tapped_artifact');self.add('own_tapped','Grizzly Bears',p,'battlefield',state=1);self.pts['own_tapped']=[2,2];self.tapped.add('own_tapped')
   if m=='opponent_hexproof':self.add('hexproof','Leyline of Sanctity',self.foe,'battlefield')
   if m=='target_removed':self.add('response','Unsummon',self.foe,'hand')
  elif cid==CAMARADERIE:
   number=3 if m in ('three','cleanup') else 1 if m=='one' else 0
   for i in range(number):self.creature('own'+str(i),('Ornithopter','Grizzly Bears','Hill Giant')[i],p)
   self.creature('foe','Grizzly Bears',self.foe)
  elif cid==INVENTORY:
   number=3 if m=='three' else 1 if m in ('one','two_casts') else 0
   for i in range(number):self.add('old'+str(i),self.name,p,'graveyard')
   if m=='foe_only':
    for i in range(3):self.add('foe_old'+str(i),self.name,self.foe,'graveyard')
   if m=='nonmatching':self.add('nonmatching','Divination',p,'graveyard')
   if m=='two_casts':self.add('second',self.name,p,'hand')
  if m=='countered':self.add('reply','Counterspell',self.foe,'hand')
 def fee(self):
  if self.cid in PILOT_IDS:return super().fee()
  if self.cid==BIOMANTIC:return [4,0,0,3,0,0] if self.mode=='green_two' else [4,0,3,0,0,0]
  if self.cid==DREAM:return [0,0,1,0,0,0] if self.mode=='blue_fee' else [0,1,0,0,0,0]
  if self.cid==TRUTHS:return {'two_colors':[1,1,1,0,0,0],'three_colors':[0,1,1,0,1,0],'duplicate_color':[0,2,1,0,0,0]}.get(self.mode,[2,1,0,0,0,0])
  return list(cost_from_oracle(self.oracle[self.name]))
 def cast(self,ref='source',target=None,response=False):
  if self.cid in PILOT_IDS:return super().cast(ref,target,response)
  n,p,_=self.cards[ref];pool=self.fee() if ref=='source' else cost_from_oracle(self.oracle[n]);self.mana(p,pool,True);self.emit('refresh')
  if not response:self.emit('require_can_cast',ref,value=1)
  if ref=='source':
   if self.cid==BIOMANTIC:self.emit('choose_player',player=p,value=self.target)
   if self.cid==TRUTHS and p==0:
    for color in range(1,6):
     for _ in range(pool[color]-int(color==1)):self.emit('choose_mana',player=p,color=color)
  elif target is not None:self.emit('choose_player',player=p,value=target)
  self.emit('cast_response' if response else 'cast',ref,value=1);self.emit('assert_unused_choices',value=0);self.move(ref,'stack');self.emit('require_card',ref,prop='in_hand',value=0);self.mana(p);self.emit('assert_stack',value=2 if response else 1)
 def receipt(self):
  super().receipt()
  if self.cid not in PILOT_IDS:
   # Explicit receipt order from the immutable captured268 authority.
   order={'three':('tapped1','tapped0','tapped2'),'typed_foils':('tapped_artifact','tapped0','own_tapped')}.get(self.mode,('tapped_nonattacker',) if self.cid==WATCH else ('tapped0',))
   assert self.tapped.issubset(order),'undeclared tapped receipt reference'
   for r in order:
    if r in self.tapped and self.cards[r][2]=='battlefield':self.emit('assert_card',r,prop='tapped',value=1)
 def history(self):
  if self.cid in PILOT_IDS:return super().history()
  self.emit('prepare_graveyard_abilities');self.emit('refresh')
  if self.mode=='own_only':
   self.mana(self.actor,[0,1,0,0,0,0],True);self.emit('refresh');self.emit('require_can_activate_hand','own_cycle',value=1);self.emit('choose_dialog',player=self.actor,value=1);self.emit('activate_hand','own_cycle',value=1);self.emit('assert_unused_choices',value=0);self.move('own_cycle','graveyard');self.mana(self.actor);self.emit('assert_stack',value=1);self.resolve();self.draw(self.actor,1);self.receipt()
  elif self.mode in ('one','two','turn_reset'):
   self.cast('history',target=self.foe);discard=list(self.zones[self.foe]['hand'])[:2];assert all(self.cards[r][0]=='Forest' for r in self.zones[self.foe]['hand'])
   if self.foe==0:
    for r in discard:self.choose(r,player=0)
   self.resolve();self.move('history','graveyard')
   for r in discard:self.move(r,'graveyard')
   self.receipt()
   if self.mode=='turn_reset':
    for q in (self.foe,self.actor):self.emit('advance_turn');self.emit('untap_step',player=q)
    self.emit('turn',player=self.actor);self.emit('refresh');self.receipt()
 def declare(self):
  # Each real ready step belongs to the active player. No forged attack/sick flags.
  turns=3 if self.attacker!=self.actor else 2
  for i in range(turns):self.emit('advance_turn');self.emit('untap_step',player=self.foe if i%2==0 else self.actor)
  self.emit('turn',player=self.attacker);self.emit('refresh')
  self.tapped.clear()
  if self.mode=='tapped_foil':
   self.mana(self.actor,[1,0,0,0,0,0],True);self.emit('refresh');self.emit('require_can_activate','tap_tool',value=1);self.emit('choose_target','tapped_nonattacker',player=self.actor);self.emit('activate','tap_tool',value=1);self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=1);self.mana(self.actor);self.resolve();self.tapped.add('tapped_nonattacker');self.emit('assert_card','tapped_nonattacker',prop='tapped',value=1)
  self.emit('begin_attackers')
  for r in self.attack_refs:self.emit('attack',r,value=1)
  self.emit('finish_attackers')
  for r in self.attack_refs:self.emit('assert_card',r,prop='attacking',value=1);self.emit('assert_card',r,prop='tapped',value=1)
  self.emit('assert_card','untapped_nonattacker',prop='attacking',value=0)
  if self.mode=='blockers_boundary':self.emit('begin_blockers')
 def effect(self,response=False):
  if self.cid in PILOT_IDS:return super().effect(response)
  p,cid,m=self.actor,self.cid,self.mode
  if cid==BIOMANTIC:
   for q in (self.target,1-self.target):self.draw(p,sum('Creature' in self.oracle[self.cards[r][0]]['type_line'] for r in self.zones[q]['battlefield']))
  elif cid==DREAM:self.draw(p,1 if m=='one' else 2 if m=='two' else 0)
  elif cid in (GRIM,NATURE):
   for q in (p,self.foe) if cid==NATURE else (p,):self.draw(q,sum('Creature' in self.oracle[self.cards[r][0]]['type_line'] for r in self.zones[q]['graveyard']))
  elif cid==WATCH:self.draw(p,len(self.attack_refs))
  elif cid in (THEFT,ARROWS):self.draw(p,sum(r in self.tapped and 'Creature' in self.oracle[self.cards[r][0]]['type_line'] for r in self.zones[self.foe]['battlefield']))
  elif cid==CAMARADERIE:
   refs=[r for r in self.zones[p]['battlefield'] if 'Creature' in self.oracle[self.cards[r][0]]['type_line']];self.draw(p,len(refs));self.life[p]+=len(refs)
   for r in refs:self.pts[r]=[n+1 for n in self.pts[r]]
  elif cid==INVENTORY:self.draw(p,1);self.draw(p,sum(self.cards[r][0]==self.name for r in self.zones[p]['graveyard']))
  elif cid==TRUTHS:
   amount=sum(v>0 for v in self.fee()[1:]);self.draw(p,amount);self.life[p]-=amount
  if response:self.emit('resolve_response');self.emit('assert_unused_choices',value=0);self.emit('assert_forced_zone_choices',value=0);self.emit('assert_stack',value=0);self.emit('refresh');self.move('response','graveyard')
  else:self.resolve()
  self.move(self.active_source,'graveyard')
 def perform(self):
  if self.cid in PILOT_IDS:return super().perform()
  p,cid,m=self.actor,self.cid,self.mode
  if m in ('short_mana','one_legal','opponent_hexproof'):
   fee=self.fee()
   if m=='short_mana':fee[next(i for i,n in enumerate(fee) if n and i>0)]-=1
   self.mana(p,fee,True);self.emit('refresh');self.emit('cast','source',value=0);self.emit('assert_unused_choices',value=0);self.mana(p,fee);self.mana(p,write=True);return
  if cid==DREAM:self.history()
  if cid==WATCH:self.declare()
  self.cast()
  if m=='countered':
   self.emit('announce_spell','source');self.cast('reply',response=True);self.emit('resolve_response');self.emit('assert_unused_choices',value=0);self.move('source','graveyard');self.move('reply','graveyard');return
  response=cid in (THEFT,ARROWS) and m=='target_removed'
  if response:
   self.emit('announce_spell','source');self.mana(self.foe,[0,0,1,0,0,0],True);self.emit('refresh');self.emit('choose_target','tapped0',player=self.foe);self.emit('cast_response','response',value=1);self.emit('require_card','response',prop='in_hand',value=0);self.mana(self.foe);self.emit('assert_stack',value=2);self.move('response','stack');self.move('tapped0','hand')
  self.effect(response)
  if cid==CAMARADERIE:
   self.receipt();self.emit('cleanup')
   for r in self.zones[p]['battlefield']:
    if r in self.pts:self.pts[r]=[n-1 for n in self.pts[r]]
   self.emit('refresh')
  if cid==INVENTORY and m=='two_casts':
   self.receipt();self.emit('bind_hand_copy','second',player=p,index=0,value=cid);self.emit('require_card','second',prop='in_hand',value=1);self.cast('second');self.active_source='second';self.effect();self.active_source='source'
Scene=ExpandedScene
_pilot_shapes=shaped_steps
def shaped_steps(raw):
 for row,d in zip(raw,_pilot_shapes(raw)):
  op,ref,other,prop,p,v,z,i,c=row
  if op in ('require_can_activate_hand','activate_hand','require_can_activate','activate'):d=dict(op=op,ref=ref,value=v)
  elif op in ('attack',):d=dict(op=op,ref=ref,value=v)
  elif op=='bind_hand_copy':d=dict(op=op,ref=ref,player=p,index=i,value=v)
  yield d
