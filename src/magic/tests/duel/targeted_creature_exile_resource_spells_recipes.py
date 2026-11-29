"""Paid exile/resource controls, including a provisional real Manifest legacy."""
from pathlib import Path
from functools import lru_cache
from collections import Counter
import json
from library_search_recipes import wave6_exact as exact
from mass_owner_hand_return_recipes import Board as Ledger,price
FAMILY='targeted_creature_exile_resource_spells';PREFIX='TargetedCreatureExileResourceSpellsRecipe'
PROFILE=Path(__file__).parent/'data/targeted_creature_exile_resource_spells_wave9_profiles.json'
KINDS={1559:'controller_basic',13722:'Gold',12859:'populate',14609:'manifest',18501:'loyalty'}
CONTROLS={1559:('search_0','search_1'),13722:('gold_mana_0',),12859:('populate_0',),14609:('manifest_1',),18501:('loyalty_0',)}
WITNESSES={'Grizzly Bears','Hill Giant','Forest','Tropical Island','Plains','Mountain','Island','Raise the Alarm','Soldier','Gold','Elvish Mystic','Jace Beleren'}
STATIC={'Grizzly Bears','Hill Giant'}
GAPS=['Only six positive controls for five sources. Path includes both source actors and actual Human/AI controller chooser branches. Full matrix awaits actual root calibration.','Every successful Sorcery/permanent cast uses legal own main and exact real fees. Physical owner exile, victim-controller search/Manifest and caster Gold/populate/loyalty are distinct. No history/type/counter/callback setters or seeded source-result tokens.','Gold and Soldier characteristics come from whole producer Oracle and actual native identity. Gold sacrifice is a mana ability with no tap symbol; actual generated G is spent without funding between activation and spell. Tokens cease instead of remaining in grave.','Manifest actual902 binding is provisional until root capture: exactly one real source-created activated effect under the controller in this clean fixture. Missing/ambiguous effect is an explicit capability issue, not a rule known, and no effect is fabricated. Preserve old Temur non-Morph hold evidence; this existing hook may supersede only this narrow clean-board case.','Original Manifest turn-up intent uses printed3R of Hill Giant and actual legacy activation, not ordinary Morph. Immediate stack-category/timing around its native activation transport is unobserved; settled identity/PT/type and cost are measured after normal resolve.','Populate and own-walker choice are printed untargeted choices; only ordinary legal selections are scripted. Exotic shroud or unoffered AI preferences stay held. No unused-choice, unsupported observer or AI-policy knowns.']
@lru_cache(None)
def profiles():return json.loads(PROFILE.read_bytes())
def classify(o,cid=None):
 pin=profiles()['sources'].get(o.get('name'))
 if not pin or not exact(pin['oracle'],o) or o.get('layout')!='normal':raise ValueError('whole pinned normal source required')
 c=pin['registry']['csvid']
 if c not in KINDS or cid not in (None,c):raise ValueError('source identity mismatch')
 return dict(schema=1,csvid=c,kind=KINDS[c],printed_cost=o['mana_cost'],normal_mana=price(o),clauses=[o['oracle_text']])
def variants(p):return list(CONTROLS[p['csvid']])
def spec(d,o):
 p=classify(o)
 if d.get('family')!=FAMILY or type(d.get('version')) is not int or d['version']!=2 or not exact(d.get('params'),p) or d.get('oracle_text')!=o['oracle_text']:raise ValueError('whole exact exile/resource declaration required')
 return dict(p,family=FAMILY)
def validate_witnesses(o,rows):
 data=profiles()
 if set(data)!={'sources','witnesses','runtime'} or set(data['witnesses'])!=WITNESSES:raise ValueError('complete source/witness/runtime pins required')
 for group in ('sources','witnesses'):
  for n,pin in data[group].items():
   r=rows.get(n,{})
   if not exact(pin['oracle'],o.get(n)) or not exact(pin['registry'],r) or r.get('kind')!='card' or r.get('handler') in (None,'NULL','0') or r.get('handler')=='card_dummy' and n not in STATIC:raise ValueError('implemented source/witness changed: '+n)
   if o[n].get('layout')!=('token' if n in ('Gold','Soldier','Clue') else 'normal'):raise ValueError('normal/token witness layout changed')
   if group=='sources':classify(o[n])
 rt=data['runtime']
 if set(rt)!={'face_down','manifest_activation'} or not exact(rt['face_down'],rows['Face-Down Creature']) or not exact(rt['manifest_activation'],rows['static host effect']) or rt['manifest_activation']['csvid']!=902 or rt['manifest_activation']['handler']!='manalinkeh_legacy_effect_activated':raise ValueError('actual Manifest effect identities changed')
