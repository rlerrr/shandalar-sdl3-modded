"""Pinned attack-exert rewards and real next-controller-untap histories."""
from pathlib import Path
from functools import lru_cache
import copy,json
from combat_keyword_trigger_composition_recipes import PilotBoard as KeywordBoard
from recipes import cost_from_oracle

FAMILY,PREFIX,SEED='exert_attack_rider_composition','ExertAttackRiderCompositionRecipe',912
PROFILE=Path(__file__).with_name('data')/'exert_attack_rider_composition_wave9_profiles.json'
CRASHER,SCAVENGER,BITTER,RHONAS,CELEBRANT,CROP,INITIATE,GUST=16833,16844,16847,16866,16869,16889,16922,16929
HAND,FIELD,LIBRARY,GRAVE,EXILE=range(5);ZONES=('hand','battlefield','library','graveyard','exile');ZERO=(0,)*6
MODES={CRASHER:('exert','decline','other_attack','fresh','target_scope','expiry','replay','short_mana'),
 INITIATE:('exert','decline','other_attack','combat','replay','short_mana'),
 GUST:('exert','decline','other_attack','ground','reach','external_untap','replay','short_mana'),
 BITTER:('exert','decline','other_attack','deathtouch','replay','short_mana'),
 CROP:('exert','decline','other_attack','mv_zero','no_legal','opponent_only','replay','short_mana'),
 SCAVENGER:('exert','decline','loot_decline','other_attack','opponent_attack','repeat','empty_decline','replay','short_mana'),
 CELEBRANT:('exert','decline','other_attack','second_no_reward','next_turn','replay','short_mana'),
 RHONAS:('exert','decline','put_decline','other_attack','noncreature_only','source_removed','replay','short_mana')}
DEFAULT={c:'exert' for c in MODES}
HUMAN_ONLY={'decline','loot_decline','put_decline','empty_decline'}
WITNESSES={'Phyrexian Walker','Grizzly Bears','Armored Cancrix','Giant Spider','Wall of Stone','Hill Giant','Darksteel Relic','Giant Growth','Twiddle','Unsummon','Forest','Island','Plains'}
GAPS={c:['Actual paid primary, normal declaration and native offered source-specific optional trigger choice. No counter/history/exert setters or manual callback injection. Exact predeclaration exert decision timing, automatic trigger stack identity and countering-trigger category are unobserved; no raw can_activate category claim. Human decline is tested; AI strategic decline is not forced. Two player-directed seats only.'] for c in MODES}
GAPS[CRASHER]+=['Target-only blocking restriction is observed by actual legal/rejected declarations and expiry, with a real own-creature target scope contrast. No trigger-only illegal-target probe is invented.']
GAPS[GUST]+=['A real paid Untap followed by a separate real paid Tap leaves the printed next-untap restriction intact. This is not represented by a tapped-state fixture.']
GAPS[CROP]+=['Returned cards are chosen through the actual offered grave selector and rebound to actual battlefield identities. No arbitrary response inside the synchronous native return selector is claimed.']
GAPS[SCAVENGER]+=['The printed positive reward for ANOTHER own creature exerting is retained as an unexecuted draft/API hold. Current primary registers only its own attack, so accepting a missing optional loot would leave an unoffered priority choice; that is never a baseline or claimed coverage. Accepting exert with empty hand is also unobserved; empty_decline performs no optional action. No clean offered-only inspection currently establishes that missing MAY intent.']
GAPS[CELEBRANT]+=['Extra combat is entered only by the actual end_combat_step result, without begin_attackers or a phase reset in the already-open extra declaration. The source is untapped by real Twiddle before the phase edge for the second-attack once-per-turn control. Internal info_slot and AI heuristics are not rules receipts.']
GAPS[RHONAS]+=['A hand creature is actually put onto the battlefield without a cast/payment for that card. Empty/invalid hand and optional inner decline have no invented target. Arbitrary response inside the synchronous selector is unobserved.']

