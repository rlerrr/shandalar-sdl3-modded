"""Actual paid named/typed top-library reveal controls; whole Oracle pinned."""
from collections import Counter
from functools import lru_cache
from pathlib import Path
import json
from recipes import cost_from_oracle
from hand_and_library_choice_spells_recipes import _CalibratedScene as Board,exact,shaped_steps as base_shapes
FAMILY='named_and_typed_library_reveal_effects';LABEL='NamedAndTypedLibraryRevealEffectsRecipe';SEED=9030
PROFILE=Path(__file__).with_name('data')/(FAMILY+'_wave9_profiles.json')
ZONE=dict(hand=0,battlefield=1,library=2,graveyard=3,exile=4);ZERO=(0,)*6
PETRA,WOOD,RESEARCH,SHAMAN,MISE=741,3335,4978,6070,17812
MODES={PETRA:('named_match',),WOOD:('two_matches',),RESEARCH:('two_matches',),SHAMAN:('chosen_wurm',),MISE:('matched_draw_three',)}
EARLY_CONTROLS=tuple((cid,modes[0]+'_0') for cid,modes in MODES.items())
GAPS={cid:['Controls-first: one real Human0 positive/card; whole pinned Oracle preserved. No broad variants before actual root calibration.', 'Human0 CARD_NAME is a registered CSVID consumed through the native legal type/test filter. Exact AI chosen-name/subtype identities remain policy/input holds; no forced unsupported player1 name intent or strategy Known.', 'Reveal notice/direct show_deck inputs follow the source-qualified native request only. No private renderer visibility claim, conditional information cancellation, repeated speculative ACK, unused-input or unsupported sentinel Known.', 'Original full legal fee, tap/readiness, match/miss/type/count/short/empty/owner/current-library/source-loss/counter/replay intentions await calibration, not replaced by weaker expectations.'] for cid in MODES}
GAPS[PETRA]+=['Target Human0 chooses the name even when a later source-controller mirror is AI1. Full physical match movement is library minus1/hand plus1, not a copied hand card. No source-only bug signature is inferred.']
GAPS[WOOD]+=['Native direct information window is bounded top4, all matching named creatures go to hand and every other revealed card to graveyard. No extra Done is invented. AI random naming and AI empty-library scan are explicit unqualified drafts.']
GAPS[RESEARCH]+=['Any name except a basic-land card name is legal; nonbasic land remains a future real typed boundary. Top7 matching cards go to hand, all others exile; spell itself goes to graveyard. Basic-name injection is a protocol error, not a card-rule test.']
GAPS[SHAMAN]+=['Chosen type uses real native menu, a live Craw Wurm target and its actual Wurm subtype choice. No subtype setter or fake legacy. AI Auto/random type choice remains held.']
GAPS[MISE]+=['Match means three real draws including the revealed top; miss leaves that top in library. Matching libraries shorter than3 retain the original terminal-draw-loss intent as an unsupported result-envelope hold; no terminal result-1 Known.']
@lru_cache(maxsize=1)
def pins():return json.loads(PROFILE.read_bytes())
def mode_seats(cid):
 for mode in MODES[cid]:yield mode,0
def variants(s):return [f'{m}_{p}' for m,p in mode_seats(s['csvid'])]
def classify(record,cid):
 pin=pins()['sources'].get(record.get('name'))
 if cid not in MODES or not pin or pin['registry']['csvid']!=cid or not exact(pin['oracle'],record) or record.get('layout')!='normal':raise ValueError('whole pinned named/typed library source required')
 return dict(csvid=cid,mana_cost=record['mana_cost'])
def spec(d,r):
 pin=pins()['sources'].get(r.get('name'))
 if not pin:raise ValueError('whole source required')
 s=classify(r,pin['registry']['csvid']);v=d.get('variants')
 if d.get('family')!=FAMILY or type(d.get('version'))is not int or d['version']!=2 or not exact(d.get('params'),s) or d.get('oracle_text')!=r['oracle_text']:raise ValueError('exact declaration required')
 if type(v)is not list or not v or len(v)!=len(set(v)) or any(type(x)is not str for x in v) or set(v)-set(variants(s)):raise ValueError('explicit supported variants required')
 return dict(s,family=FAMILY)
