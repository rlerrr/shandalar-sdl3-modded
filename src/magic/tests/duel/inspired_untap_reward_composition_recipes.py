"""Whole pinned Inspired creatures, driven by actual paid tap/untap actions."""
from collections import Counter
from functools import lru_cache
from pathlib import Path
import copy,json
from combat_trigger_rider_composition_recipes import Board as Ledger
from recipes import cost_from_oracle

FAMILY='inspired_untap_reward_composition'
PREFIX='InspiredUntapRewardCompositionRecipe'
PROFILE=Path(__file__).with_name('data')/(FAMILY+'_wave9_profiles.json')
ARBITER,THIEF,DISCIPLE,SPIRIT,MACAR,SEER,TROMPER,SPHINX=13661,13865,13876,13712,13919,13776,13783,13810
HYPNOTIST,BUTCHER,GUIDE,WARCHANTER=13686,13744,13774,13829
HAND,FIELD,LIBRARY,GRAVE,EXILE=range(5)
GONE=-1
ZONES=('hand','battlefield','library','graveyard','exile');ZERO=(0,)*6
MODES={
 ARBITER:('creature','artifact','land','instant','enchantment','empty','decline','enchantment_removal','flying_ground','flying_reach','next_untap','replay','short_mana','countered'),
 THIEF:('exchange','artifact_exchange','artifact_land','decline','mismatch','persistence','owner_return','next_untap','replay','short_mana','countered'),
 DISCIPLE:('same_mv','noncreature_match','land_mv_zero','decline','land_only','fail_to_find','ready_untap','other_untap','replay','short_mana','countered'),
 SPIRIT:('copy_own','copy_enemy','decline','unfunded','source_departed','enchantment_removal','haste','end_next','replay','short_mana','countered'),
 MACAR:('enemy','own','self','decline','gold_blue','gold_black','gold_green','gold_red','gold_white','next_untap','replay','short_mana','countered'),
 SEER:('mv_zero','mv_two','mv_six','empty','ready_untap','other_untap','repeat','next_untap','reentry','replay','short_mana','countered'),
 TROMPER:('untap','repeat','cleanup','reentry','ready_untap','other_untap','next_untap','replay','short_mana','countered'),
 SPHINX:('untap','repeat','flying_ground','flying_reach','ready_untap','other_untap','next_untap','replay','short_mana','countered')}
MODES.update({
 HYPNOTIST:('untap','repeat','cleanup','ready_untap','other_untap','no_enemy','next_untap','reentry','replay','short_mana','countered'),
 BUTCHER:('untap','repeat','cleanup','combat_pump','reentry','ready_untap','other_untap','next_untap','replay','short_mana','countered'),
 GUIDE:('untap','repeat','cleanup','ready_untap','other_untap','next_untap','reentry','replay','short_mana','countered'),
 WARCHANTER:('own_source','own_ally','different_color','same_color','artifact_blocker','expiry','repeat','next_untap','replay','short_mana','countered')})
DEFAULT={ARBITER:'creature',THIEF:'exchange',DISCIPLE:'same_mv',SPIRIT:'copy_enemy',MACAR:'enemy',SEER:'mv_two',TROMPER:'untap',SPHINX:'untap'}
DEFAULT.update({HYPNOTIST:'untap',BUTCHER:'untap',GUIDE:'untap',WARCHANTER:'own_ally'})
WITNESSES={'Twiddle','Unsummon','Disenchant','Counterspell','Grizzly Bears','Hill Giant','Darksteel Relic','Darksteel Citadel',
 'Seal of Cleansing','Forest','Island','Mountain','Memnite','Walking Corpse','Craw Wurm','Giant Spider','Ornithopter','Fog','Dark Ritual','Shock','Silence'}
WITNESSES.update({'Scaled Wurm','Phyrexian Walker'})
GOLD=dict(name='Gold',artifact=1,color=0,token=1)
GAPS={c:[
 'Whole pinned normal physical card; actual paid source and real tapped-to-untapped transitions. No counter/state/phase/history setters or direct callbacks. Both seats, no claim about multiplayer.',
 'Native Inspired executes in EVENT_UNTAP_CARD. Exact automatic-trigger stack category, counterability, response priority, ordering of simultaneous untaps and intervening target-loss windows are unobserved; preserve the original timing drafts separately.',
 'Only actual offered selectors and fees prove elective actions. No AI no-action, unused choice, wrong actor or implementation-category baseline. Two-pool empty real turn/untap boundaries; terminal exits inside untap are held, not result-value expectations.'
 ] for c in MODES}