def label(c,m,p):return f'{PREFIX}_{c}_{m}_{p}'
def exact(a,b):return json.dumps(a,sort_keys=True,ensure_ascii=False)==json.dumps(b,sort_keys=True,ensure_ascii=False)
@lru_cache(maxsize=1)
def profiles():return json.loads(PROFILE.read_bytes())
def classify(r,c):
    x=profiles()['sources'].get(r.get('name'))
    if not x or c not in MODES or x['registry']['csvid']!=c or not exact(x['oracle'],r) or r.get('layout')!='normal' or r.get('card_faces'):raise ValueError('whole pinned normal attack-exert primary required')
    return dict(csvid=c,mana_cost=r['mana_cost'],mechanism={CRASHER:'haste_exert_cannot_block',SCAVENGER:'exert_optional_discard_draw',BITTER:'exert_power_deathtouch',RHONAS:'exert_optional_hand_creature_entry',CELEBRANT:'once_per_turn_exert_extra_combat',CROP:'exert_target_grave_mv_at_most_two',INITIATE:'exert_stats_lifelink',GUST:'exert_stats_flying'}[c])
def variants(s):return [f'{m}_{p}' for m in MODES[s['csvid']] for p in (0,1) if not(m in HUMAN_ONLY and p==1)]
def spec(d,r):
    x=profiles()['sources'].get(r.get('name'));s=classify(r,x['registry']['csvid']) if x else None
    if not s or d.get('family')!=FAMILY or type(d.get('version')) is not int or d['version']!=2 or not exact(d.get('params'),s) or d.get('oracle_text')!=r['oracle_text']:raise ValueError('exact whole attack-exert declaration required')
    v=d.get('variants')
    if type(v) is not list or not v or len(v)!=len(set(v)) or set(v)-set(variants(s)):raise ValueError('distinct supported variants required')
    return dict(s,family=FAMILY)
def validate_witnesses(oracle,rows):
    p=profiles()
    if set(p)!={'sources','witnesses'} or set(p['witnesses'])!=WITNESSES or {x['registry']['csvid'] for x in p['sources'].values()}!=set(MODES):raise ValueError('exact pilot scope required')
    for group in p:
        for n,x in p[group].items():
            if not exact(x['oracle'],oracle.get(n)) or not exact(x['registry'],rows.get(n)):raise ValueError('changed pin: '+n)
            if group=='sources':classify(oracle[n],rows[n]['csvid'])