class Board(Ledger):
 def build(self):
  p,q,k=self.owner,self.foe,self.p['kind'];self.add('Grizzly Bears','victim',q)
  if k=='Gold':self.add('Elvish Mystic','spend',p,'hand')
  if k=='populate':self.add('Raise the Alarm','producer',p,'hand')
  if k=='loyalty':self.add('Jace Beleren','walker',p,'hand');self.cards['walker']['loyalty']=3
  for pl in (0,1):
   names=('Forest','Tropical Island','Grizzly Bears') if k=='controller_basic' and pl==q else ('Hill Giant','Forest','Island') if k=='manifest' and pl==q else ('Plains','Mountain','Island')
   for i,n in enumerate(names):self.add(n,'find_land' if k=='controller_basic' and pl==q and i==0 else 'manifested' if k=='manifest' and pl==q and i==0 else 'library'+str(pl)+'_'+str(i),pl,'library')
  self.seen={(self.zone_player(c),c['zone'],self.identity(c)) for c in self.cards.values()}
 def identity(self,c):return profiles()['runtime']['face_down']['csvid'] if c.get('face_down') else self.rows[c['name']]['csvid']
 def source_price(self):return list(self.p['normal_mana'])
 def real_token(self,name,count,**descriptor):
  p=self.owner;start=sum(c['zone']=='battlefield' and c['player']==p and c['name']==name for c in self.cards.values())
  for i in range(start,start+count):
   ref=name.lower()+str(i);self.cards[ref]=dict(name=name,player=p,owner=p,zone='battlefield',tapped=False,damage=0,counters=0,boost=0,attached=None,token=True,power=descriptor.get('power',0),toughness=descriptor.get('toughness',0),printed_types=descriptor['types'],color_mask=descriptor['color']);self.emit('bind_permanent_copy',ref=ref,player=p,index=i,value=self.rows[name]['csvid'])
 def prepare(self):
  if self.p['kind']=='populate':self.play('producer');self.real_token('Soldier',2,types=['Creature'],power=1,toughness=1,color=32)
  if self.p['kind']=='loyalty':self.play('walker',destination='battlefield');self.emit('assert_counter',ref='walker',counter_kind='loyalty',value=3)
 def source_cast(self):
  p=self.owner;self.fund(p,self.source_price());self.emit('choose_target',player=p,ref='victim');self.emit('cast',ref='source',value=1);self.emit('assert_choices_consumed');self.emit('require_card',ref='source',property='in_hand',value=0);self.cards['source']['zone']='stack';self.stack=1;self.pools[p]=[0]*6;self.emit('assert_stack',value=1);self.money()
 def apply_source(self):
  p,q,k=self.owner,self.foe,self.p['kind'];self.emit('announce_spell',ref='source')
  if k=='controller_basic':
   self.emit('observe_search_filters',value=1)
   if q==0:self.emit('choose_dialog',player=q,value=0)
   self.emit('choose_zone_card',player=q,value=self.rows['Forest']['csvid'])
  if k=='populate':self.emit('choose_target',player=p,ref='soldier0')
  if k=='loyalty':self.emit('choose_target',player=p,ref='walker')
  self.settle();self.finish('source');self.cards['victim'].update(zone='exile',tapped=False,damage=0)
  if k=='controller_basic':
   self.cards['find_land'].update(zone='battlefield',tapped=True);self.shuffled[q]+=1;self.unordered.add(q);self.emit('bind_permanent_copy',ref='find_land',player=q,index=0,value=self.rows['Forest']['csvid']);self.emit('assert_offered_legal_card',index=self.rows['Forest']['csvid'],value=1);self.emit('assert_offered_legal_card',index=self.rows['Tropical Island']['csvid'],value=0)
  elif k=='Gold':self.real_token('Gold',1,types=['Artifact'],color=0)
  elif k=='populate':self.real_token('Soldier',1,types=['Creature'],power=1,toughness=1,color=32)
  elif k=='loyalty':self.cards['walker']['loyalty']+=2
  elif k=='manifest':
   self.cards['manifested'].update(zone='battlefield',power=2,toughness=2,printed_types=['Creature'],face_down=True);self.emit('bind_permanent_copy',ref='manifested',player=q,index=0,value=profiles()['runtime']['face_down']['csvid']);self.emit('require_card',ref='manifested',property='in_play',value=1)
  self.receipts()
 def after(self):
  p,q,k=self.owner,self.foe,self.p['kind']
  if k=='Gold':
   self.emit('require_can_activate',ref='gold0',value=1);self.emit('choose_color',player=p,value=3);self.emit('activate',ref='gold0',value=1);self.cards['gold0']['zone']='gone';self.pools[p][3]+=1;self.emit('assert_choices_consumed');self.emit('assert_stack',value=0);self.money();self.emit('cast',ref='spend',value=1);self.cards['spend']['zone']='stack';self.stack=1;self.pools[p][3]-=1;self.emit('assert_choices_consumed');self.emit('assert_stack',value=1);self.money();self.emit('announce_spell',ref='spend');self.settle();self.finish('spend','battlefield');self.receipts()
  if k=='manifest':
   self.emit('turn',player=q,value=0);self.emit('bind_internal_effect',ref='manifest_activation',player=q,value=902);self.fund(q,price(self.o['Hill Giant']));self.emit('require_can_activate',ref='manifest_activation',value=1);self.emit('activate',ref='manifest_activation',value=1);self.emit('assert_choices_consumed');self.pools[q]=[0]*6;self.settle();self.cards['manifested'].update(power=3,toughness=3,face_down=False);self.cards['manifested'].pop('printed_types');self.emit('require_card',ref='manifested',property='csvid',value=self.rows['Hill Giant']['csvid']);self.receipts()
 def receipts(self):
  self.emit('assert_choices_consumed');self.emit('assert_stack',value=self.stack);self.money();counts=Counter((self.zone_player(c),c['zone'],self.identity(c)) for c in self.cards.values() if c['zone'] not in ('stack','gone'));self.seen|=set(counts)
  for pl in (0,1):
   self.emit('assert_life',player=pl,value=self.life[pl]);self.emit('assert_shuffle_count',player=pl,value=self.shuffled[pl])
   for z in ('hand','battlefield','graveyard','exile','library'):self.emit('assert_zone',player=pl,zone=z,value=sum(n for(who,zone,_),n in counts.items() if who==pl and zone==z))
   if pl not in self.unordered:
    for i,c in enumerate(c for c in self.cards.values() if c['owner']==pl and c['zone']=='library'):self.emit('assert_zone_card',player=pl,zone='library',index=i,value=self.rows[c['name']]['csvid'])
  for pl,z,cid in sorted(self.seen):self.emit('assert_zone_multiplicity',player=pl,zone=z,index=cid,value=counts[pl,z,cid])
  for ref,c in self.cards.items():
   if c['zone']!='battlefield':continue
   self.emit('assert_card',ref=ref,property='tapped',value=int(c['tapped']))
   if self.typ(c,'Creature'):
    for prop in ('power','toughness'):self.emit('assert_card',ref=ref,property=prop,value=self.stats(c,prop))
    self.emit('assert_card',ref=ref,property='damage',value=c['damage'])
   if c.get('loyalty') is not None:self.emit('assert_counter',ref=ref,counter_kind='loyalty',value=c['loyalty'])
   if c.get('token'):
    for prop,value in (('token',1),('artifact',int(self.typ(c,'Artifact'))),('color',c['color_mask'])):self.emit('assert_matching_permanents',player=c['player'],index=self.identity(c),property=prop,value=value)
   if c.get('face_down'):self.emit('assert_card',ref=ref,property='color',value=0)