GAPS[ARBITER]+=['Manifestation counter1 has no direct typed getter; original direct-count draft is held. Real paid Disenchant observes enchantment addition while typed entry and creature stats/land mana retain original type. No other counter is a proxy. Reveal-only informational visibility is not claimed independently.']
GAPS[THIEF]+=['Two actual offered permanent targets and actual control/owner-return receipts. First own land forbidden and second opposing artifact land legal are distinct printed predicates; illegal native target launches and unsupported independent BF offer masks are not used.']
GAPS[DISCIPLE]+=['Discard nonland but search any exact-MV card; accepted fail-to-find shuffles, whole discard decline does not. Search order after shuffle is not assumed. No guessed AI discard identity.']
GAPS[SPIRIT]+=['Runtime copied creature only; no setup tokens or fabricated token Oracle. Haste is actual fresh combat; enchantment is actual paid removal; actual next end boundary exiles independently of source survival. Direct self-exclusion and exact inside-end-step priority lack independent trigger-target admission probes.']
GAPS[MACAR]+=['Gold is actual registry identity plus whole primary Create clause, never a fabricated token Oracle. All five real colors, sacrifice without a tap cost and real spending. Source self-exile is lawful and remains an actual outcome expectation, not an LKI assumption.']
GAPS[SEER]+=['Reveal and put into hand is not a draw. Top MV/life/physical identity are checked; direct reveal visibility and anti-draw replacement interactions are unobserved. Empty library no-op is covered; terminal lethal loss in untap remains held.']
GAPS[SPHINX]+=['True draw and Flying block contrasts. Empty-library terminal draw inside untap remains an unexecuted original observer hold, not a harness known.']

GAPS[HYPNOTIST]+=['Actual opposing7/6 becomes4/6 then1/6 across two untaps and restores7/6 at cleanup; true typed no-opposing-creature control queues no nonexistent target. Own-target rejection is not inferred from an unavailable independent trigger-target probe.']
GAPS[BUTCHER]+=['Actual source2/3 becomes4/3 or6/3 until cleanup, then restores2/3; permanent counters are not substituted for temporary stats. Real aged source combat proves the temporary power.']
GAPS[GUIDE]+=['Mandatory gain2 life on each actual own source untap. Exact22/24 life persists through cleanup and real turn boundaries; no elective-action inference.']
GAPS[WARCHANTER]+=['Actual mandatory own-creature target gains intimidate; real different-color rejection, same-color acceptance and colorless artifact-creature acceptance, with real combat damage/deaths. Expiry is tested after actual cleanup and real later own turn. Direct illegal opposing trigger-target probes and simultaneous-trigger ordering remain unobserved.']

def exact(a,b):return json.dumps(a,sort_keys=True,ensure_ascii=False)==json.dumps(b,sort_keys=True,ensure_ascii=False)
def label(c,m,p):return f'{PREFIX}_{c}_{m}_{p}'
@lru_cache(maxsize=1)
def profiles():return json.loads(PROFILE.read_bytes())
def classify(r,c):
    pin=profiles()['sources'].get(r.get('name'))
    if not pin or c not in MODES or pin['registry']['csvid']!=c or not exact(pin['oracle'],r) or r.get('layout')!='normal' or r.get('card_faces'):
        raise ValueError('whole pinned normal Inspired primary required')
    return dict(csvid=c,mana_cost=r['mana_cost'],printed_type=r['type_line'],mechanism='actual_untap_reward')
def variants(s):return [f'{m}_{p}' for m in MODES[s['csvid']] for p in (0,1)]
def spec(d,r):
    pin=profiles()['sources'].get(r.get('name'));s=classify(r,pin['registry']['csvid']) if pin else None
    if not s or d.get('family')!=FAMILY or type(d.get('version')) is not int or d['version']!=2 or not exact(d.get('params'),s) or d.get('oracle_text')!=r['oracle_text']:
        raise ValueError('exact whole-card declaration required')
    v=d.get('variants')
    if type(v) is not list or not v or len(v)!=len(set(v)) or set(v)-set(variants(s)):raise ValueError('distinct supported variants required')
    return dict(s,family=FAMILY)