class Board(KeywordBoard):
    def build(self):
        c,p,q=self.id,self.owner,self.foe;self.scene=DEFAULT[c] if self.mode=='replay' else self.mode;m=self.scene
        self.temp={};self.protection=set();self.deathtouch=set();self.trample=set();self.first=set();self.lifelink=set();self.host=None;self.ice=0
        self.attackers=[];self.blocks={};self.pending=[];self.tokens={};self.loyalty={};self.poison=[0,0];self.sliver_grants=set();self.replacing=False
        self.exerted=set();self.locks={};self.deck=[];self.discarded=[];self.put_count=0
        self.add('ally','Phyrexian Walker',p);self.add('enemy','Armored Cancrix',q)
        if c==CRASHER:
            self.add('other_blocker','Phyrexian Walker',q)
        if c==GUST:
            if m=='reach':self.rename('enemy','Giant Spider')
            if m=='external_untap':self.add('untap','Twiddle',p,HAND);self.add('tap_again','Twiddle',p,HAND)
        if c==BITTER and m=='deathtouch':self.rename('enemy','Wall of Stone')
        if c==CROP:
            if m not in ('no_legal','opponent_only'):self.add('return_card','Phyrexian Walker' if m=='mv_zero' else 'Grizzly Bears',p,GRAVE)
            if m=='opponent_only':self.add('foreign_grave','Grizzly Bears',q,GRAVE)
            self.add('expensive','Hill Giant',p,GRAVE);self.add('not_creature','Giant Growth',p,GRAVE)
        if c==SCAVENGER:
            if m!='empty_decline':self.add('discard','Forest',p,HAND)
            for i,n in enumerate(('Island','Plains')):r=f'deck{i}';self.add(r,n,p,LIBRARY);self.deck.append(r)
        if c==RHONAS:
            if m!='noncreature_only':self.add('put','Grizzly Bears',p,HAND)
            self.add('not_creature','Darksteel Relic',p,HAND)
            if m=='source_removed':self.add('bounce','Unsummon',p,HAND)
        if c==CELEBRANT:
            self.add('tap_foe','Twiddle',p,HAND)
            if m=='second_no_reward':self.add('untap_source','Twiddle',p,HAND)
        for e in self.entities.values():
            if 'power' in e:e['damage']=0
        self.base={r:(e.get('power'),e.get('toughness')) for r,e in self.entities.items()}
    def clean_model(self):
        super().clean_model();self.lifelink=set();self.exerted=set()
    def visit(self,p):
        assert p!=self.active and not self.pending;self.advance();self.clean_model();self.emit('untap_step',player=p)
        for r,(n,who,z) in self.cards.items():
            if who==p and z==FIELD:
                self.entities[r]['tapped']=int(self.locks.get(r,0)>0)
                if self.locks.get(r,0):self.locks[r]-=1
        self.emit('turn',player=p,value=0);self.state()
    def state(self):
        super().state()
        for i,r in enumerate(self.deck):self.emit('assert_zone_card',player=self.owner,zone=LIBRARY,index=i,value=self.rows[self.cards[r][0]]['csvid'])
    def twiddle(self,r,target,untap):
        n,p,z=self.cards[r];self.fund(p,cost_from_oracle(self.oracle[n]));self.emit('choose_target',target,player=p);self.emit('cast',r,value=1);self.pools[p]=list(ZERO);self.observe_mana();self.emit('choose_dialog',player=p,value=int(untap));self.resolve();self.move(r,GRAVE);self.entities[target]['tapped']=int(not untap);self.state()
    def accepts(self):return self.scene not in ('decline','empty_decline','other_attack','opponent_attack')
    def queue_exert(self,accept=True):
        p,c,m=self.owner,self.id,self.scene
        if not accept:return
        if p==0:self.emit('choose_trigger_source','source',player=p)
        if c==CRASHER:self.emit('choose_target','ally' if m=='target_scope' else 'enemy',player=p)
        if c==CROP and 'return_card' in self.cards:self.emit('choose_zone_card',player=p,value=self.rows[self.cards['return_card'][0]]['csvid'])
        if c==SCAVENGER:
            if m=='loot_decline':self.emit('choose_zone',player=p,value=-1)
            else:
                hand=[r for r,(n,who,z) in self.cards.items() if who==p and z==HAND];assert len(hand)==1
                self.emit('choose_zone_card',player=p,value=self.rows[self.cards[hand[0]][0]]['csvid'])
        if c==RHONAS:
            if 'put' in self.cards:self.emit('choose_zone',player=p,value=-1) if m=='put_decline' else self.emit('choose_zone_card',player=p,value=self.rows[self.cards['put'][0]]['csvid'])
            else:self.emit('choose_zone',player=p,value=-1)
    def reward(self,accept):
        if not accept:return
        c,m,p=self.id,self.scene,self.owner;self.exerted.add('source');self.locks['source']=1
        if c==INITIATE:self.pump('source',1,3);self.lifelink.add('source')
        if c==GUST:self.pump('source',1,1)
        if c==BITTER:self.pump('source',1,0);self.deathtouch.add('source')
        if c==CROP and 'return_card' in self.cards:
            r='return_card';self.move(r,FIELD);self.entities[r]['sick']=1;self.emit('bind_permanent_copy',r,player=p,value=self.rows[self.cards[r][0]]['csvid'],index=1 if self.cards[r][0]=='Phyrexian Walker' else 0);self.at(r,'attacking',0)
        if c==SCAVENGER and m!='loot_decline':
            hand=[r for r,(n,who,z) in self.cards.items() if who==p and z==HAND];assert len(hand)==1;r=hand[0];self.move(r,GRAVE);self.discarded.append(r)
            r=self.deck.pop(0);self.move(r,HAND);self.emit('bind_hand',r,player=p,value=self.rows[self.cards[r][0]]['csvid'])
        if c==RHONAS and 'put' in self.cards and m!='put_decline':
            self.move('put',FIELD);self.entities['put']['sick']=1;self.put_count+=1;self.emit('bind_permanent','put',player=p,value=self.rows[self.cards['put'][0]]['csvid']);self.at('put','attacking',0)
        if c==CELEBRANT:
            for r,(n,who,z) in self.cards.items():
                if who==p and z==FIELD and r!='source' and 'power' in self.entities[r]:self.entities[r]['tapped']=0
    def attack(self,refs,*,accept=False,prepared=False):
        self.attackers=list(refs);self.blocks={}
        if not prepared:self.emit('begin_attackers')
        for r in refs:self.emit('attack',r,value=1);self.entities[r]['tapped']=1
        self.queue_exert(accept);self.emit('finish_attackers');self.resolve();self.reward(accept)
        for r in refs:self.at(r,'attacking',1)
        self.state()
    def block(self,assignments=(),rejected=()):
        self.emit('begin_blockers')
        for b,a in rejected:self.emit('block',b,other=a,value=0)
        for b,a in assignments:self.emit('block',b,other=a,value=1);self.blocks.setdefault(a,[]).append(b)
        self.emit('advance_combat');self.resolve()
        for a in self.attackers:self.at(a,'blocked',int(a in self.blocks))
        self.state()
    def damage(self,r,n,*,source=None,deathtouch=False):
        n=max(0,n)
        if isinstance(r,int):self.life[r]-=n
        elif self.cards[r][2]==FIELD:
            e=self.entities[r];e['damage']=e.get('damage',0)+n
            if e['damage']>=self.stats(r)[1] or n>0 and deathtouch:self.move(r,GRAVE)
        if source in self.lifelink:self.life[self.cards[source][1]]+=n
    def finish(self,*,extra=None,before_end=None):
        self.emit('combat_damage');hits=[]
        for a in self.attackers:
            if self.cards[a][2]!=FIELD:continue
            ap=max(0,self.stats(a)[0]);bs=[b for b in self.blocks.get(a,[]) if self.cards[b][2]==FIELD]
            if a not in self.blocks:hits.append((1-self.active,ap,a,False))
            elif bs:
                assert len(bs)==1;b=bs[0];hits.extend(((b,ap,a,a in self.deathtouch),(a,max(0,self.stats(b)[0]),b,b in self.deathtouch)))
        for r,n,s,dt in hits:self.damage(r,n,source=s,deathtouch=dt)
        self.emit('refresh');self.emit('assert_unused_choices',value=0);self.state()
        if before_end:before_end()
        if extra is None:self.emit('end_combat')
        else:self.emit('end_combat_step',value=extra)
        self.resolve();self.state()
    def untaps(self,*,midpoint=None):
        if self.cards['source'][2]!=FIELD:return
        if self.active!=self.foe:self.visit(self.foe)
        if self.scene=='external_untap':self.twiddle('tap_again','source',False)
        self.visit(self.owner)
        if midpoint:midpoint()
        self.visit(self.foe);self.visit(self.owner)
    def ordinary(self):
        c,m=self.id,self.scene
        if m!='fresh':self.mature()
        if m=='opponent_attack':self.visit(self.foe);refs=['enemy'];accept=False
        else:refs=['ally'] if m=='other_attack' else ['source'];accept=self.accepts()
        self.attack(refs,accept=accept)
        blocks=[];rejected=[]
        if c==CRASHER and accept:
            if m=='target_scope':blocks=[('enemy','source')]
            else:rejected=[('enemy','source')]
        if c==INITIATE and m=='combat':blocks=[('enemy','source')]
        if c==GUST and m in ('exert','ground','external_untap') and accept:rejected=[('enemy','source')]
        if c==GUST and m=='reach':blocks=[('enemy','source')]
        if c==BITTER and m=='deathtouch':blocks=[('enemy','source')]
        self.block(blocks,rejected)
        if m=='external_untap':self.twiddle('untap','source',True)
        if c==RHONAS and m=='source_removed':self.cast('bounce','source');self.move('source',HAND);self.locks.pop('source',None);self.state()
        self.finish();self.clean()
        middle=None
        if c==CRASHER and m=='expiry':
            def middle():self.attack(['ally']);self.block([('enemy','ally')]);self.finish();self.clean()
        self.untaps(midpoint=middle)
        if c==SCAVENGER and m=='repeat':
            self.attack(['source'],accept=True);self.block();self.finish();self.clean();self.untaps()
    def celebration(self):
        m=self.scene;self.mature();self.twiddle('tap_foe','enemy',False)
        def cycle(first):
            accept=self.accepts();refs=['ally'] if m=='other_attack' else ['source','ally']
            self.attack(refs,accept=accept);self.block()
            before=(lambda:self.twiddle('untap_source','source',True)) if first and m=='second_no_reward' else None
            self.finish(extra=int(accept),before_end=before)
            if accept:
                self.attack(['source','ally'] if m=='second_no_reward' else ['ally'],prepared=True);self.block();self.finish(extra=0)
            self.clean();self.untaps()
        cycle(True)
        if m=='next_turn':cycle(False)
    def run(self):
        if not self.start():return
        if self.mode=='replay':self.emit('capture');cut=len(self.steps)
        self.celebration() if self.id==CELEBRANT else self.ordinary();self.state()
        if self.mode=='replay':
            tail=copy.deepcopy(self.steps[cut:]);self.emit('record_state');self.emit('ai_roundtrip');self.emit('restore');self.steps.extend(tail);self.emit('assert_recorded_state')

