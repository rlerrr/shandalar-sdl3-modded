"""Whole pinned creature-damage rewards with real paid actions and episodes."""
from pathlib import Path
from functools import lru_cache
from collections import Counter
import copy,json
from inspired_untap_reward_composition_recipes import Board as PaidBoard
from recipes import cost_from_oracle

FAMILY='damage_received_reward_composition';PREFIX='DamageReceivedRewardCompositionRecipe'
PROFILE=Path(__file__).with_name('data')/(FAMILY+'_wave9_profiles.json')
POLY,SIEGE,SILVER,TRAP,HORNET,SPROUT,RITE,PRIEST=18263,18286,18288,18321,14112,8293,7110,12974
HAND,FIELD,LIBRARY,GRAVE,EXILE=range(5);GONE=-1
ZONES=('hand','battlefield','library','graveyard','exile');ZERO=(0,)*6
MODES={
 POLY:('one','two','repeat','copy_damage','growth_not_copied','source_removed','prevented','other_creature','replay','short_mana','countered'),
 SIEGE:('ping_one','combat_one','grown_two','lethal_two','repeat','prevented','other_creature','cleanup','replay','short_mana','countered'),
 SILVER:('creature','artifact','land','enchantment','indestructible','empty','own_scope','repeat','prevented','replay','short_mana','countered'),
 TRAP:('creature','own_scope','empty','source_bounce','source_dies','two_links','source_control','owner_return','token_victim','prevented','replay','short_mana','countered'),
 HORNET:('one','grown_two','repeat','flying','deathtouch','defender','prevented','cleanup','replay','short_mana','countered'),
 SPROUT:('accept','decline','repeat','growth_not_copied','source_removed','defender','copy_damage','prevented','replay','short_mana','countered'),
 RITE:('own','enemy','artifact_creature','lethal','two_episodes','source_removed','provider_absent','prevented','cleanup','replay','short_mana','countered'),
 PRIEST:('destroy_creature','destroy_artifact','destroy_enchantment','own_target','self_target','indestructible','decline','prevented','replay','short_mana','countered')}
for _cid in MODES:MODES[_cid]=MODES[_cid]+('foe_damage',)
DEFAULT={POLY:'two',SIEGE:'grown_two',SILVER:'creature',TRAP:'source_bounce',HORNET:'grown_two',SPROUT:'accept',RITE:'own',PRIEST:'destroy_creature'}
WITNESSES={'Shock','Prodigal Sorcerer','Twiddle','Giant Growth','Unsummon','Murder','Donate','Safe Passage','Counterspell',
 'Grizzly Bears','Hill Giant','Armored Cancrix',"Mons's Goblin Raiders",'Giant Spider','Darksteel Myr','Darksteel Relic',"Accorder's Shield",'Forest','Seal of Cleansing','Raise the Alarm','Disperse'}
TOKEN_SPECS={'Insect':dict(power=1,toughness=1,color=8,artifact=0,token=1),
 'Soldier':dict(power=1,toughness=1,color=32,artifact=0,token=1)}
GAPS={c:[
 'Actual paid source/damage/support actions and independently qualified damage episodes, not native packet-count guesses. No damage901 setup, counters/state/history setters, synthetic token or callback.',
 'Lethal-source LKI, independent automatic-trigger priority/order/counterability and terminal exits outside supported resolution remain original held drafts unless an actual clean dispatch is exposed. No weaker surviving substitute is claimed to cover a lethal draft.',
 'Human optional acceptance uses an actual source-trigger choice; Human decline uses the documented real priority-pass policy. AI no-action is not a chosen decline: original AI-decline drafts are held. No unused/wrong-actor/strategy baseline.',
 'Token identity is exact registry plus whole producing Oracle, no fabricated token Oracle/name string. Same-CSVID copies use real ordinals and actual paid original return before token-only matchers. Direct Dinosaur/Hydra aliases are absent and untested.'
 ] for c in MODES}