def validate_witnesses(oracle,rows):
    p=profiles()
    if set(p)!={'sources','witnesses','native_tokens'} or set(p['witnesses'])!=WITNESSES or {x['registry']['csvid'] for x in p['sources'].values()}!=set(MODES):
        raise ValueError('exact Inspired pilot scope required')
    for group in ('sources','witnesses'):
        for n,pin in p[group].items():
            if not exact(pin['oracle'],oracle.get(n)) or not exact(pin['registry'],rows.get(n)):raise ValueError('changed whole pin: '+n)
            if group=='sources':classify(oracle[n],rows[n]['csvid'])
    gold=p['native_tokens'].get('Gold',{})
    if set(p['native_tokens'])!={'Gold'} or not exact(gold.get('registry'),rows['Gold']) or gold.get('derived_expectations')!=GOLD or not exact(gold.get('producer_oracle'),oracle['King Macar, the Gold-Cursed']):
        raise ValueError('native Gold identity/whole actual producer required')

class Board(Ledger):
    def build(self):
        c,p,q=self.id,self.owner,self.foe;self.scene=DEFAULT[c] if self.mode=='replay' else self.mode;m=self.scene
        self.level=0;self.shuffles=[0,0];self.copies=[];self.deck=[];self.ended=False
        if c==WARCHANTER:self.intimidate=False
        self.add('ally','Grizzly Bears',p);self.add('enemy','Giant Spider' if m=='flying_reach' else 'Hill Giant',q)
        if c==HYPNOTIST:self.rename('enemy','Darksteel Relic' if m=='no_enemy' else 'Scaled Wurm')
        if c==WARCHANTER and m in ('same_color','artifact_blocker'):self.rename('enemy','Grizzly Bears' if m=='same_color' else 'Phyrexian Walker')
        if c==THIEF and m in ('artifact_exchange','artifact_land','mismatch'):
            self.rename('ally','Darksteel Relic')
            self.rename('enemy','Darksteel Citadel' if m=='artifact_land' else 'Darksteel Relic' if m=='artifact_exchange' else 'Hill Giant')
        if m=='countered':self.add('counter','Counterspell',q,HAND)
        else:
            self.add('tap0','Twiddle',p,HAND);self.add('untap0','Twiddle',p,HAND)
            if m=='repeat' or m=='reentry':self.add('tap1','Twiddle',p,HAND);self.add('untap1','Twiddle',p,HAND)
        if m in ('reentry','source_departed'):self.add('return_source','Unsummon',p,HAND)
        if c==THIEF and m=='owner_return':
            self.add('return_ally','Unsummon',p,HAND);self.add('return_enemy','Unsummon',p,HAND)
        if m=='enchantment_removal':self.add('remove_enchantment','Disenchant',p,HAND)
        if c==SPIRIT and m=='copy_own':self.add('return_original','Unsummon',p,HAND)
        if c==DISCIPLE:
            if m!='land_only':self.add('discard','Memnite' if m=='land_mv_zero' else 'Grizzly Bears',p,HAND)
            self.add('hand_land','Forest',p,HAND)
        if c==MACAR and m.startswith('gold_'):
            self.add('spend',dict(gold_blue='Unsummon',gold_black='Dark Ritual',gold_green='Fog',gold_red='Shock',gold_white='Silence')[m],p,HAND)
        names=[]
        if c==ARBITER and m!='empty':names=[dict(artifact='Darksteel Relic',land='Forest',instant='Fog',enchantment='Seal of Cleansing').get(m,'Grizzly Bears')]
        elif c==DISCIPLE:
            names=['Forest'] if m in ('land_mv_zero','fail_to_find') else ['Counterspell'] if m=='noncreature_match' else ['Walking Corpse']
            names+=['Hill Giant']
        elif c==SEER and m!='empty':names=[dict(mv_zero='Forest',mv_six='Craw Wurm').get(m,'Grizzly Bears')]*3
        elif c==SPHINX:names=['Forest','Island','Mountain']
        for i,n in enumerate(names):
            ref=f'deck{i}';self.add(ref,n,p,LIBRARY);self.deck.append(ref)
        for e in self.entities.values():
            if 'power' in e:e['damage']=0
        self.base={r:(e.get('power'),e.get('toughness')) for r,e in self.entities.items()}
    def resolve(self,response=False):
        self.emit('resolve_response' if response else 'resolve');self.emit('refresh');self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=0)
    def state(self):
        self.emit('assert_stack',value=0);self.observe_mana()
        names=sorted({n for n,p,z in self.cards.values()})
        for p in (0,1):
            self.emit('assert_life',player=p,value=self.life[p]);self.emit('assert_shuffle_count',player=p,value=self.shuffles[p])
            for z in range(5):
                counts=Counter(n for n,s,zone in self.cards.values() if s==p and zone==z)
                self.emit('assert_zone',player=p,zone=z,value=counts.total())
                for n in names:self.emit('assert_zone_multiplicity',player=p,zone=z,index=self.rows[n]['csvid'],value=counts[n])
        for r,e in self.entities.items():
            if self.cards[r][2]!=FIELD:continue
            self.at(r,'in_play',1)
            for prop,value in e.items():
                if prop in ('power','toughness','tapped','sick','damage'):self.at(r,prop,value)
        if self.id==TROMPER and self.cards['source'][2]==FIELD:self.emit('assert_counter','source',counter_kind='plus1',value=self.level)
        for r in self.copies:
            if self.cards[r][2]==FIELD:
                self.emit('assert_matching_permanents',player=self.cards[r][1],index=self.rows[self.cards[r][0]]['csvid'],prop='token',value=1)
        if 'gold' in self.cards and self.cards['gold'][2]==FIELD:
            for prop in ('token','artifact','color'):self.emit('assert_matching_permanents',player=self.owner,index=self.rows['Gold']['csvid'],prop=prop,value=GOLD[prop])
        if self.deck and self.shuffles[self.owner]==0:
            for i,r in enumerate(self.deck):self.emit('assert_zone_card',player=self.owner,zone=LIBRARY,index=i,value=self.rows[self.cards[r][0]]['csvid'])
    def start(self):
        self.emit('turn',player=self.owner,value=0);self.emit('present_ai_dialogs',value=1);self.emit('observe_search_filters',value=1)
        self.fund(0,ZERO);self.fund(1,ZERO)
        if self.scene=='short_mana':
            fee=list(cost_from_oracle(self.oracle[self.name]));fee[next(i for i,n in enumerate(fee) if n)]-=1
            self.fund(self.owner,fee);self.emit('cast','source',value=0);self.state();return False
        self.cast_start('source')
        if self.scene=='countered':
            self.emit('announce_spell','source');self.cast_start('counter',response=True);self.resolve(True);self.move('counter',GRAVE);self.move('source',GRAVE);self.state();return False
        self.resolve();self.move('source',FIELD);self.entities['source']['sick']=1;self.state();return True
    def cast_start(self,r,target=None,*,response=False,extra=ZERO,actual_pool=False):
        n,p,z=self.cards[r];assert z==HAND;fee=cost_from_oracle(self.oracle[n])
        if not actual_pool:self.fund(p,[a+b for a,b in zip(fee,extra)])
        else:assert self.pools[p]==list(fee)
        if target is not None:
            if isinstance(target,int):self.emit('choose_player',player=p,value=target)
            else:self.emit('choose_target',target,player=p)
        self.emit('cast_response' if response else 'cast',r,value=1);self.pools[p]=[a-b for a,b in zip(self.pools[p],fee)]
        self.observe_mana();self.emit('assert_stack',value=2 if response else 1)
    def spell(self,r,target=None,*,actual_pool=False):
        n,p,z=self.cards[r];self.cast_start(r,target,actual_pool=actual_pool);self.resolve();self.move(r,GRAVE)
        if n=='Unsummon':self.move(target,HAND)
        elif n=='Disenchant':
            if target in self.copies:self.cards[target][2]=GONE
            else:self.move(target,GRAVE)
        elif n=='Dark Ritual':self.pools[p][1]+=3
        elif n=='Shock':self.entities[target]['damage']+=2
    def choice(self):
        c,m,p=self.id,self.scene,self.owner
        if c==ARBITER and self.deck:
            top=self.cards[self.deck[0]][0]
            if any(t in self.oracle[top]['type_line'].split(' — ')[0].split() for t in ('Artifact','Creature','Land')):
                self.emit('choose_dialog',player=p,value=int(m=='decline'))
            elif p==0:self.emit('choose_dialog',player=p,value=0)
        elif c==THIEF:
            if m=='decline':self.emit('choose_optional_target','ally',player=p)
            else:
                self.emit('choose_target','ally',player=p)
                if m!='mismatch':self.emit('choose_target','enemy',player=p)
        elif c==DISCIPLE and m!='land_only':
            self.emit('choose_optional_zone' if m=='decline' else 'choose_zone_card',player=p,value=self.rows[self.cards['discard'][0]]['csvid'])
            if m!='decline':
                ref=self.deck[0]
                self.emit('choose_optional_zone' if m=='fail_to_find' else 'choose_zone_card',player=p,value=self.rows[self.cards[ref][0]]['csvid'])
                # new_global_tutor's current reveal guard is selector==1 for
                # TUTOR_HAND. Actor1's informational notice has a host default;
                # actor0 has no offered acknowledgment. Visibility stays a gap.
        elif c==SPIRIT and m!='unfunded':
            self.emit('choose_dialog',player=p,value=int(m=='decline'))
            if m!='decline':self.emit('choose_target','ally' if m=='copy_own' else 'enemy',player=p)
        elif c==MACAR:
            target='source' if m=='self' else 'ally' if m=='own' else 'enemy'
            self.emit('choose_optional_target' if m=='decline' else 'choose_target',target,player=p)
        elif c==SEER and self.deck and p==0:self.emit('choose_dialog',player=p,value=0)
        elif c==HYPNOTIST and m!='no_enemy':self.emit('choose_target','enemy',player=p)
        elif c==WARCHANTER:self.emit('choose_target','source' if m=='own_source' else 'ally',player=p)
    def apply(self):
        c,m,p=self.id,self.scene,self.owner
        if c==ARBITER and self.deck:
            ref=self.deck[0];n=self.cards[ref][0]
            if m!='decline' and any(t in self.oracle[n]['type_line'].split(' — ')[0].split() for t in ('Artifact','Creature','Land')):
                self.deck.pop(0);self.move(ref,FIELD)
                if n=='Grizzly Bears':self.emit('bind_permanent_copy',ref,player=p,value=self.rows[n]['csvid'],index=1)
                else:self.emit('bind_permanent',ref,player=p,value=self.rows[n]['csvid'])
                if 'sick' in self.entities[ref]:self.entities[ref]['sick']=1
        elif c==THIEF and m not in ('decline','mismatch'):
            for r in ('ally','enemy'):
                self.cards[r][1]=1-self.cards[r][1];self.entities[r].pop('sick',None)
                self.emit('bind_permanent',r,player=self.cards[r][1],value=self.rows[self.cards[r][0]]['csvid'])
        elif c==DISCIPLE and m not in ('decline','land_only'):
            self.move('discard',GRAVE);self.shuffles[p]+=1
            if m!='fail_to_find':self.move(self.deck.pop(0),HAND)
        elif c==SPIRIT and m not in ('decline','unfunded'):
            self.pools[p]=list(ZERO);original='ally' if m=='copy_own' else 'enemy';n=self.cards[original][0];r='copy'
            self.cards[r]=[n,p,FIELD];self.owners[r]=p;self.entities[r]=dict(power=int(self.oracle[n]['power']),toughness=int(self.oracle[n]['toughness']),tapped=0,damage=0)
            self.copies.append(r);self.emit('bind_permanent_copy',r,player=p,value=self.rows[n]['csvid'],index=1 if original=='ally' else 0)
            if m=='copy_own':
                # Both real copies coexist before the original is legally
                # returned. The native token matcher is CSVID-wide, so remove
                # the natural Bear through an actual paid action, never by
                # weakening token=1 or using an unsupported ref property.
                self.emit('assert_zone_multiplicity',player=p,zone=FIELD,index=self.rows[n]['csvid'],value=2)
                self.at('ally','in_play',1);self.at(r,'in_play',1)
                for prop in ('power','toughness'):self.at(r,prop,int(self.oracle[n][prop]))
                self.spell('return_original','ally');self.emit('bind_hand','ally',player=p,value=self.rows[n]['csvid']);self.at('ally','in_hand',1)
        elif c==MACAR and m!='decline':
            target='source' if m=='self' else 'ally' if m=='own' else 'enemy';self.move(target,EXILE)
            self.cards['gold']=['Gold',p,FIELD];self.owners['gold']=p;self.entities['gold']=dict(tapped=0)
            self.emit('bind_permanent','gold',player=p,value=self.rows['Gold']['csvid'])
        elif c in (SEER,SPHINX) and self.deck:
            r=self.deck.pop(0);self.move(r,HAND)
            if c==SEER:self.life[p]-=int(self.oracle[self.cards[r][0]]['cmc'])
        elif c==TROMPER:
            self.level+=1;self.entities['source']['power']+=1;self.entities['source']['toughness']+=1
        if c==HYPNOTIST and m!='no_enemy':self.entities['enemy']['power']-=3
        elif c==BUTCHER:self.entities['source']['power']+=2
        elif c==GUIDE:self.life[p]+=2
        elif c==WARCHANTER:self.intimidate=True
        if m=='decline' and c in (THIEF,MACAR):self.emit('assert_forced_target_choices',value=0)
    def twiddle(self,r,target,untap,*,reward=False):
        fee=(1,0,0,0,1,0) if reward and self.id==SPIRIT and self.scene!='unfunded' else ZERO
        self.cast_start(r,target,extra=fee);self.emit('choose_dialog',player=self.owner,value=int(untap))
        if reward:self.choice()
        self.resolve();self.move(r,GRAVE);self.entities[target]['tapped']=int(not untap)
        if reward:self.apply()
        self.state()
    def cycle(self,index=0):
        target='ally' if self.scene=='other_untap' else 'source'
        if self.scene!='ready_untap':self.twiddle(f'tap{index}',target,False)
        self.twiddle(f'untap{index}',target,True,reward=self.scene not in ('ready_untap','other_untap'))
    def clean(self):
        assert not self.ended
        self.emit('cleanup');self.emit('refresh');self.ended=True
        self.expire_followers()
        for r in self.copies:
            if self.cards[r][2]==FIELD:self.cards[r][2]=GONE
        for e in self.entities.values():
            if 'damage' in e:e['damage']=0
        self.state()
    def next_turn(self,*,reward=False):
        self.fund(0,ZERO);self.fund(1,ZERO);self.advance();self.ended=False
        self.expire_followers()
        for r in self.copies:
            if self.cards[r][2]==FIELD:self.cards[r][2]=GONE
        for e in self.entities.values():
            if 'damage' in e:e['damage']=0
        if reward:self.choice()
        self.emit('untap_step',player=self.active)
        for r,(n,p,z) in self.cards.items():
            if p==self.active and z==FIELD:self.entities[r]['tapped']=0
        if reward:self.apply()
        self.emit('turn',player=self.active,value=0);self.resolve();self.state()
    def expire_followers(self):
        if self.id==HYPNOTIST and 'power' in self.entities['enemy']:self.entities['enemy']['power']=self.base['enemy'][0]
        elif self.id==BUTCHER:self.entities['source']['power']=self.base['source'][0]
        elif self.id==WARCHANTER:self.intimidate=False
    def intimidation_combat(self):
        r='source' if self.scene=='own_source' else 'ally';enemy='enemy'
        host=self.oracle[self.cards[r][0]];blocker=self.oracle[self.cards[enemy][0]]
        shared=bool(set(host.get('colors',[])) & set(blocker.get('colors',[])))
        legal=not self.intimidate or shared or 'Artifact' in blocker['type_line'].split(' — ')[0].split()
        self.emit('begin_attackers');self.emit('attack',r,value=1);self.entities[r]['tapped']=1
        self.emit('finish_attackers');self.resolve();self.emit('begin_blockers');self.emit('block',enemy,other=r,value=int(legal))
        self.emit('advance_combat');self.resolve();self.at(r,'blocked',int(legal));self.emit('combat_damage')
        if legal:
            ap=self.entities[r]['power'];bp=self.entities[enemy]['power']
            self.entities[r]['damage']+=max(0,bp);self.entities[enemy]['damage']+=max(0,ap)
            if self.entities[r]['damage']>=self.entities[r]['toughness']:self.move(r,GRAVE)
            if self.entities[enemy]['damage']>=self.entities[enemy]['toughness']:self.move(enemy,GRAVE)
        else:self.life[self.foe]-=max(0,self.entities[r]['power'])
        self.emit('refresh');self.state();self.emit('end_combat');self.resolve();self.state()
    def mature(self):self.next_turn();self.next_turn()
    def combat(self,r,*,flying=False,reach=False):
        self.emit('begin_attackers');self.emit('attack',r,value=1);self.entities[r]['tapped']=1
        self.emit('finish_attackers');self.resolve();self.emit('begin_blockers')
        if flying:self.emit('block','enemy',other=r,value=int(reach))
        self.emit('advance_combat');self.resolve();self.at(r,'blocked',int(reach))
        self.emit('combat_damage')
        if reach:
            self.entities[r]['damage']=2;self.entities['enemy']['damage']=self.entities[r]['power']
            if self.entities[r]['damage']>=self.entities[r]['toughness']:
                self.move(r,GRAVE) if r not in self.copies else self.cards[r].__setitem__(2,GONE)
            if self.entities['enemy']['damage']>=4:self.move('enemy',GRAVE)
        else:self.life[self.foe]-=self.entities[r]['power']
        self.emit('refresh');self.state();self.emit('end_combat');self.resolve();self.state()
    def gold(self):
        p=self.owner;m=self.scene;color=dict(gold_black=1,gold_blue=2,gold_green=3,gold_red=4,gold_white=5)[m]
        self.emit('require_can_activate','gold',value=1);self.emit('choose_color',player=p,value=color);self.emit('activate','gold',value=1)
        self.cards['gold'][2]=GONE;self.pools[p][color]+=1;self.at('gold','in_play',0);self.emit('assert_stack',value=0);self.observe_mana()
        self.spell('spend','ally' if color==2 else 'source' if color==4 else None,actual_pool=True);self.state()
    def scenario(self):
        m,c=self.scene,self.id
        if c==BUTCHER and m=='combat_pump' or c==WARCHANTER and m=='own_source':self.mature()
        if m=='next_untap':
            self.twiddle('tap0','source',False);self.next_turn();self.next_turn(reward=True)
        else:self.cycle()
        if m=='repeat':self.cycle(1)
        if m=='reentry':
            self.spell('return_source','source');self.emit('bind_hand','source',player=self.owner,value=c)
            self.cast_start('source');self.resolve();self.move('source',FIELD);self.level=0
            self.entities['source'].update(power=int(self.oracle[self.name]['power']),toughness=int(self.oracle[self.name]['toughness']),tapped=0,sick=1,damage=0)
            self.state();self.cycle(1)
        if c==ARBITER and m=='enchantment_removal':self.spell('remove_enchantment','deck0');self.state()
        if c==THIEF:
            if m=='owner_return':
                self.spell('return_ally','ally');self.spell('return_enemy','enemy');self.state()
            if m=='persistence':self.clean()
        if c==SPIRIT:
            if m=='source_departed':self.spell('return_source','source');self.state()
            if m=='enchantment_removal':self.spell('remove_enchantment','copy');self.state()
            if m=='haste':self.combat('copy')
            if m=='end_next':self.next_turn()
            self.clean()
        if c==MACAR and m.startswith('gold_'):self.gold()
        if c in (ARBITER,SPHINX) and m in ('flying_ground','flying_reach'):
            self.mature();self.combat('source',flying=True,reach=m=='flying_reach')
        if c==TROMPER and m=='cleanup' or c in (HYPNOTIST,BUTCHER,GUIDE) and m in ('cleanup','repeat'):self.clean()
        if c==BUTCHER and m=='combat_pump':self.combat('source');self.clean()
        if c==WARCHANTER and m not in ('ready_untap','other_untap'):
            if m=='expiry':self.clean();self.mature()
            self.intimidation_combat()
    def run(self):
        if not self.start():return
        if self.mode=='replay':self.emit('capture');cut=len(self.steps)
        self.scenario();self.state()
        if self.mode=='replay':
            tail=copy.deepcopy(self.steps[cut:]);self.emit('record_state');self.emit('ai_roundtrip');self.emit('restore');self.steps.extend(tail);self.emit('assert_recorded_state')
        self.emit('assert_unused_choices',value=0)

def expand(name,cid,d,shape,selected,rows,oracle):
    spec(d,oracle[name]);validate_witnesses(oracle,rows);names={r['csvid']:n for n,r in rows.items()};result=[]
    for v in selected:
        mode,p=v.rsplit('_',1);b=Board(rows[name],mode,int(p),rows,oracle);b.run()
        setup=[dict(ref=r,name=names[i],player=p,zone=ZONES[z]) for r,p,z,i,f in b.setup]
        assert all(f==0 for r,p,z,i,f in b.setup)
        result.append(dict(name=label(cid,mode,p),card=name,fixture='empty_main',seed=915,setup=setup,steps=b.steps,
            _recipe=dict(family=FAMILY,version=2,variant=v,params=d['params'],oracle_text=d['oracle_text'],untested_components=GAPS[cid])))
    return result