def expand(name,cid,d,shape,selected,rows,oracle):
    spec(d,oracle[name]);validate_witnesses(oracle,rows);names={r['csvid']:n for n,r in rows.items()};result=[]
    for v in selected:
        mode,p=v.rsplit('_',1);b=Board(rows[name],mode,int(p),rows,oracle);b.run()
        setup=[dict(ref=r,name=names[i],player=who,zone=ZONES[z]) for r,who,z,i,f in b.setup];assert all(f==0 for r,who,z,i,f in b.setup)
        result.append(dict(name=label(cid,mode,p),card=name,fixture='empty_main',seed=SEED,setup=setup,steps=b.steps,_recipe=dict(family=FAMILY,version=2,variant=v,params=d['params'],oracle_text=d['oracle_text'],untested_components=GAPS[cid])))
    return result

# Append-only calibrated followers; pilot rendering and declarations stay exact.
PilotBoard,pilot_classify,pilot_variants=Board,classify,variants
PILOT_MODES=copy.deepcopy(MODES)
CHAMPION,MINOTAUR,GLORY,BRAWLER,ENTANGLER,SPEAR,ELITE,NAGA=16832,16901,16923,16945,16974,17005,17041,17068
FOLLOW_MODES={CHAMPION:('exert','decline','other_attack','group','source_departure','replay','short_mana'),
 MINOTAUR:('exert','decline','other_attack','menace','two_blockers','expiry','replay','short_mana'),
 GLORY:('exert','decline','other_attack','fresh','reach_block','dragon_only','no_opposing_creature','replay','short_mana'),
 BRAWLER:('exert','decline','other_attack','combat','replay','short_mana'),
 ENTANGLER:('exert','decline','other_attack','trample','printed_trample','combat','replay','short_mana'),
 SPEAR:('exert','decline','other_attack','first_strike','normal_combat','expiry','replay','short_mana'),
 ELITE:('exert','decline','other_attack','group','defensive_flying','source_departure','replay','short_mana'),
 NAGA:('exert','decline','other_attack','repeat','source_departure','replay','short_mana')}