GAPS[POLY]+=['Finite later paid damage to a runtime copy proves inherited Enrage without recursive synthetic damage. Copies exclude counters, damage and temporary Giant Growth; only separately resolved damage episodes are counted.']
GAPS[SIEGE]+=['Damage precedes counters; bare2/2 really dies to2, grown survivor receives2 permanent counters. Actual ordinary combat1 damage and cleanup retain independent ledgers.']
GAPS[SILVER]+=['Opponent is the sacrifice chooser. Real Human target input or unique/homogeneous AI eligible pool; mixed AI identities and multiplayer are not claimed. Land,artifact,enchantment,creature and indestructible sacrifice are actual outcomes.']
GAPS[TRAP]+=['Source control change is not leave; linked return uses original owner and fresh object binding. Runtime token victim ceases and never returns. Source-leaves-between-damage-trigger/resolve, initial/returned ETB compounds and duplicate same-ID exile provenance remain unexecuted original drafts.']
GAPS[HORNET]+=['Defender and native Insect Flying/Deathtouch are real attack/block/damage controls, including mortal Reach blocker. No raw keyword field replaces combat. Lethal token generation remains a held LKI draft.']
GAPS[SPROUT]+=['Source/copy Defender is printed; optional direct copy has0/2 base despite temporary source growth. Native Plant alias is available; direct Hydra alias is not.']
GAPS[RITE]+=['Primary remains actual Enchantment, not Creature. Own/opponent, artifact creature, absent/departed provider and lethal recipient contrast real counter-after-damage. Exact simultaneous-source semantics are not inferred from packet count; damage-provider leave between damage and its trigger is held.']
GAPS[PRIEST]+=['Optional accepted nonland destruction and indestructible result. Own/source target legal; no forced illegal land target or unsupported independent BF legality probe. Bare1/1 lethal-trigger offer is held explicitly.']

def exact(a,b):return json.dumps(a,sort_keys=True,ensure_ascii=False)==json.dumps(b,sort_keys=True,ensure_ascii=False)
def label(c,m,p):return f'{PREFIX}_{c}_{m}_{p}'
@lru_cache(maxsize=1)
def profiles():return json.loads(PROFILE.read_bytes())
def classify(r,c):
    pin=profiles()['sources'].get(r.get('name'))
    if not pin or c not in MODES or pin['registry']['csvid']!=c or not exact(pin['oracle'],r) or r.get('layout')!='normal' or r.get('card_faces'):
        raise ValueError('whole pinned normal damage-reward primary required')
    return dict(csvid=c,mana_cost=r['mana_cost'],printed_type=r['type_line'],mechanism='actual_received_damage_reward')
def variants(s):return [f'{m}_{p}' for m in MODES[s['csvid']] for p in (0,1) if not(m=='decline' and p==1)]
def spec(d,r):
    pin=profiles()['sources'].get(r.get('name'));s=classify(r,pin['registry']['csvid']) if pin else None
    if not s or d.get('family')!=FAMILY or type(d.get('version')) is not int or d['version']!=2 or not exact(d.get('params'),s) or d.get('oracle_text')!=r['oracle_text']:raise ValueError('exact whole-card damage declaration required')
    v=d.get('variants')
    if type(v) is not list or not v or len(v)!=len(set(v)) or set(v)-set(variants(s)):raise ValueError('distinct supported variants required')
    return dict(s,family=FAMILY)
def validate_witnesses(oracle,rows):
    data=profiles()
    if set(data)!={'sources','witnesses','native_tokens','copies'} or set(data['witnesses'])!=WITNESSES or {x['registry']['csvid'] for x in data['sources'].values()}!=set(MODES):raise ValueError('exact pilot source/witness scope required')
    for group in ('sources','witnesses'):
        for n,p in data[group].items():
            if not exact(p['oracle'],oracle.get(n)) or not exact(p['registry'],rows.get(n)):raise ValueError('whole pin changed: '+n)
            if group=='sources':classify(oracle[n],rows[n]['csvid'])
    for n,producer in [('Insect','Hornet Nest'),('Soldier','Raise the Alarm')]:
        p=data['native_tokens'].get(n,{})
        if not exact(p.get('registry'),rows[n]) or not exact(p.get('producer_oracle'),oracle[producer]) or p.get('derived_expectations')!=TOKEN_SPECS[n]:raise ValueError('runtime token producer identity required')
    if set(data['native_tokens'])!=set(TOKEN_SPECS) or set(data['copies'])!={'Polyraptor','Sprouting Phytohydra'}:raise ValueError('exact native token/copy ledger required')
    for n,p in data['copies'].items():
        if not exact(p.get('registry'),rows[n]) or not exact(p.get('producer_oracle'),oracle[n]):raise ValueError('whole actual copy producer required')