def validate_witnesses(oracle,rows):
 for group in ('sources','witnesses'):
  for n,p in pins()[group].items():
   if not exact(oracle.get(n),p['oracle']) or not exact(rows.get(n),p['registry']) or p['registry']['kind']!='card':raise ValueError('whole identity changed: '+n)
class Scene(Board):
 def __init__(self,*a,**kw):self.tapped=False;super().__init__(*a,**kw)
 def configure(self):
  deck=['Craw Wurm','Forest','Island','Mountain','Plains']
  if self.cid==WOOD:deck=['Craw Wurm','Forest','Craw Wurm','Island','Mountain','Plains']
  elif self.cid==RESEARCH:deck=['Craw Wurm','Forest','Spellbook','Craw Wurm','Island','Ornithopter','Mountain','Plains']
  elif self.cid==MISE:deck=['Craw Wurm','Forest','Island','Mountain','Plains']
  for p in (0,1):
   self.deck(p,deck if p==self.actor else ['Plains','Mountain','Island','Forest']);self.hand(p,['Hill Giant'],'other_hand');self.add('old_grave'+str(p),'Grizzly Bears',p,'graveyard');self.add('old_exile'+str(p),'Ornithopter',p,'exile')
  if self.cid==SHAMAN:self.add('type_witness','Craw Wurm',self.actor,'battlefield',2)
 def receipt(self):
  self.emit('assert_stack',value=0);names=sorted({n for n,_,_ in self.cards.values()})
  for p in (0,1):
   self.mana(p);self.emit('assert_life',player=p,value=self.life[p]);self.emit('assert_shuffle_count',player=p,value=0)
   for z,refs in self.zones[p].items():
    counts=Counter(self.cards[r][0] for r in refs);self.emit('assert_zone',player=p,zone=z,value=len(refs))
    for n in names:self.emit('assert_zone_multiplicity',player=p,zone=z,index=self.rows[n]['csvid'],value=counts[n])
    if z=='library':
     for i,r in enumerate(refs):self.emit('assert_zone_card',player=p,zone=z,index=i,value=self.id(r))
  if self.cards['source'][2]=='battlefield':self.emit('require_card','source',prop='in_play',value=1);self.emit('assert_card','source',prop='tapped',value=int(self.tapped))
 def paid_source(self):
  p=self.actor;self.mana(p,cost_from_oracle(self.oracle[self.name]),True);self.emit('refresh');self.emit('cast','source',value=1);self.move('source','stack');self.mana(p);self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=1)
  if self.cid in (PETRA,WOOD,SHAMAN):
   self.resolve();self.move('source','battlefield');self.receipt()
   for q in (self.foe,p):self.emit('advance_scheduled_turn',value=q);self.emit('untap_step',player=q)
   self.emit('turn',player=p);self.emit('refresh');self.emit('require_card','source',prop='sick',value=0);self.emit('require_can_activate','source',value=1)
   if self.cid==PETRA:self.emit('choose_player',player=p,value=0)
   self.emit('activate','source',value=1);self.tapped=True;self.emit('require_card','source',prop='tapped',value=1);self.emit('assert_stack',value=1);self.mana(p);self.emit('assert_unused_choices',value=0)
 def selection(self):
  p=self.actor
  if self.cid==SHAMAN:
   self.emit('choose_dialog',player=p,value=2);self.emit('choose_target','type_witness',player=p);self.emit('choose_dialog',player=p,value=0);self.emit('choose_dialog',player=p,value=0)
  else:
   self.emit('choose_card_name',player=0,value=self.rows['Craw Wurm']['csvid'])
   if self.cid in (WOOD,RESEARCH):self.done(p)
   else:self.emit('choose_dialog',player=p,value=0)
  prefix=list(self.zones[p]['library'][:4 if self.cid==WOOD else 7 if self.cid==RESEARCH else 3 if self.cid==MISE else 1])
  self.resolve()
  if self.cid==MISE:
   for r in prefix:self.move(r,'hand')
  else:
   for r in prefix:self.move(r,'hand' if self.cards[r][0]=='Craw Wurm' else 'exile' if self.cid==RESEARCH else 'graveyard')
  if self.cid in (RESEARCH,MISE):self.move('source','graveyard')
  self.receipt()
 def perform(self):self.paid_source();self.selection()
 def play(self):
  self.emit('turn',player=self.actor);self.emit('present_ai_dialogs',value=1)
  for p in (0,1):self.mana(p,write=True)
  self.emit('refresh');self.receipt();self.emit('capture');at=len(self.steps);self.perform();suffix=list(self.steps[at:]);self.emit('record_state');self.emit('ai_roundtrip');self.emit('restore');self.steps.extend(suffix);self.emit('assert_recorded_state')