MODES.update(FOLLOW_MODES);DEFAULT.update({c:'exert' for c in FOLLOW_MODES});WITNESSES|={'Shivan Dragon','Suntail Hawk'}
for c in FOLLOW_MODES:GAPS[c]=['Real paid primary and native offered attack-exert choice, complete combat and next/following own untap. No synthetic counters/history/callbacks, unprinted activation-category query or AI strategic-decline expectation. Human decline only; multiplayer and exact predeclaration exert timing remain unobserved.']
GAPS[CHAMPION]+=['All other own creatures are contrasted with the source, a real tapped opposing creature and a real tapped own noncreature artifact; every tap comes from attack or paid Twiddle.']
GAPS[MINOTAUR]+=['Actual two-blocker declaration is retained, then a real Unsummon returns one blocker before damage. This avoids making AI damage division an Oracle expectation. Expiry non-exert attack is Human-only.']
GAPS[GLORY]+=['Printed Flying/Haste and non-Dragon opposing target scope remain complete. No target is queued when only a Dragon or no opposing creature exists; exert still must cause a missed untap. Four queued damage is observed only after actual combat damage, with a nonlethal five-toughness target so pending timing is not made a rules baseline. Trigger-only invalid-target inspection is unavailable.']
GAPS[ENTANGLER]+=['Printed trample remains without exert; its isolated non-exert combat is Human-only. A real blocker is returned after completed declaration: the still-blocked trampler then assigns all damage to the player with no live blocker, avoiding optional overassignment/AI policy. The below-lethal live-blocker contrast has no excess damage.']
GAPS[SPEAR]+=['First strike is proved by actual damage/death/survival, with Human normal-combat/expiry contrasts. Internal AI check_abilities heuristics are not asserted as rules state.']
GAPS[ELITE]+=['All own creatures includes resting creatures and the source; opposing creatures remain unchanged. Printed flying is also exercised while blocking without any exert action.']
GAPS[NAGA]+=['Draw identities and library order are exact. Empty-library duel termination remains unobserved; the bounded repeat draws two real available cards without entering an empty normal draw step.']