class Board(PaidBoard):
    def build(self):
        c,p,q=self.id,self.owner,self.foe;self.scene=DEFAULT[c] if self.mode=='replay' else self.mode;m=self.scene
        self.created=[];self.copies=[];self.linked=[];self.deck=[];self.ended=False;self.prevented=False;self.shuffles=[0,0]
        self.add('ally','Darksteel Myr' if c==RITE and m=='artifact_creature' else 'Grizzly Bears' if c==RITE and m=='lethal' else 'Armored Cancrix',p)
        self.add('enemy',"Mons's Goblin Raiders" if c==SIEGE and m=='combat_one' else 'Giant Spider' if c==HORNET and m=='deathtouch' else 'Hill Giant',q)
        if c==SILVER:
            # Keep a unique legal opponent permanent; AI identity is not policy.
            self.setup=[s for s in self.setup if s[0]!='enemy'];del self.cards['enemy'];del self.owners['enemy'];del self.entities['enemy']
            if m not in ('empty','own_scope'):
                name=dict(artifact="Accorder's Shield",indestructible='Darksteel Relic',land='Forest',enchantment='Seal of Cleansing').get(m,'Grizzly Bears')
                self.add('fodder',name,q)
                if m=='repeat':self.add('fodder1',name,q)
            if m=='own_scope':self.add('own_fodder','Darksteel Relic',p)
        if c==TRAP:
            self.setup=[s for s in self.setup if s[0]!='enemy'];del self.cards['enemy'];del self.owners['enemy'];del self.entities['enemy']
            if m not in ('empty','token_victim'):self.add('victim0','Hill Giant',p if m in ('own_scope','owner_return') else q)
            if m=='two_links':self.add('victim1','Grizzly Bears',q)
            if m in ('source_control','owner_return'):self.add('donate','Donate',p,HAND)
            if m=='token_victim':self.add('raise','Raise the Alarm',q,HAND)
        if c==PRIEST:
            self.add('victim0','Darksteel Relic' if m=='indestructible' else 'Darksteel Myr' if m=='destroy_artifact' else 'Seal of Cleansing' if m=='destroy_enchantment' else 'Grizzly Bears',p if m=='own_target' else q)
        self.add('hit0','Shock',q if m=='foe_damage' else p,HAND)
        if m in ('repeat','two_episodes','two_links','copy_damage'):self.add('hit1','Shock',p,HAND)
        if c==SIEGE and m=='ping_one' or c in (HORNET,POLY) and m=='one':self.add('pinger','Prodigal Sorcerer',p,HAND)
        grow=(c in (HORNET,SPROUT,PRIEST) or c==SIEGE and m in ('grown_two','repeat','prevented','cleanup','foe_damage') or c==POLY and m=='growth_not_copied')
        if grow:self.add('grow','Giant Growth',p,HAND)
        if m=='copy_damage':self.add('grow_copy','Giant Growth',p,HAND)
        if m=='prevented':self.add('prevent','Safe Passage',p,HAND)
        if c in (POLY,SPROUT):self.add('return_natural','Unsummon',p,HAND)
        if m in ('source_removed','source_bounce','source_control','owner_return') or c==TRAP and m in ('two_links','token_victim'):
            self.add('return_source','Disperse' if c==RITE else 'Unsummon',p,HAND)
        if m=='source_dies':self.add('kill_source','Murder',p,HAND)
        if m=='countered':self.add('counter','Counterspell',q,HAND)
        for e in self.entities.values():
            e['boost']=0;e['counters']=0
            if 'power' in e:e['damage']=0
        self.base={r:(e.get('power'),e.get('toughness')) for r,e in self.entities.items()}
    def stats(self,r):
        e=self.entities[r];a,b=self.base[r];n=e['boost']+e['counters'];return a+n,b+n
    def state(self):
        self.emit('assert_stack',value=0);self.observe_mana();names=sorted({n for n,p,z in self.cards.values()})
        for p in (0,1):
            self.emit('assert_life',player=p,value=self.life[p])
            for z in range(5):
                counts=Counter(n for n,s,where in self.cards.values() if s==p and where==z)
                self.emit('assert_zone',player=p,zone=z,value=counts.total())
                for n in names:self.emit('assert_zone_multiplicity',player=p,zone=z,index=self.rows[n]['csvid'],value=counts[n])
        for r,e in self.entities.items():
            if self.cards[r][2]!=FIELD:continue
            if self.id==SILVER and self.foe==1 and self.scene=='repeat' and r.startswith('fodder'):continue
            self.at(r,'in_play',1)
            if 'power' in e:
                a,b=self.stats(r);self.at(r,'power',a);self.at(r,'toughness',b)
                self.emit('assert_counter',r,counter_kind='plus1',value=e['counters'])
            for prop in ('tapped','sick','damage'):
                if prop in e:self.at(r,prop,e[prop])
        for r in self.created:
            if self.cards[r][2]!=FIELD:continue
            n,p,z=self.cards[r]
            if n==self.name and self.cards['source'][2]==FIELD:continue
            for prop,value in [('token',1),('color',8 if n==self.name else TOKEN_SPECS[n]['color']),('artifact',0)]:
                self.emit('assert_matching_permanents',player=p,index=self.rows[n]['csvid'],prop=prop,value=value)
            if n in TOKEN_SPECS:self.emit('assert_matching_permanents',player=p,index=self.rows[n]['csvid'],prop='subtype_'+n,value=1)
            elif self.id==SPROUT:self.emit('assert_matching_permanents',player=p,index=self.rows[n]['csvid'],prop='subtype_Plant',value=1)
    def start(self):
        self.emit('turn',player=self.owner,value=0);self.emit('present_ai_dialogs',value=1)
        self.fund(0,ZERO);self.fund(1,ZERO)
        if self.scene=='short_mana':
            fee=list(cost_from_oracle(self.oracle[self.name]));fee[next(i for i in range(1,6) if fee[i])]-=1
            self.fund(self.owner,fee);self.emit('cast','source',value=0);self.state();return False
        if self.scene=='provider_absent':self.state();return True
        self.cast_start('source')
        if self.scene=='countered':
            self.emit('announce_spell','source');self.cast_start('counter',response=True);self.resolve(True);self.move('counter',GRAVE);self.move('source',GRAVE);self.state();return False
        self.resolve();self.move('source',FIELD)
        if 'Creature' in self.oracle[self.name]['type_line']:self.entities['source']['sick']=1
        self.state();return True
    def support(self,r,target=None):
        n,p,z=self.cards[r];self.cast_start(r,target);self.resolve();self.move(r,GRAVE)
        if n=='Giant Growth':self.entities[target]['boost']+=3
        elif n=='Safe Passage':self.prevented=True
        elif n in ('Unsummon','Disperse'):
            if target in self.created:self.cards[target][2]=GONE
            else:self.move(target,HAND)
            if target=='source':self.return_linked()
        elif n=='Murder':self.move(target,GRAVE);self.return_linked()
        self.state()
    def new_token(self,name,p,power=None,toughness=None):
        ordinal=sum(n==name and s==p and z==FIELD for n,s,z in self.cards.values());r=f'token{len(self.created)}'
        if power is None:power,toughness=TOKEN_SPECS[name]['power'],TOKEN_SPECS[name]['toughness']
        self.cards[r]=[name,p,FIELD];self.owners[r]=p;self.entities[r]=dict(power=power,toughness=toughness,tapped=0,sick=1,damage=0,boost=0,counters=0)
        self.base[r]=(power,toughness);self.created.append(r);self.emit('bind_permanent_copy',r,player=p,value=self.rows[name]['csvid'],index=ordinal);return r
    def damage(self,r,amount):
        p=self.cards[r][1]
        if self.prevented and p==self.owner:return 0
        self.entities[r]['damage']+=amount
        if self.entities[r]['damage']>=self.stats(r)[1] and self.cards[r][0] not in ('Darksteel Myr','Darksteel Relic'):
            if r in self.created:self.cards[r][2]=GONE
            else:self.move(r,GRAVE)
        return amount
    def recipient(self):
        if self.id==RITE:return 'enemy' if self.scene=='enemy' else 'ally'
        return 'ally' if self.scene=='other_creature' else 'source'
    def eligible(self,r):return self.id==RITE and self.cards[r][1]==self.owner and self.cards['source'][2]==FIELD or self.id!=RITE and (r=='source' or r in self.created and self.cards[r][0]==self.name)
    def target_for_reward(self,episode):
        if self.id==SILVER:return 'fodder1' if episode else 'fodder'
        if self.id==TRAP:return 'token0' if self.scene=='token_victim' else 'victim1' if episode and self.scene=='two_links' else 'victim0'
        if self.id==PRIEST:return 'source' if self.scene=='self_target' else 'victim0'
        return None
    def choices(self,r,episode):
        if not self.eligible(r) or self.prevented or self.scene=='decline':return
        p=self.owner
        if self.id in (SPROUT,PRIEST) and p==0:self.emit('choose_trigger_source',r,player=0)
        target=self.target_for_reward(episode)
        if self.id==SILVER:
            if target in self.cards and self.cards[target][2]==FIELD and self.foe==0:self.emit('choose_target',target,player=0)
        elif self.id==TRAP:
            if target in self.cards and self.cards[target][2]==FIELD and self.cards[target][1]==self.foe:self.emit('choose_target',target,player=p)
        elif self.id==PRIEST:self.emit('choose_target',target,player=p)
    def reward(self,r,amount,episode):
        if amount==0 or not self.eligible(r) or self.scene=='decline':return
        c,p=self.id,self.owner
        if c in (POLY,SPROUT):
            if self.cards[r][2]==FIELD:
                record=self.oracle[self.name];self.new_token(self.name,p,int(record['power']),int(record['toughness']))
        elif c in (SIEGE,RITE):
            if self.cards[r][2]==FIELD:self.entities[r]['counters']+=2 if c==SIEGE else 1
        elif c==HORNET:
            for i in range(amount):self.new_token('Insect',p)
        elif c==SILVER:
            target=self.target_for_reward(episode)
            if target in self.cards and self.cards[target][2]==FIELD:self.move(target,GRAVE)
        elif c==TRAP:
            target=self.target_for_reward(episode)
            if target in self.cards and self.cards[target][2]==FIELD and self.cards[target][1]==self.foe:
                if target in self.created:self.cards[target][2]=GONE
                else:self.move(target,EXILE);self.linked.append(target)
        elif c==PRIEST:
            target=self.target_for_reward(episode)
            if self.cards[target][0] not in ('Darksteel Relic','Darksteel Myr'):self.move(target,GRAVE)
    def hit(self,r,episode=0):
        spell=f'hit{episode}';self.cast_start(spell,r);self.choices(r,episode);self.resolve();self.move(spell,GRAVE)
        amount=self.damage(r,2);self.reward(r,amount,episode);self.state()
    def ping(self):
        self.cast_start('pinger');self.resolve();self.move('pinger',FIELD);self.entities['pinger']['sick']=1;self.mature()
        self.fund(self.owner,ZERO);self.emit('require_can_activate','pinger',value=1);self.emit('choose_target','source',player=self.owner);self.emit('activate','pinger',value=1)
        self.entities['pinger']['tapped']=1;self.emit('assert_stack',value=1);self.choices('source',0);self.resolve()
        self.reward('source',self.damage('source',1),0);self.state()
    def next_turn(self,*,reward=False):
        assert not reward;self.fund(0,ZERO);self.fund(1,ZERO);self.advance();self.ended=False;self.prevented=False
        for e in self.entities.values():
            e['boost']=0
            if 'damage' in e:e['damage']=0
        self.emit('untap_step',player=self.active)
        for r,(n,p,z) in self.cards.items():
            if p==self.active and z==FIELD:self.entities[r]['tapped']=0
        self.emit('turn',player=self.active,value=0);self.resolve();self.state()
    def clean(self):
        self.emit('cleanup');self.emit('refresh');self.ended=True;self.prevented=False
        for e in self.entities.values():
            e['boost']=0
            if 'damage' in e:e['damage']=0
        self.state()
    def return_linked(self):
        for r in self.linked:
            if self.cards[r][2]==EXILE:
                self.move(r,FIELD);self.cards[r][1]=self.owners[r];self.entities[r].update(tapped=0,sick=1,damage=0,boost=0,counters=0)
                self.emit('bind_permanent',r,player=self.owners[r],value=self.rows[self.cards[r][0]]['csvid'])
        self.linked=[]
    def donate(self,r):
        p=self.owner;self.fund(p,cost_from_oracle(self.oracle['Donate']));self.emit('choose_player',player=p,value=self.foe);self.emit('choose_target',r,player=p)
        self.emit('cast','donate',value=1);self.pools[p]=list(ZERO);self.observe_mana();self.resolve();self.move('donate',GRAVE)
        self.cards[r][1]=self.foe;self.entities[r].pop('sick',None);self.emit('bind_permanent',r,player=self.foe,value=self.rows[self.cards[r][0]]['csvid']);self.state()
    def combat(self,attacker,blocker=None,*,allowed=True,block_allowed=True,deathtouch=False):
        self.emit('begin_attackers');self.emit('attack',attacker,value=int(allowed))
        if allowed:self.entities[attacker]['tapped']=1
        self.emit('finish_attackers');self.resolve();self.emit('begin_blockers')
        if blocker:self.emit('block',blocker,other=attacker,value=int(block_allowed))
        self.emit('advance_combat');self.resolve()
        if allowed:self.at(attacker,'blocked',int(bool(blocker) and block_allowed))
        self.emit('combat_damage')
        if allowed:
            if not blocker or not block_allowed:self.life[self.foe]-=max(0,self.stats(attacker)[0])
            else:
                ap,bp=self.stats(attacker)[0],self.stats(blocker)[0]
                amount=self.damage(attacker,max(0,bp));self.damage(blocker,max(0,ap))
                if deathtouch and ap>0 and self.cards[blocker][2]==FIELD:self.move(blocker,GRAVE)
                self.reward(attacker,amount,0)
        self.emit('refresh');self.state();self.emit('end_combat');self.resolve();self.state()
    def isolate(self):
        if self.id in (POLY,SPROUT) and self.created and self.cards['source'][2]==FIELD:
            if self.ended:self.next_turn()
            self.support('return_natural','source');self.emit('bind_hand','source',player=self.owner,value=self.id);self.at('source','in_hand',1);self.state()
    def scenario(self):
        c,m=self.id,self.scene
        if c==TRAP and m=='owner_return':self.donate('victim0')
        if c==TRAP and m=='token_victim':
            self.cast_start('raise');self.resolve();self.move('raise',GRAVE)
            self.new_token('Soldier',self.foe);self.new_token('Soldier',self.foe);self.state()
        if m=='defender':self.mature();self.combat('source',allowed=False);return
        if c==SIEGE and m=='combat_one':self.mature();self.combat('source','enemy');return
        if c==SIEGE and m=='ping_one' or c in (HORNET,POLY) and m=='one':self.ping();self.isolate();return
        if 'grow' in self.cards:self.support('grow','source')
        if m=='prevented':self.support('prevent')
        if c==RITE and m=='source_removed':self.support('return_source','source')
        self.hit(self.recipient())
        if m in ('repeat','two_episodes','two_links'):self.hit(self.recipient(),1)
        if m=='copy_damage':
            copyref=self.created[0];self.support('grow_copy',copyref);self.hit(copyref,1)
        if c==TRAP:
            if m=='source_control':self.donate('source')
            if m in ('source_bounce','two_links','source_control','owner_return','token_victim'):self.support('return_source','source')
            elif m=='source_dies':self.support('kill_source','source')
        if c in (POLY,SPROUT) and m=='source_removed':self.support('return_source','source')
        if c==HORNET and m in ('flying','deathtouch'):
            self.mature();self.combat(self.created[0],'enemy',block_allowed=m=='deathtouch',deathtouch=m=='deathtouch')
        if m=='cleanup':self.clean()
        self.isolate()
    def run(self):
        if not self.start():self.emit('assert_unused_choices',value=0);return
        if self.mode=='replay':self.emit('capture');cut=len(self.steps)
        self.scenario();self.state()
        if self.mode=='replay':
            tail=copy.deepcopy(self.steps[cut:]);self.emit('record_state');self.emit('ai_roundtrip');self.emit('restore');self.steps.extend(tail);self.emit('assert_recorded_state')
        self.emit('assert_unused_choices',value=0)