def shaped_steps(raw):
 for row,d in zip(raw,base_shapes(raw)):
  op,ref,other,prop,p,v,z,i,c=row
  if op in ('require_can_activate','activate'):d=dict(op=op,ref=ref,value=v)
  elif op in ('present_ai_dialogs','advance_scheduled_turn'):d=dict(op=op,value=v)
  elif op in ('untap_step','upkeep_step'):d=dict(op=op,player=p)
  elif op=='choose_card_name':d=dict(op=op,player=p,value=v)
  elif op=='choose_target':d=dict(op=op,ref=ref,player=p)
  yield d
def expand(name,csvid,d,s,selected,rows,oracle):
 validate_witnesses(oracle,rows)
 if s['csvid']!=csvid:raise ValueError('changed source')
 byid={r['csvid']:n for n,r in rows.items() if r['kind']=='card'};out=[]
 for v in selected:
  mode,p=v.rsplit('_',1);b=Scene(rows[name],int(p),mode,rows,oracle);b.play();setup=[]
  for ref,q,z,cid,state in b.setup:
   item=dict(ref=ref,player=q,zone=tuple(ZONE)[z],name=byid[cid])
   if state:item['state']=[n for bit,n in ((1,'tapped'),(2,'sick'),(16,'opponent_owned')) if state&bit]
   setup.append(item)
  out.append(dict(name=f'{LABEL}_{csvid}_{v}',fixture='empty_main',seed=SEED,setup=setup,steps=list(shaped_steps(b.steps)),_recipe=dict(family=FAMILY,version=2,variant=v,params=dict(csvid=csvid,mana_cost=s['mana_cost']),oracle_text=oracle[name]['oracle_text'],untested_components=GAPS[csvid])))
 return out

# Additive full matrix. Exact calibrated controls keep their original implementation
# and literal FULL metadata; no runtime outcome is inferred for any new scene.
_ControlScene=Scene
_ControlExpand=expand
_CONTROL_KEYS=frozenset((cid,mode,0) for cid,modes in MODES.items() for mode in modes)
_EXTRA={
 PETRA:('named_miss','land_match','empty_library','short_one','cross_owner','sick','tapped','short_cast','countered','source_lost','current_library','put_not_draw'),
 WOOD:('no_match','all_matches','short_two','empty_library','sick','tapped','short_cast','countered','source_lost','current_library','repeat_after_untap','put_not_draw'),
 RESEARCH:('nonbasic_name','artifact_name','no_match','all_matches','short_two','empty_library','named_eighth','short_cast','countered','current_library','put_not_draw'),
 SHAMAN:('noncreature_foil','nonmatching_creature','short_one','empty_library','sick','tapped','short_cast','countered','source_lost','current_library','repeat_after_untap'),
 MISE:('named_miss','artifact_name','top_land','exact_three','empty_library','short_cast','countered','current_library','off_turn','draw_not_put')}
MODES={cid:old+_EXTRA[cid] for cid,old in MODES.items()}
NOVEL_CONTROLS=((PETRA,'named_miss_0'),(WOOD,'no_match_0'),(RESEARCH,'nonbasic_name_0'),(SHAMAN,'noncreature_foil_0'),(MISE,'named_miss_0'))
FULL_GAPS={cid:GAPS[cid]+['Additive full matrix after actual five-control calibration. Every novel case requires its own actual capture, including superficially equivalent native aborts; no inferred pass, signature or post-abort effect/replay claim.', 'Exact AI card-name/subtype preferences and unoffered naming inputs remain held. Petra cross-controller source1 targets Human0 and uses actual Human0 naming; it does not manufacture an AI name choice.', 'Actual source casts/fees, native tap/readiness, bounded names/types/remainders, countered source, live source departure and current library through real paid Tome are independent. Generic offturn Sorcery rejection remains an adapter hold; only Mise has actual offturn Instant positive.', 'Matching Mise with fewer than3 cards remains a terminal-envelope hold; nonempty reveal acknowledgements are queued only for actual source-qualified windows, never repeated speculative or optional informational choices.'] for cid in MODES}
def mode_seats(cid):
 for mode in MODES[cid]:yield mode,1 if mode=='cross_owner' else 0