def one_case(name,cid,d,p,v,rows,o):
 if v not in variants(p):raise ValueError('controls only until root calibration')
 b=Board(name,p,v.rsplit('_',1)[0],int(v[-1]),rows,o);b.emit('turn',player=b.owner,value=0);b.fund(0,[0]*6);b.fund(1,[0]*6);b.prepare();b.receipts();b.source_cast();b.apply_source();b.after()
 return dict(name=f'{PREFIX}_{cid}_{v}',card=name,fixture='empty_main',seed=123,setup=b.setup,steps=b.steps,_recipe=dict(family=FAMILY,version=2,variant=v,params=d['params'],oracle_text=d['oracle_text'],covered_clauses=p['clauses'],untested_components=GAPS))
def expand(name,cid,d,p,selected,rows,o):
 if cid!=p['csvid'] or not selected or len(set(selected))!=len(selected) or set(selected)-set(variants(p)):raise ValueError('distinct declared controls required')
 validate_witnesses(o,rows);return [one_case(name,cid,d,p,v,rows,o) for v in selected]

pilot_case=one_case
WITNESSES|={'Counterspell','Boomerang','Heroic Intervention','Darksteel Myr','Sol Ring','Twiddle','Unsummon','Dark Ritual','Shock','Silence','Thraben Inspector','Clue','Murder','Chandra, Pyromaster'}
COMMON=('unfunded_0','wrong_color_1','countered_0','target_removed_0','target_hexproof_0','replay_0','own_target_0','foreign_0','indestructible_0','invalid_type_0')
EXTRA={1559:('decline_1','fail_find_1','no_basic_1','empty_library_1'),13722:('gold_black_0','gold_blue_0','gold_red_0','gold_white_0','gold_tapped_0'),12859:('no_tokens_0','foe_tokens_0','noncreature_token_0','fresh_token_0','token_combat_0'),14609:('noncreature_top_1','unaffordable_flip_1','empty_library_0','manifest_bounce_1','manifest_death_1','offturn_flip_1','cleanup_1'),18501:('no_walker_0','foe_walker_0','two_walkers_0')}
MATRIX_GAPS=['All six actual controls preserve literal BODY/FULL. Actual unique source-created902 plus printed Hill Giant3R turn-up is Native-qualified only for this clean one-effect fixture; old Temur hold/ambiguous and multi-effect boards remain held.','Manifest noncreature cannot turn up, unaffordable creature keeps face-down identity, and actual offturn turn-up uses the same real effect without a new callback. Pending-spell special-action response priority/stack category remains an unexecuted transport boundary.','Path whole-search decline is human0 only. Real optional-zone Cancel is used only inside an accepted search, with no invented AI decline. Accepted hidden-zone search may fail to find, still shuffling; empty library does not change printed search instructions.','Settle and populate have printed untargeted choices but native target pickers. Ordinary legal choices, no eligible object and opposing-only negatives are selected; shrouded exotic choices remain unexecuted originals rather than forced illegal input.','Real Gold all-color mana is spent with no intervening pool setter; tapped Gold can sacrifice because no tap symbol. Live token metadata comes from actual producer, not seeded effects. Tokens cease on sacrifice/death.','Response wrappers fully drain parent and response. No unoffered rider hints are queued for Counterspell/sole-target-invalid scenes. No AI preferences, unused-choice knowns, dead-counter sentinels, terminal result or synthetic state/callback/history.']
def variants(p):
 c=p['csvid'];mirror='search_1' if c==1559 else 'manifest_0' if c==14609 else CONTROLS[c][0].rsplit('_',1)[0]+'_1'
 return list(CONTROLS[c])+([] if mirror in CONTROLS[c] else [mirror])+list(COMMON)+list(EXTRA[c])