RIPJAW,ANTS,HOPE,FUNGUS=17503,4586,6459,8556
FOLLOWERS={RIPJAW,ANTS,HOPE,FUNGUS}
MODES.update({
 RIPJAW:('one','two','three','repeat','other_creature','prevented','source_removed','draw_spend','cleanup','replay','short_mana','countered','foe_damage'),
 ANTS:('one','two','decline','repeat','ground_block','source_removed','prevented','cleanup','replay','short_mana','countered','foe_damage'),
 HOPE:('one','two','repeat','block','defender','other_creature','source_removed','prevented','cleanup','replay','short_mana','countered','foe_damage'),
 FUNGUS:('self','own_sliver','enemy_sliver','changeling','non_sliver','provider_absent','source_removed','two_providers','one_removed','repeat','prevented','cleanup','replay','short_mana','countered','foe_damage')})
DEFAULT.update({RIPJAW:'two',ANTS:'two',HOPE:'two',FUNGUS:'own_sliver'})
WITNESSES.update({'Metallic Sliver','Woodland Changeling','Lightning Bolt','Island','Mountain','Fog'})
for _c in FOLLOWERS:GAPS[_c]=[
 'Whole pinned normal primary with actual paid source and independently resolved damage episodes. No constructed token, damage/counter/state setter, callback or fabricated history.',
 'Independent automatic-trigger priority/order, exact lethal-source LKI acceptance and terminal empty-library exits remain original unexecuted observer drafts. No AI no-action or unused-choice knowns. Both actual seats, no multiplayer claim.',
 'Native token identity is exact registry plus whole producing Create clause; no fabricated token Oracle or name-string assertion. Printed riders use actual combat and paid actions.'
 ]