def classify(r,c):
    if c in PILOT_MODES:return pilot_classify(r,c)
    x=profiles()['sources'].get(r.get('name'))
    if not x or c not in FOLLOW_MODES or x['registry']['csvid']!=c or not exact(x['oracle'],r) or r.get('layout')!='normal' or r.get('card_faces'):raise ValueError('whole pinned normal exert follower required')
    return dict(csvid=c,mana_cost=r['mana_cost'],mechanism={CHAMPION:'exert_untap_other_own_creatures',MINOTAUR:'exert_stats_menace',GLORY:'flying_haste_exert_opposing_non_dragon_four_damage',BRAWLER:'exert_two_two',ENTANGLER:'printed_trample_exert_one_two',SPEAR:'exert_power_first_strike',ELITE:'printed_flying_exert_own_team_one_one',NAGA:'exert_draw_one'}[c])
def variants(s):
    c=s['csvid']
    if c in PILOT_MODES:return pilot_variants(s)
    return [f'{m}_{p}' for m in FOLLOW_MODES[c] for p in (0,1) if not(p==1 and (m=='decline' or c==MINOTAUR and m=='expiry' or c==SPEAR and m in ('normal_combat','expiry') or c==ENTANGLER and m=='printed_trample'))]

class FollowBoard(PilotBoard):
    def build(self):
        super().build();c,m,p,q=self.id,self.scene,self.owner,self.foe
        if c==CHAMPION:
            self.add('resting','Grizzly Bears',p);self.add('artifact','Darksteel Relic',p)
            for r in ('tap_own','tap_foe','tap_artifact'):self.add(r,'Twiddle',p,HAND)
            if m=='source_departure':self.add('bounce','Unsummon',p,HAND)
        if c==MINOTAUR and m=='two_blockers':self.add('other_blocker','Phyrexian Walker',q);self.add('bounce','Unsummon',p,HAND)
        if c==GLORY:
            if m=='dragon_only':self.rename('enemy','Shivan Dragon')
            if m=='no_opposing_creature':
                self.setup=[s for s in self.setup if s[0]!='enemy'];del self.cards['enemy'];del self.owners['enemy'];del self.entities['enemy']
            if m=='reach_block':self.add('reach','Giant Spider',q)
        if c==ENTANGLER:
            self.trample.add('source')
            if m in ('trample','printed_trample'):self.rename('enemy','Suntail Hawk');self.add('bounce','Unsummon',p,HAND)
        if c==SPEAR and m in ('first_strike','normal_combat','expiry'):self.rename('enemy','Grizzly Bears')
        if c==ELITE:
            self.add('resting','Grizzly Bears',p)
            if m=='defensive_flying':self.rename('enemy','Suntail Hawk')
            if m=='source_departure':self.add('bounce','Unsummon',p,HAND)
        if c==NAGA:
            for i,n in enumerate(('Island','Plains')):r=f'deck{i}';self.add(r,n,p,LIBRARY);self.deck.append(r)
            if m=='source_departure':self.add('bounce','Unsummon',p,HAND)
        for e in self.entities.values():
            if 'power' in e:e.setdefault('damage',0)
        self.base={r:(e.get('power'),e.get('toughness')) for r,e in self.entities.items()}
    def clean_model(self):
        super().clean_model()
        if self.id==ENTANGLER:self.trample.add('source')
    def accepts(self):return self.scene not in ('decline','other_attack','defensive_flying','normal_combat','printed_trample')
    def queue_exert(self,accept=True):
        if not accept:return
        if self.owner==0:self.emit('choose_trigger_source','source',player=self.owner)
        if self.id==GLORY and self.scene not in ('dragon_only','no_opposing_creature'):self.emit('choose_target','enemy',player=self.owner)
    def reward(self,accept):
        super().reward(accept)
        if not accept:return
        c,p=self.id,self.owner
        if c==CHAMPION:
            for r,(n,who,z) in self.cards.items():
                if who==p and z==FIELD and r!='source' and 'power' in self.entities[r]:self.entities[r]['tapped']=0
        if c==MINOTAUR:self.pump('source',1,1)
        if c==GLORY and self.scene not in ('dragon_only','no_opposing_creature'):self.pending.append(('enemy',4))
        if c==BRAWLER:self.pump('source',2,2)
        if c==ENTANGLER:self.pump('source',1,2)
        if c==SPEAR:self.pump('source',1,0);self.first.add('source')
        if c==ELITE:
            for r,(n,who,z) in self.cards.items():
                if who==p and z==FIELD and 'power' in self.entities[r]:self.pump(r,1,1)
        if c==NAGA:
            r=self.deck.pop(0);self.move(r,HAND);self.emit('bind_hand',r,player=p,value=self.rows[self.cards[r][0]]['csvid'])
    def finish(self):
        # Model the queued spell-like hit without a premature state receipt;
        # KeywordBoard.finish emits real combat_damage before checking it.
        self.settle();KeywordBoard.finish(self)
    def ordinary(self):
        c,m=self.id,self.scene
        if c==ELITE and m=='defensive_flying':
            self.visit(self.foe);self.attack(['enemy']);self.block([('source','enemy')]);self.finish();self.clean();self.untaps();return
        if not(c==GLORY and m=='fresh'):self.mature()
        if c==CHAMPION:
            self.twiddle('tap_own','resting',False);self.twiddle('tap_foe','enemy',False);self.twiddle('tap_artifact','artifact',False)
        refs=['ally'] if m=='other_attack' else ['source','ally'] if m=='group' or c==ELITE and m=='source_departure' else ['source']
        self.attack(refs,accept=self.accepts());blocks=[];rejected=[]
        if c==MINOTAUR:
            if m=='two_blockers':blocks=[('enemy','source'),('other_blocker','source')]
            elif m=='other_attack':blocks=[('enemy','ally')]
            else:rejected=[('enemy','source')] if self.accepts() else []
        if c==GLORY:
            if m=='reach_block':blocks=[('reach','source')]
            elif 'enemy' in self.cards and m not in ('dragon_only','other_attack'):rejected=[('enemy','source')]
        if c==BRAWLER and m=='combat':blocks=[('enemy','source')]
        if c==ENTANGLER and m in ('trample','printed_trample','combat'):blocks=[('enemy','source')]
        if c==SPEAR and m in ('first_strike','normal_combat'):blocks=[('enemy','source')]
        if c==ELITE and m=='exert':rejected=[('enemy','source')]
        self.block(blocks,rejected)
        if c==MINOTAUR and m=='two_blockers':self.cast('bounce','enemy');self.move('enemy',HAND);self.state()
        if c==ENTANGLER and m in ('trample','printed_trample'):
            self.cast('bounce','enemy');self.move('enemy',HAND);self.at('source','blocked',1);self.state()
        if m=='source_departure':self.cast('bounce','source');self.move('source',HAND);self.locks.pop('source',None);self.state()
        self.finish();self.clean();self.untaps()
        if c in (MINOTAUR,SPEAR) and m=='expiry':self.attack(['source']);self.block([('enemy','source')]);self.finish();self.clean()
        if c==NAGA and m=='repeat':self.attack(['source'],accept=True);self.block();self.finish();self.clean();self.untaps()
    def run(self):
        if not self.start():return
        if self.mode=='replay':self.emit('capture');cut=len(self.steps)
        self.ordinary();self.state()
        if self.mode=='replay':
            tail=copy.deepcopy(self.steps[cut:]);self.emit('record_state');self.emit('ai_roundtrip');self.emit('restore');self.steps.extend(tail);self.emit('assert_recorded_state')

def expand(name,cid,d,shape,selected,rows,oracle):
    spec(d,oracle[name]);validate_witnesses(oracle,rows);names={r['csvid']:n for n,r in rows.items()};result=[]
    for v in selected:
        mode,p=v.rsplit('_',1);b=(PilotBoard if cid in PILOT_MODES else FollowBoard)(rows[name],mode,int(p),rows,oracle);b.run()
        setup=[dict(ref=r,name=names[i],player=who,zone=ZONES[z]) for r,who,z,i,f in b.setup];assert all(f==0 for r,who,z,i,f in b.setup)
        result.append(dict(name=label(cid,mode,p),card=name,fixture='empty_main',seed=SEED,setup=setup,steps=b.steps,_recipe=dict(family=FAMILY,version=2,variant=v,params=d['params'],oracle_text=d['oracle_text'],untested_components=GAPS[cid])))
    return result