class MatrixBoard(Board):
 def add_token(self,name,number,seat,*,power=0,toughness=0,color=0,types=None):
  start=sum(c['zone']=='battlefield' and c['player']==seat and c['name']==name for c in self.cards.values())
  for i in range(start,start+number):
   ref=name.lower()+str(i);self.cards[ref]=dict(name=name,player=seat,owner=seat,zone='battlefield',tapped=False,damage=0,counters=0,boost=0,attached=None,token=True,power=power,toughness=toughness,printed_types=types or ['Artifact'],color_mask=color);self.emit('bind_permanent_copy',ref=ref,player=seat,index=i,value=self.rows[name]['csvid'])
 def build(self):
  p,q,k,m=self.owner,self.foe,self.p['kind'],self.mode;self.controller=p if m=='own_target' else q;self.resolved_resource=False;self.selected_walker='other_walker' if m=='two_walkers' else 'walker'
  self.add('Sol Ring' if m=='invalid_type' else 'Darksteel Myr' if m=='indestructible' else 'Grizzly Bears','victim',self.controller,tapped=m=='invalid_type',foreign=m=='foreign')
  if k=='Gold':
   self.gold_color={'gold_black':1,'gold_blue':2,'gold_red':4,'gold_white':5}.get(m,3);self.add({1:'Dark Ritual',2:'Unsummon',3:'Elvish Mystic',4:'Shock',5:'Silence'}[self.gold_color],'spend',p,'hand')
   if m=='gold_blue':self.add('Grizzly Bears','helper',p)
   if m=='gold_tapped':self.add('Twiddle','tap_gold',p,'hand')
  if k=='populate' and m not in ('no_tokens','invalid_type'):self.add('Thraben Inspector' if m=='noncreature_token' else 'Raise the Alarm','producer',q if m=='foe_tokens' else p,'hand')
  if k=='loyalty' and m!='no_walker':
   self.add('Jace Beleren','walker',q if m=='foe_walker' else p,'hand');self.cards['walker']['loyalty']=3
   if m=='two_walkers':self.add('Chandra, Pyromaster','other_walker',p,'hand');self.cards['other_walker']['loyalty']=4
  for pl in (0,1):
   if m=='empty_library' and pl==self.controller:continue
   names=('Tropical Island' if m=='no_basic' else 'Forest','Tropical Island','Grizzly Bears') if k=='controller_basic' and pl==self.controller else ('Island' if m=='noncreature_top' else 'Hill Giant','Forest','Island') if k=='manifest' and pl==self.controller else ('Plains','Mountain','Island')
   for i,n in enumerate(names):self.add(n,'find_land' if k=='controller_basic' and pl==self.controller and i==0 else 'manifested' if k=='manifest' and pl==self.controller and i==0 else 'library'+str(pl)+'_'+str(i),pl,'library')
  if m in ('countered','target_removed','target_hexproof'):self.add({'countered':'Counterspell','target_removed':'Boomerang','target_hexproof':'Heroic Intervention'}[m],'response',q,'hand')
  if m in ('manifest_bounce','manifest_death'):self.add('Boomerang' if m=='manifest_bounce' else 'Murder','departure',self.controller,'hand')
  self.seen={(self.zone_player(c),c['zone'],self.identity(c)) for c in self.cards.values()}
 def prepare(self):
  if 'producer' in self.cards:
   actor=self.cards['producer']['player']
   if self.mode=='noncreature_token':self.play('producer',destination='battlefield');self.add_token('Clue',1,actor)
   else:self.play('producer');self.add_token('Soldier',2,actor,power=1,toughness=1,color=32,types=['Creature'])
  for ref in ('walker','other_walker'):
   if ref in self.cards:
    actor=self.cards[ref]['player'];self.emit('turn',player=actor,value=0);self.play(ref,destination='battlefield');self.emit('assert_counter',ref=ref,counter_kind='loyalty',value=self.cards[ref]['loyalty']);self.emit('turn',player=self.owner,value=0)
 def source_cast(self,allowed=True):
  p=self.owner;due=self.source_price();pool=[0]*6 if self.mode=='unfunded' else [sum(due),0,0,0,0,0] if self.mode=='wrong_color' else due;self.fund(p,pool)
  if allowed:self.emit('choose_target',player=p,ref='victim')
  self.emit('cast',ref='source',value=int(allowed));self.emit('assert_choices_consumed');self.emit('require_card',ref='source',property='in_hand',value=int(not allowed))
  if allowed:self.cards['source']['zone']='stack';self.stack=1;self.pools[p]=[0]*6
  self.emit('assert_stack',value=self.stack);self.money()
 def tokens_available(self):return any(c['zone']=='battlefield' and c['player']==self.owner and c.get('token') and self.typ(c,'Creature') for c in self.cards.values())
 def own_walker(self):return self.selected_walker in self.cards and self.cards[self.selected_walker]['zone']=='battlefield' and self.cards[self.selected_walker]['player']==self.owner
 def apply_source(self):
  p,k,m,c=self.owner,self.p['kind'],self.mode,self.controller;self.emit('announce_spell',ref='source');fizzle=m in ('countered','target_removed','target_hexproof')
  if not fizzle:
   if k=='controller_basic':
    self.emit('observe_search_filters',value=1)
    if c==0:self.emit('choose_dialog',player=c,value=int(m=='decline'))
    if m!='decline':self.emit('choose_optional_zone' if m in ('fail_find','no_basic','empty_library') else 'choose_zone_card',player=c,value=self.rows['Forest']['csvid'])
   if k=='populate' and p==0 and self.tokens_available():self.emit('choose_target',player=p,ref='soldier0')
   if k=='loyalty' and self.own_walker():self.emit('choose_target',player=p,ref=self.selected_walker)
  if fizzle:
   self.cast('response',target='victim' if m=='target_removed' else None,response=True);self.settle(response=True);self.finish('response')
   if m=='target_removed':self.cards['victim'].update(zone='hand',tapped=False,damage=0,counters=0)
  else:self.settle()
  self.finish('source')
  if not fizzle:
   self.cards['victim'].update(zone='exile',tapped=False,damage=0);self.resolved_resource=True
   if k=='controller_basic' and m!='decline':
    self.shuffled[c]+=1;self.unordered.add(c);found=m not in ('fail_find','no_basic','empty_library')
    if found:self.cards['find_land'].update(zone='battlefield',tapped=True);self.emit('bind_permanent_copy',ref='find_land',player=c,index=0,value=self.rows['Forest']['csvid'])
    if m=='empty_library':self.emit('assert_offered_count',value=0)
    else:
     if m=='no_basic':self.emit('assert_offered_count',value=3);self.emit('assert_offered_legal_card',index=self.rows['Grizzly Bears']['csvid'],value=0)
     else:self.emit('assert_offered_legal_card',index=self.rows['Forest']['csvid'],value=1)
     self.emit('assert_offered_legal_card',index=self.rows['Tropical Island']['csvid'],value=0)
   elif k=='Gold':self.add_token('Gold',1,p)
   elif k=='populate' and self.tokens_available():self.add_token('Soldier',1,p,power=1,toughness=1,color=32,types=['Creature'])
   elif k=='loyalty' and self.own_walker():self.cards[self.selected_walker]['loyalty']+=2
   elif k=='manifest' and 'manifested' in self.cards:
    self.cards['manifested'].update(zone='battlefield',power=2,toughness=2,printed_types=['Creature'],face_down=True);self.emit('bind_permanent_copy',ref='manifested',player=c,index=0,value=profiles()['runtime']['face_down']['csvid']);self.emit('require_card',ref='manifested',property='in_play',value=1)
  self.receipts()
 def after(self):
  if not self.resolved_resource:return
  p,k,m,c=self.owner,self.p['kind'],self.mode,self.controller
  if k=='Gold':
   if m=='gold_tapped':self.cast('tap_gold',target='gold0');self.emit('announce_spell',ref='tap_gold');self.emit('choose_dialog',player=p,value=0);self.settle();self.finish('tap_gold');self.cards['gold0']['tapped']=True;self.emit('assert_card',ref='gold0',property='tapped',value=1)
   color=self.gold_color;self.emit('require_can_activate',ref='gold0',value=1);self.emit('choose_color',player=p,value=color);self.emit('activate',ref='gold0',value=1);self.cards['gold0']['zone']='gone';self.pools[p][color]+=1;self.emit('assert_choices_consumed');self.emit('assert_stack',value=0);self.money()
   if color==2:self.emit('choose_target',player=p,ref='helper')
   if color==4:self.emit('choose_player',player=p,value=self.foe)
   self.emit('cast',ref='spend',value=1);self.cards['spend']['zone']='stack';self.stack=1;self.pools[p][color]-=1;self.emit('assert_choices_consumed');self.emit('assert_stack',value=1);self.money();self.emit('announce_spell',ref='spend');self.settle();self.finish('spend','battlefield' if color==3 else 'graveyard')
   if color==1:self.pools[p][1]+=3
   if color==2:self.cards['helper'].update(zone='hand',tapped=False)
   if color==4:self.life[self.foe]-=2
   self.receipts()
  if k=='manifest' and 'manifested' in self.cards:
   if m in ('manifest_bounce','manifest_death'):
    self.emit('turn',player=c,value=0);self.play('departure',target='manifested');self.cards['manifested'].update(zone='hand' if m=='manifest_bounce' else 'graveyard',power=3,toughness=3,face_down=False);self.cards['manifested'].pop('printed_types');self.receipts();return
   if m!='offturn_flip':self.emit('turn',player=c,value=0)
   self.emit('bind_internal_effect',ref='manifest_activation',player=c,value=902);denied=m in ('noncreature_top','unaffordable_flip');self.fund(c,[3,0,0,0,0,0] if m=='unaffordable_flip' else price(self.o['Hill Giant']));self.emit('can_activate',ref='manifest_activation',value=int(not denied));self.emit('activate',ref='manifest_activation',value=int(not denied));self.emit('assert_choices_consumed');self.settle()
   if not denied:self.pools[c]=[0]*6;self.cards['manifested'].update(power=3,toughness=3,face_down=False);self.cards['manifested'].pop('printed_types');self.emit('require_card',ref='manifested',property='csvid',value=self.rows['Hill Giant']['csvid'])
   self.receipts()
   if m=='cleanup':self.emit('cleanup');self.emit('refresh');self.receipts()
  if k=='populate' and m in ('fresh_token','token_combat'):
   if m=='token_combat':
    for seat in (self.foe,p):self.emit('advance_scheduled_turn',value=seat);self.emit('untap_step',player=seat)
    self.emit('turn',player=p,value=0)
   self.emit('begin_attackers');self.emit('attack',ref='soldier2',value=int(m=='token_combat'));self.emit('finish_attackers')
   if m=='token_combat':self.cards['soldier2']['tapped']=True;self.emit('begin_blockers');self.emit('advance_combat');self.emit('combat_damage');self.settle();self.emit('end_combat');self.life[self.foe]-=1
   self.receipts()