GAPS[RIPJAW]+=['Each qualified damage event draws one even if amount3; two separately resolved hits draw twice. Real top-card identities and library conservation, actual Fog hand rebinding and payment; no empty-library terminal substitute.']
GAPS[ANTS]+=['Optional human source-qualified acceptance/decline; AI requested decline remains held. Quantity is damage amount; real ground block acceptance and surviving damaged blocker prove these Insects lack Hornet Flying and Deathtouch.']
GAPS[HOPE]+=['Life gain equals actual damage, independent of damage amount versus event count. Real Defender rejection and actual one-power attacker/blocker damage; life persists and marks clear at cleanup. Lethal-source life-gain LKI is an original held draft.']
GAPS[FUNGUS]+=['Actual Sliver grants both controllers, exact real Metallic Sliver and Woodland Changeling versus non-Sliver. Two separately paid providers and one departed source distinguish independent grants. No raw hand-query assumption about shared Slivercycling proxy; counter-after-damage grant category/priority independently unobserved.']

class FollowerBoard(Board):
    def build(self):
        super().build();c,m,p,q=self.id,self.scene,self.owner,self.foe
        if c==RIPJAW:
            for i,n in enumerate(['Fog','Forest','Island','Mountain'] if m=='draw_spend' else ['Forest','Island','Mountain','Fog']):
                r=f'deck{i}';self.add(r,n,p,LIBRARY);self.deck.append(r)
            if m=='three':self.rename('hit0','Lightning Bolt')
        if c in (ANTS,HOPE) and m=='repeat':self.add('grow','Giant Growth',p,HAND)
        if m=='one':self.add('pinger','Prodigal Sorcerer',p,HAND)
        if c==HOPE and m=='block':self.rename('enemy',"Mons's Goblin Raiders")
        if c==FUNGUS:
            if m in ('own_sliver','source_removed','two_providers','one_removed','repeat','provider_absent'):self.rename('ally','Metallic Sliver')
            if m=='enemy_sliver':self.rename('enemy','Metallic Sliver')
            if m=='changeling':self.rename('ally','Woodland Changeling')
            if m not in ('non_sliver','short_mana','countered'):self.add('grow','Giant Growth',p,HAND)
            if m in ('two_providers','one_removed'):self.add('provider2',self.name,p,HAND)
            if m=='one_removed':self.add('return_source','Unsummon',p,HAND)
        for e in self.entities.values():
            e.setdefault('boost',0);e.setdefault('counters',0)
            if 'power' in e:e.setdefault('damage',0)
        self.base={r:(e.get('power'),e.get('toughness')) for r,e in self.entities.items()}
    def state(self):
        super().state()
        if self.id==RIPJAW:
            for i,r in enumerate(self.deck):self.emit('assert_zone_card',player=self.owner,zone=LIBRARY,index=i,value=self.rows[self.cards[r][0]]['csvid'])
        if self.id==FUNGUS:
            for r in ('source','provider2','ally','enemy'):
                if r in self.cards and self.cards[r][2]==FIELD and self.cards[r][0] in ('Fungus Sliver','Metallic Sliver','Woodland Changeling'):
                    self.emit('assert_matching_permanents',player=self.cards[r][1],index=self.rows[self.cards[r][0]]['csvid'],prop='subtype_Sliver',value=1)
    def recipient(self):
        if self.id==FUNGUS:
            if self.scene=='enemy_sliver':return 'enemy'
            if self.scene in ('own_sliver','changeling','non_sliver','provider_absent','source_removed','two_providers','one_removed','repeat') or self.mode=='replay':return 'ally'
        return super().recipient()
    def eligible(self,r):
        if self.id==FUNGUS:return self.cards[r][0] in ('Fungus Sliver','Metallic Sliver','Woodland Changeling') and any(n==self.name and z==FIELD for n,p,z in self.cards.values())
        return super().eligible(r)
    def choices(self,r,episode):
        if self.id==ANTS and self.eligible(r) and not self.prevented and self.scene!='decline' and self.owner==0:self.emit('choose_trigger_source',r,player=0)
    def reward(self,r,amount,episode):
        if amount<=0 or not self.eligible(r) or self.scene=='decline':return
        if self.id==RIPJAW:
            drawn=self.deck.pop(0);self.move(drawn,HAND);self.emit('bind_hand',drawn,player=self.owner,value=self.rows[self.cards[drawn][0]]['csvid']);self.at(drawn,'in_hand',1)
        elif self.id==ANTS:
            for i in range(amount):self.new_token('Insect',self.owner)
        elif self.id==HOPE:self.life[self.owner]+=amount
        elif self.id==FUNGUS and self.cards[r][2]==FIELD:
            self.entities[r]['counters']+=sum(n==self.name and z==FIELD for n,p,z in self.cards.values())
    def hit(self,r,episode=0):
        spell=f'hit{episode}';self.cast_start(spell,r);self.choices(r,episode);self.resolve();self.move(spell,GRAVE)
        amount=self.damage(r,3 if self.cards[spell][0]=='Lightning Bolt' else 2);self.reward(r,amount,episode);self.state()
    def wall_block(self):
        self.mature();self.next_turn()
        self.emit('begin_attackers');self.emit('attack','enemy',value=1);self.entities['enemy']['tapped']=1
        self.emit('finish_attackers');self.resolve();self.emit('begin_blockers');self.emit('block','source',other='enemy',value=1)
        self.emit('advance_combat');self.resolve();self.at('enemy','blocked',1);self.emit('combat_damage')
        self.reward('source',self.damage('source',1),0);self.emit('refresh');self.state()
        self.emit('end_combat');self.resolve();self.state()
    def scenario(self):
        c,m=self.id,self.scene
        if m=='one':self.ping();return
        if m=='defender':self.mature();self.combat('source',allowed=False);return
        if c==HOPE and m=='block':self.wall_block();return
        if 'provider2' in self.cards:
            self.cast_start('provider2');self.resolve();self.move('provider2',FIELD);self.entities['provider2']['sick']=1;self.state()
        if 'grow' in self.cards:self.support('grow',self.recipient())
        if m=='prevented':self.support('prevent')
        if c==FUNGUS and m in ('source_removed','one_removed'):self.support('return_source','source')
        self.hit(self.recipient())
        if m=='repeat':self.hit(self.recipient(),1)
        if m=='source_removed' and c!=FUNGUS:self.support('return_source','source')
        if c==ANTS and m=='ground_block':self.mature();self.combat(self.created[0],'enemy')
        if c==RIPJAW and m=='draw_spend':self.support('deck0')
        if m=='cleanup':self.clean()


def expand(name,cid,d,shape,selected,rows,oracle):
    spec(d,oracle[name]);validate_witnesses(oracle,rows);names={r['csvid']:n for n,r in rows.items()};out=[]
    for v in selected:
        mode,p=v.rsplit('_',1);b=(FollowerBoard if cid in FOLLOWERS else Board)(rows[name],mode,int(p),rows,oracle);b.run()
        setup=[dict(ref=r,name=names[i],player=p,zone=ZONES[z]) for r,p,z,i,f in b.setup];assert all(f==0 for r,p,z,i,f in b.setup)
        out.append(dict(name=label(cid,mode,p),card=name,fixture='empty_main',seed=917,setup=setup,steps=b.steps,
            _recipe=dict(family=FAMILY,version=2,variant=v,params=d['params'],oracle_text=d['oracle_text'],untested_components=GAPS[cid])))
    return out