class Scene(_ControlScene):
 def is_control(self):return (self.cid,self.mode,self.actor) in _CONTROL_KEYS
 def configure(self):
  if self.is_control():return super().configure()
  c,m,p=self.cid,self.mode,self.actor;self.libp=0 if c==PETRA else p;self.chosen='Forest' if m=='land_match' else 'Spellbook' if m=='artifact_name' else 'Bojuka Bog' if m=='nonbasic_name' else 'Craw Wurm'
  names=['Craw Wurm','Forest','Island','Mountain','Plains']
  if c==WOOD:names=['Craw Wurm','Forest','Craw Wurm','Island','Mountain','Plains']
  elif c==RESEARCH:names=['Craw Wurm','Forest','Spellbook','Craw Wurm','Island','Ornithopter','Mountain','Plains']
  if m in ('named_miss','no_match'):names=['Grizzly Bears','Forest','Island','Mountain','Plains','Spellbook','Ornithopter','Craw Wurm']
  elif m=='land_match':names=['Forest','Craw Wurm','Island','Mountain','Plains']
  elif m=='nonbasic_name':names=['Bojuka Bog','Forest','Craw Wurm','Bojuka Bog','Island','Spellbook','Mountain','Plains']
  elif m=='artifact_name':names=['Spellbook','Forest','Spellbook','Mountain','Plains','Craw Wurm','Island','Ornithopter']
  elif m=='all_matches':names=['Craw Wurm']*(4 if c==WOOD else 7)+['Forest','Island']
  elif m=='short_one':names=['Craw Wurm']
  elif m=='short_two':names=['Craw Wurm','Forest']
  elif m=='empty_library':names=[]
  elif m=='named_eighth':names=['Forest','Island','Mountain','Plains','Grizzly Bears','Spellbook','Ornithopter','Craw Wurm']
  elif m in ('noncreature_foil','top_land'):names=['Forest','Island','Mountain','Craw Wurm','Plains']
  elif m=='nonmatching_creature':names=['Grizzly Bears','Forest','Island','Mountain','Plains']
  elif m=='exact_three':names=['Craw Wurm','Forest','Island']
  elif m=='repeat_after_untap' and c==SHAMAN:names=['Forest','Island','Mountain','Plains']
  for q in (0,1):
   self.deck(q,names if q==self.libp else ['Plains','Mountain','Island','Forest']);self.hand(q,['Hill Giant'],'other_hand');self.add('old_grave'+str(q),'Grizzly Bears',q,'graveyard');self.add('old_exile'+str(q),'Ornithopter',q,'exile')
  if c==SHAMAN:self.add('type_witness','Craw Wurm',p,'battlefield',2)
  if m=='countered':self.add('reply','Counterspell',self.foe,'hand')
  if m=='tapped':self.add('tap_tool','Icy Manipulator',p,'battlefield')
  if m=='source_lost':self.add('remove_tool','Seal of Removal',p,'battlefield')
  if m=='current_library':self.add('draw_tool','Jayemdae Tome',p,'battlefield')
  if m in ('draw_not_put','put_not_draw'):self.add('draw_witness','Nekusar, the Mindrazer',self.foe,'battlefield',2)
 def mature_full(self):
  for q in (self.foe,self.actor):self.emit('advance_scheduled_turn',value=q);self.emit('untap_step',player=q)
  self.tapped=False;self.emit('turn',player=self.actor);self.emit('refresh');self.emit('require_card','source',prop='sick',value=0)
 def cast_full(self):
  p,m=self.actor,self.mode;fee=list(cost_from_oracle(self.oracle[self.name]));budget=list(fee)
  if m=='off_turn':self.emit('turn',player=self.foe)
  if m=='short_cast':budget[next(i for i in range(1,6) if fee[i])]-=1
  self.mana(p,budget,True);self.emit('refresh');self.emit('cast','source',value=int(m!='short_cast'));self.emit('assert_unused_choices',value=0)
  if m=='short_cast':
   self.mana(p,budget);self.emit('require_card','source',prop='in_hand',value=1);self.emit('assert_stack',value=0);self.mana(p,write=True);self.receipt();return False
  self.move('source','stack');self.mana(p);self.emit('require_card','source',prop='in_hand',value=0);self.emit('assert_stack',value=1)
  if m=='countered':
   q=self.foe;self.emit('announce_spell','source');self.mana(q,cost_from_oracle(self.oracle['Counterspell']),True);self.emit('refresh');self.emit('cast_response','reply',value=1);self.move('reply','stack');self.mana(q);self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=2);self.emit('resolve_response');self.move('reply','graveyard');self.move('source','graveyard');self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=0);self.emit('refresh');self.receipt();return False
  if self.cid in (PETRA,WOOD,SHAMAN):self.resolve();self.move('source','battlefield');self.receipt()
  return True
 def tap_full(self):
  p=self.actor;self.mana(p,(1,0,0,0,0,0),True);self.emit('refresh');self.emit('require_can_activate','tap_tool',value=1);self.emit('choose_target','source',player=p);self.emit('activate','tap_tool',value=1);self.mana(p);self.emit('require_card','tap_tool',prop='tapped',value=1);self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=1);self.resolve();self.tapped=True;self.emit('require_card','source',prop='tapped',value=1)
 def activate_full(self):
  p,m=self.actor,self.mode;denied=m in ('sick','tapped');self.emit('require_can_activate','source',value=int(not denied))
  if denied:self.emit('activate','source',value=0);self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=0);self.receipt();return False
  if self.cid==PETRA:self.emit('choose_player',player=p,value=self.libp)
  self.emit('activate','source',value=1);self.tapped=True;self.emit('require_card','source',prop='tapped',value=1);self.mana(p);self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=1);return True
 def response_full(self):
  p,m=self.actor,self.mode
  if m=='source_lost':
   self.emit('require_can_activate','remove_tool',value=1);self.emit('choose_target','source',player=p);self.emit('activate','remove_tool',value=1);self.move('remove_tool','graveyard');self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=2);self.move('source','hand');self.tapped=False
  elif m=='current_library':
   self.mana(p,(4,0,0,0,0,0),True);self.emit('refresh');self.emit('require_can_activate','draw_tool',value=1);self.emit('activate','draw_tool',value=1);self.mana(p);self.emit('require_card','draw_tool',prop='tapped',value=1);self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=2);self.move(self.zones[p]['library'][0],'hand')
 def selection_full(self):
  p,c=self.actor,self.cid;lp=self.libp;prefix=list(self.zones[lp]['library'][:4 if c==WOOD else 7 if c==RESEARCH else 1])
  if c==SHAMAN:
   self.emit('choose_dialog',player=p,value=2);self.emit('choose_target','type_witness',player=p);self.emit('choose_dialog',player=p,value=0)
   if prefix:self.emit('choose_dialog',player=p,value=0)
  else:
   self.emit('choose_card_name',player=0,value=self.rows[self.chosen]['csvid'])
   if prefix:
    if c in (WOOD,RESEARCH):self.done(p)
    else:self.emit('choose_dialog',player=p,value=0)
  self.resolve()
  if c==MISE:
   if prefix and self.cards[prefix[0]][0]==self.chosen:
    refs=list(self.zones[lp]['library'][:3]);assert len(refs)==3
    for r in refs:self.move(r,'hand')
    if self.mode=='draw_not_put':self.life[p]-=3
  else:
   for r in prefix:
    matches=('Creature' in self.oracle[self.cards[r][0]]['type_line'] and 'Wurm' in self.oracle[self.cards[r][0]]['type_line']) if c==SHAMAN else self.cards[r][0]==self.chosen
    self.move(r,'hand' if matches else 'exile' if c==RESEARCH else 'graveyard')
  if c in (RESEARCH,MISE):self.move('source','graveyard')
  self.receipt()
 def perform(self):
  if self.is_control():return super().perform()
  if not self.cast_full():return
  if self.cid in (PETRA,WOOD,SHAMAN):
   if self.mode!='sick':self.mature_full()
   if self.mode=='tapped':self.tap_full()
   if not self.activate_full():return
  self.response_full();self.selection_full()
  if self.mode=='repeat_after_untap':self.mature_full();self.activate_full();self.selection_full()
def expand(name,csvid,d,s,selected,rows,oracle):
 out=_ControlExpand(name,csvid,d,s,selected,rows,oracle)
 for case,v in zip(out,selected):
  mode,p=v.rsplit('_',1)
  if (csvid,mode,int(p)) not in _CONTROL_KEYS:case['_recipe']['untested_components']=FULL_GAPS[csvid]
 return out