def matrix_case(name,cid,d,p,v,rows,o):
 mode,seat=v.rsplit('_',1);b=MatrixBoard(name,p,mode,int(seat),rows,o);b.emit('turn',player=b.owner,value=0);b.fund(0,[0]*6);b.fund(1,[0]*6);b.prepare();b.receipts();denied=mode in ('unfunded','wrong_color','invalid_type');b.source_cast(allowed=not denied)
 if denied:b.receipts()
 else:
  cut=len(b.steps);b.apply_source();b.after()
  if mode=='replay':
   suffix=b.steps[cut:];b.steps=b.steps[:cut]+[dict(op='capture')]+suffix+[dict(op='record_state'),dict(op='restore'),dict(op='ai_roundtrip')]+suffix+[dict(op='assert_recorded_state')]
 return dict(name=f'{PREFIX}_{cid}_{v}',card=name,fixture='empty_main',seed=123,setup=b.setup,steps=b.steps,_recipe=dict(family=FAMILY,version=2,variant=v,params=d['params'],oracle_text=d['oracle_text'],covered_clauses=p['clauses'],untested_components=GAPS+MATRIX_GAPS))
def one_case(name,cid,d,p,v,rows,o):return pilot_case(name,cid,d,p,v,rows,o) if v in CONTROLS[cid] else matrix_case(name,cid,d,p,v,rows,o)
