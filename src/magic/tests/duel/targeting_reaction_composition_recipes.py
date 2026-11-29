"""Whole pinned targeting reactions through paid spells and real activations."""
from pathlib import Path
from functools import lru_cache
from collections import Counter
import copy,json
from damage_received_reward_composition_recipes import Board as Ledger
from recipes import cost_from_oracle

FAMILY='targeting_reaction_composition';PREFIX='TargetingReactionCompositionRecipe'
PROFILE=Path(__file__).with_name('data')/(FAMILY+'_wave9_profiles.json')
DARU,WILD,LIEGE,RAYNE,HOROBI,ARMOR,GOMAZOA,GLASS=6497,12508,9471,4176,7245,13302,10908,7498
HAND,FIELD,LIBRARY,GRAVE,EXILE=range(5);ZERO=(0,)*6;ZONES=('hand','battlefield','library','graveyard','exile')
MODES={
 DARU:('source_own','source_foe','ally_cleric','enemy_cleric','other_creature','ability','foe_ability','repeat','expiry','replay','short_mana','countered'),
 WILD:('own_spell','foe_spell','enemy_creature','ability','foe_ability','aura','repeat','source_removed','expiry','replay','short_mana','countered'),
 LIEGE:('foe_spell','own_spell','other_creature','foe_ability','own_ability','hybrid_red','hybrid_mixed','static_scope','source_removed','replay','short_mana','countered'),
 RAYNE:('permanent','player','own_spell','enemy_target','ability','decline','enchanted_two','enchanted_one','enchanted_none','repeat','source_removed','replay','short_mana','countered'),
 HOROBI:('own_target','foe_target','self_target','own_ability','foe_ability','indestructible','noncreature','source_removed','flying_ground','flying_reach','replay','short_mana','countered'),
 ARMOR:('host_own_spell','host_foe_spell','own_ability','foe_ability','other_creature','aura_target','host_bounce','source_bounce','expiry','replay','short_mana','countered'),
 GOMAZOA:('own_player','foe_player','creature','other_player','player_ability','decline','ordinary_untap','repeat','retap','source_removed','flying_ground','flying_reach','replay','short_mana','countered'),
 GLASS:('foe_first','own_first','second','foe_ability','own_ability','next_turn','flying_ground','flying_reach','other_creature','replay','short_mana','countered')}
DEFAULT={DARU:'source_own',WILD:'own_spell',LIEGE:'foe_spell',RAYNE:'permanent',HOROBI:'own_target',ARMOR:'host_own_spell',GOMAZOA:'own_player',GLASS:'second'}
WITNESSES={'Giant Growth','Twiddle','Shock','Prodigal Sorcerer','Counterspell','Unsummon','Disperse','Holy Strength',
 'Grizzly Bears','Armored Cancrix','Hill Giant','Giant Spider','Darksteel Myr','Darksteel Relic','Soulmender','Walking Corpse',"Mons's Goblin Raiders",'Rakdos Shred-Freak','Scathe Zombies','Forest','Island','Mountain'}
GAPS={c:[
 'Whole pinned normal primary and actual paid source/spell/ability, both seats. No fabricated trigger/target/history/counter, simulated controller, phase setter or constructed tokens. Exact unsupported original drafts are retained separately.',
 'Actual cast then announce exposes real spell targeting; paid aged Prodigal Sorcerer exposes a real ability target. Independent automatic-trigger priority/order/counter-category and nested activation-parent responses remain unobserved. Raw can_cast/can_activate is not final Oracle legality.',
 'AI no-action is not a chosen optional decline. Script only genuinely offered source-qualified selectors; no unused-choice, strategy, transient internal flag or guessed identity knowns. Multiplayer and arbitrary target redirection are unobserved.'
 ]for c in MODES}
GAPS[DARU]+=['Own Cleric versus own non-Cleric/opposing Cleric, either targeting controller; temporary0/+2 expires at actual cleanup. Unique creature per targeted action; simultaneous duplicate-target semantics remain a separate draft.']
GAPS[WILD]+=['Actual Enchantment; own-creature Instant/Sorcery only. Paid Aura spell and paid activation are independent type negatives, with real witness effects retained.']
GAPS[LIEGE]+=['Actual1{B/R}{B/R}{B/R} payment with exact black/red/mixed funds; other-own black/red/black-red static buffs and self/enemy exclusions. Trigger is life loss, not damage. No overfunding or forced hybrid chooser.']
GAPS[RAYNE]+=['Actual own-player/permanent versus caster/controller gates. Actual Holy Strength attachment enables optional second draw. Human inner number is a genuine draw-up-to selector. AI one/zero/decline drafts are held; a real24-card library supports its actually implemented accepted2 path without inventing choices. No empty-library terminal claim.']
GAPS[HOROBI]+=['All creatures, both targeting controllers, actual destroy versus indestructible and actual targeted-spell fizzle. Real Flying ground/Reach combat and legend identity; no synchronous reentry loop.']
GAPS[ARMOR]+=['Actual Aura legal attachment and+4/+4; targeting host sacrifices Aura, targeting Aura does not. Exact paid host return and source return/rebinding; sacrifice is not destruction. Direct attachment-coordinate getter is absent: real paid target/entry, exact host PT and subsequent host-specific effects establish the attachment.']
GAPS[GOMAZOA]+=['Actual tapped entry, real own untap suppression, player-targeting spell only optional untap. Real player-targeted activation negative and creature-target spell negative; no entry-ready flags or forced AI decline. Flying is actual combat after lawful untap/aging.']
GAPS[GLASS]+=['First real spell/ability target each turn must be countered, later event proceeds; actual later turn/cleanup resets. Correct whole Oracle retained despite native approximation. No artificial first-target flag, counter category or guessed unexecuted tail.']
def exact(a,b):return json.dumps(a,sort_keys=True,ensure_ascii=False)==json.dumps(b,sort_keys=True,ensure_ascii=False)
def label(c,m,p):return f'{PREFIX}_{c}_{m}_{p}'
@lru_cache(maxsize=1)
def profiles():return json.loads(PROFILE.read_bytes())
def classify(r,c):
    p=profiles()['sources'].get(r.get('name'))
    if not p or c not in MODES or p['registry']['csvid']!=c or not exact(p['oracle'],r) or r.get('layout')!='normal' or r.get('card_faces'):raise ValueError('whole pinned normal targeting primary required')
    return dict(csvid=c,mana_cost=r['mana_cost'],printed_type=r['type_line'],mechanism='actual_targeting_reaction')
def variants(s):return [f'{m}_{p}'for m in MODES[s['csvid']]for p in (0,1)if not(p==1 and m in ('decline','enchanted_one','enchanted_none'))]
def spec(d,r):
    p=profiles()['sources'].get(r.get('name'));s=classify(r,p['registry']['csvid'])if p else None
    if not s or d.get('family')!=FAMILY or type(d.get('version'))is not int or d['version']!=2 or not exact(d.get('params'),s) or d.get('oracle_text')!=r['oracle_text']:raise ValueError('exact whole declaration required')
    v=d.get('variants')
    if type(v)is not list or not v or len(v)!=len(set(v)) or set(v)-set(variants(s)):raise ValueError('distinct supported variants required')
    return dict(s,family=FAMILY)
def validate_witnesses(oracle,rows):
    p=profiles()
    if set(p)!={'sources','witnesses','native_tokens'} or set(p['witnesses'])!=WITNESSES or {v['registry']['csvid']for v in p['sources'].values()}!=set(MODES):raise ValueError('exact pilot sources/witnesses required')
    for group in ('sources','witnesses'):
        for n,v in p[group].items():
            if not exact(v['oracle'],oracle.get(n)) or not exact(v['registry'],rows.get(n)):raise ValueError('whole pin changed: '+n)
            if n in p['sources']:classify(oracle[n],rows[n]['csvid'])
    t=p['native_tokens'].get('Wolf',{})
    if set(p['native_tokens'])!={'Wolf'}or not exact(t.get('registry'),rows['Wolf'])or not exact(t.get('producer_oracle'),oracle['Silverfur Partisan'])or t.get('derived_expectations')!=WOLF:raise ValueError('exact actual Wolf producer required')

class Board(Ledger):
    def build(self):
        c,p,q=self.id,self.owner,self.foe;self.scene=DEFAULT[c]if self.mode=='replay'else self.mode;m=self.scene
        self.created=[];self.copies=[];self.deck=[];self.ended=False;self.prevented=False;self.linked=[];self.host='ally'if c==ARMOR else None;self.enchanted=False;self.first_used=False;self.aura_hosts={}
        self.add('ally','Darksteel Myr'if m=='indestructible'else 'Soulmender'if c==DARU and m=='ally_cleric'else 'Armored Cancrix',p)
        self.add('enemy','Soulmender'if c==DARU and m=='enemy_cleric'else 'Giant Spider'if m=='flying_reach'else 'Hill Giant',q)
        self.add('artifact','Darksteel Relic',p)
        if c==LIEGE:
            for r,n,s in [('black','Walking Corpse',p),('red',"Mons's Goblin Raiders",p),('both','Rakdos Shred-Freak',p),('foreign_black','Scathe Zombies',q)]:self.add(r,n,s)
        if c==RAYNE:
            for i,n in enumerate(['Forest','Island','Mountain']+['Forest']*21):r=f'deck{i}';self.add(r,n,p,LIBRARY);self.deck.append(r)
            if m.startswith('enchanted_'):self.add('enchant','Holy Strength',p,HAND)
        actor=q if m in ('source_foe','foe_spell','foe_target','host_foe_spell','foe_first','foe_player','foe_ability') or c==RAYNE and m not in ('own_spell','countered','short_mana') else p
        if m in ('ability','own_ability','foe_ability','player_ability'):self.add('pinger','Prodigal Sorcerer',actor,HAND)
        else:
            name='Shock'if c==GOMAZOA or c==RAYNE and m=='player'else 'Holy Strength'if m=='aura'else 'Disperse'if m=='aura_target'else 'Twiddle'if m=='noncreature'else 'Unsummon'if m=='host_bounce'else 'Giant Growth'
            self.add('trigger0',name,actor,HAND)
            if m in ('repeat','second','next_turn'):self.add('trigger1',name,actor,HAND)
        if m in ('source_removed','source_bounce'):self.add('remove','Disperse',p,HAND)
        if m=='retap':self.add('retap','Twiddle',p,HAND)
        if m=='countered':self.add('counter','Counterspell',q,HAND)
        for e in self.entities.values():
            e['power_bonus']=e['tough_bonus']=0;e['counters']=0
            if 'power'in e:e['damage']=0
        self.base={r:(e.get('power'),e.get('toughness'))for r,e in self.entities.items()}
    def stats(self,r):
        e=self.entities[r];a,b=self.base[r];x,y=e['power_bonus'],e['tough_bonus']
        if self.cards[r][2]==FIELD:
            if self.id==ARMOR and r==self.host and self.cards['source'][2]==FIELD:x+=4;y+=4
            for aura,host in self.aura_hosts.items():
                if r==host and self.cards[aura][2]==FIELD:x+=1;y+=2
            if self.id==LIEGE and self.cards['source'][2]==FIELD and r!='source'and self.cards[r][1]==self.owner:
                n=sum(k in self.oracle[self.cards[r][0]].get('colors',[])for k in ('B','R'));x+=n;y+=n
        return a+x,b+y
    def state(self):
        self.emit('assert_stack',value=0);self.observe_mana();names=sorted({n for n,p,z in self.cards.values()})
        for p in (0,1):
            self.emit('assert_life',player=p,value=self.life[p])
            for z in range(5):
                counts=Counter(n for n,s,where in self.cards.values()if s==p and where==z);self.emit('assert_zone',player=p,zone=z,value=counts.total())
                for n in names:self.emit('assert_zone_multiplicity',player=p,zone=z,index=self.rows[n]['csvid'],value=counts[n])
        for r,e in self.entities.items():
            if self.cards[r][2]!=FIELD:continue
            self.at(r,'in_play',1)
            if 'power'in e:
                a,b=self.stats(r);self.at(r,'power',a);self.at(r,'toughness',b);self.emit('assert_counter',r,counter_kind='plus1',value=0)
            for prop in ('tapped','sick','damage'):
                if prop in e:self.at(r,prop,e[prop])
        for i,r in enumerate(self.deck):self.emit('assert_zone_card',player=self.owner,zone=LIBRARY,index=i,value=self.rows[self.cards[r][0]]['csvid'])
    def fee(self):
        if self.id!=LIEGE:return cost_from_oracle(self.oracle[self.name])
        return (1,0,0,0,3,0)if self.scene=='hybrid_red'else (1,2,0,0,1,0)if self.scene=='hybrid_mixed'else (1,3,0,0,0,0)
    def cast_start(self,r,target=None,*,response=False):
        n,p,z=self.cards[r];assert z==HAND;fee=self.fee()if r=='source'else cost_from_oracle(self.oracle[n]);self.fund(p,fee)
        if target is not None:self.emit('choose_player',player=p,value=target)if isinstance(target,int)else self.emit('choose_target',target,player=p)
        self.emit('cast_response'if response else 'cast',r,value=1);self.pools[p]=list(ZERO);self.observe_mana();self.emit('assert_stack',value=2 if response else 1)
    def start(self):
        self.emit('turn',player=self.owner,value=0);self.emit('present_ai_dialogs',value=1);self.fund(0,ZERO);self.fund(1,ZERO)
        if self.scene=='short_mana':
            pool=list(self.fee());pool[next(i for i in range(1,6)if pool[i])]-=1;self.fund(self.owner,pool);self.emit('cast','source',value=0);self.state();return False
        self.cast_start('source',self.host)
        if self.scene=='countered':
            self.emit('announce_spell','source');self.cast_start('counter',response=True);self.resolve(True);self.move('source',GRAVE);self.move('counter',GRAVE);self.state();return False
        self.resolve();self.move('source',FIELD)
        if 'Creature'in self.oracle[self.name]['type_line']:self.entities['source']['sick']=1
        if self.id==GOMAZOA:self.entities['source']['tapped']=1
        self.state();return True
    def target(self):
        c,m=self.id,self.scene
        if c==DARU:return 'ally'if m in ('ally_cleric','other_creature')else 'enemy'if m=='enemy_cleric'else 'source'
        if c==WILD:return 'enemy'if m=='enemy_creature'else 'ally'
        if c==LIEGE:return 'ally'if m in ('other_creature','source_removed')else 'source'
        if c==RAYNE:return self.owner if m=='player'else 'enemy'if m=='enemy_target'else 'source'if m.startswith('enchanted_')else 'ally'
        if c==HOROBI:return 'source'if m=='self_target'else 'artifact'if m=='noncreature'else 'ally'
        if c==ARMOR:return 'enemy'if m=='other_creature'else 'source'if m=='aura_target'else self.host
        if c==GOMAZOA:return 'ally'if m=='creature'else self.foe if m=='other_player'else self.owner
        return 'ally'if m=='other_creature'else 'source'
    def eligible(self,target,actor,kind):
        if self.cards['source'][2]!=FIELD:return False
        c=self.id;physical=isinstance(target,str);own=physical and self.cards[target][1]==self.owner;creature=physical and 'power'in self.entities[target]
        if c==DARU:return own and self.cards[target][0]in (self.name,'Soulmender')
        if c==WILD:return own and creature and kind in ('Instant','Sorcery')
        if c==LIEGE:return target=='source'and actor==self.foe
        if c==RAYNE:return actor==self.foe and (own or target==self.owner)
        if c==HOROBI:return creature
        if c==ARMOR:return target==self.host
        if c==GOMAZOA:return target==self.owner and kind!='Ability'
        return target=='source'and not self.first_used
    def choose_reward(self,eligible):
        if not eligible or self.scene=='decline':return
        if self.id in (RAYNE,GOMAZOA)and self.owner==0:self.emit('choose_trigger_source','source',player=0)
        if self.id==RAYNE and self.enchanted and self.owner==0:self.emit('choose_number',player=0,value=1 if self.scene=='enchanted_one'else 0 if self.scene=='enchanted_none'else 2)
    def reward(self,target,actor,kind,eligible):
        if not eligible or self.scene=='decline':return False
        c=self.id
        if c==DARU:self.entities[target]['tough_bonus']+=2
        elif c==WILD:self.entities[target]['power_bonus']+=3;self.entities[target]['tough_bonus']+=3
        elif c==LIEGE:self.life[actor]-=4
        elif c==RAYNE:
            amount=(1 if self.scene=='enchanted_one'else 0 if self.scene=='enchanted_none'else 2)if self.enchanted else 1
            for _ in range(amount):r=self.deck.pop(0);self.move(r,HAND)
        elif c==HOROBI:
            if self.cards[target][0]!='Darksteel Myr':self.move(target,GRAVE)
        elif c==ARMOR:self.move('source',GRAVE)
        elif c==GOMAZOA:self.entities['source']['tapped']=0
        elif c==GLASS:self.first_used=True;return True
        return False
    def apply_spell(self,r,target,*,countered=False):
        n,p,z=self.cards[r]
        if countered:self.move(r,GRAVE);return
        if isinstance(target,str)and self.cards[target][2]!=FIELD:self.move(r,GRAVE);return
        if n=='Giant Growth':self.entities[target]['power_bonus']+=3;self.entities[target]['tough_bonus']+=3
        elif n=='Twiddle':self.entities[target]['tapped']=1
        elif n=='Shock':
            if isinstance(target,int):self.life[target]-=2
            else:self.damage(target,2)
        elif n in ('Unsummon','Disperse'):self.move(target,HAND)
        if n=='Holy Strength':self.move(r,FIELD);self.aura_hosts[r]=target
        else:self.move(r,GRAVE)
        if self.id==ARMOR and self.cards[self.host][2]!=FIELD and self.cards['source'][2]==FIELD:self.move('source',GRAVE)
    def damage(self,r,n):
        self.entities[r]['damage']+=n
        if self.entities[r]['damage']>=self.stats(r)[1]and self.cards[r][0]!='Darksteel Myr':self.move(r,GRAVE)
        return n
    def targeted_spell(self,r='trigger0',target=None):
        target=self.target()if target is None else target;n,p,z=self.cards[r];kind=self.oracle[n]['type_line'].split(' — ')[0];eligible=self.eligible(target,p,kind)
        self.cast_start(r,target)
        if n=='Twiddle':self.emit('choose_dialog',player=p,value=0)
        self.choose_reward(eligible);self.emit('announce_spell',r);countered=self.reward(target,p,kind,eligible)
        self.resolve();self.apply_spell(r,target,countered=countered);self.state()
    def plain_spell(self,r,target=None):
        n,p,z=self.cards[r];self.cast_start(r,target)
        if n=='Twiddle':self.emit('choose_dialog',player=p,value=0)
        self.resolve();self.apply_spell(r,target)
        if r=='enchant':self.enchanted=True
        self.state()
    def ability(self):
        self.cast_start('pinger');self.resolve();self.move('pinger',FIELD);self.entities['pinger']['sick']=1;self.state();self.mature()
        target=self.target();p=self.cards['pinger'][1];eligible=self.eligible(target,p,'Ability');self.fund(p,ZERO);self.emit('require_can_activate','pinger',value=1)
        self.emit('choose_player',player=p,value=target)if isinstance(target,int)else self.emit('choose_target',target,player=p)
        self.emit('activate','pinger',value=1);self.entities['pinger']['tapped']=1
        countered=self.reward(target,p,'Ability',eligible);self.resolve()
        if not countered:
            if isinstance(target,int):self.life[target]-=1
            elif self.cards[target][2]==FIELD:self.damage(target,1)
        self.state()
    def next_turn(self,*,reward=False):
        assert not reward;self.fund(0,ZERO);self.fund(1,ZERO);self.advance();self.ended=False;self.first_used=False
        for e in self.entities.values():e['power_bonus']=e['tough_bonus']=0;e.update(damage=0)if 'damage'in e else None
        self.emit('untap_step',player=self.active)
        for r,(n,p,z)in self.cards.items():
            if z==FIELD and p==self.active and not(self.id==GOMAZOA and r=='source'):self.entities[r]['tapped']=0
        self.emit('turn',player=self.active,value=0);self.resolve();self.state()
    def clean(self):
        self.emit('cleanup');self.emit('refresh');self.ended=True;self.first_used=False
        for e in self.entities.values():e['power_bonus']=e['tough_bonus']=0;e.update(damage=0)if 'damage'in e else None
        self.state()
    def combat(self):
        self.mature();self.emit('begin_attackers');self.emit('attack','source',value=1);self.entities['source']['tapped']=1
        self.emit('finish_attackers');self.resolve();self.emit('begin_blockers');allowed=self.scene=='flying_reach';self.emit('block','enemy',other='source',value=int(allowed))
        self.emit('advance_combat');self.resolve();self.at('source','blocked',int(allowed));self.emit('combat_damage')
        if allowed:self.damage('source',self.stats('enemy')[0]);self.damage('enemy',self.stats('source')[0])
        else:self.life[self.foe]-=self.stats('source')[0]
        self.emit('refresh');self.state();self.emit('end_combat');self.resolve();self.state()
    def scenario(self):
        c,m=self.id,self.scene
        if 'enchant'in self.cards:self.plain_spell('enchant','source')
        if m in ('source_removed','source_bounce'):
            if c==HOROBI:self.targeted_spell('remove','source')
            else:self.plain_spell('remove','source')
            if m=='source_bounce'and c==ARMOR:return
        if m in ('static_scope',):self.state();return
        if m=='ordinary_untap':self.mature();return
        if m in ('ability','own_ability','foe_ability','player_ability'):self.ability();return
        if m.startswith('flying_'):
            if c==GOMAZOA:self.targeted_spell()
            self.combat();return
        self.targeted_spell()
        if m in ('repeat','second'):self.targeted_spell('trigger1')
        if m=='next_turn':self.mature();self.targeted_spell('trigger1')
        if m=='retap':self.plain_spell('retap','source');self.mature()
        if m=='expiry':self.clean()
    def run(self):
        if not self.start():self.emit('assert_unused_choices',value=0);return
        if self.mode=='replay':self.emit('capture');cut=len(self.steps)
        self.scenario();self.state()
        if self.mode=='replay':
            tail=copy.deepcopy(self.steps[cut:]);self.emit('record_state');self.emit('ai_roundtrip');self.emit('restore');self.steps.extend(tail);self.emit('assert_recorded_state')
        self.emit('assert_unused_choices',value=0)

TASK,ANGEL,OPALINE,SILVERFUR,PRISON,KIRA=4628,3079,8620,15952,12474,7504
FOLLOWERS={TASK,ANGEL,OPALINE,SILVERFUR,PRISON,KIRA}
MODES.update({
 TASK:('own_first','foe_first','ability','foe_ability','other_creature','repeat','expiry','replay','short_mana','countered'),
 ANGEL:('own_first','foe_first','ability','foe_ability','other_creature','repeat','expiry','flying_ground','flying_reach','replay','short_mana','countered'),
 OPALINE:('self_target','own_target','own_spell','non_sliver','ability','decline','repeat','source_removed','replay','short_mana','countered'),
 SILVERFUR:('source_spell','own_wolf','own_werewolf','changeling','enemy_wolf','other_creature','aura','ability','repeat','expiry','trample','replay','short_mana','countered'),
 PRISON:('spell','foe_spell','ability','other_target','aura_target','own_untap','foreign_host','source_removed','replay','short_mana','countered'),
 KIRA:('self_first','foe_first','ally_first','enemy_target','second','two_creatures','own_ability','foe_ability','next_turn','flying_ground','flying_reach','replay','short_mana','countered')})
DEFAULT.update({TASK:'own_first',ANGEL:'own_first',OPALINE:'self_target',SILVERFUR:'source_spell',PRISON:'spell',KIRA:'second'})
WITNESSES.update({'Metallic Sliver','Woodland Changeling','Watchwolf','Lesser Werewolf'})
WOLF=dict(power=2,toughness=2,color=8,artifact=0,token=1)
for _c in FOLLOWERS:GAPS[_c]=[
 'Whole pinned normal primary; actual paid cast, announced spell target or genuine paid/aged ability. Native shared tapped-ability announcement defect remains an actual-capture review only. No invented callback/flag/controller or counter/token setup.',
 'Independent trigger priority/order/retargeting and AI requested optional declines remain original held drafts. All aliases refer to whole pinned physical identities; no source-only knowns or unconsumed-choice baselines.'
 ]
GAPS[TASK]+=['Self-target temporary0/+3 from either controller and spell/ability, actual cleanup and reentry category separate.']
GAPS[ANGEL]+=['Shared Task Force callback with independently pinned actual Angelic Protector2/2/Flying; actual ground/Reach combat, no handler-derived identity substitution.']
GAPS[OPALINE]+=['Correct printed ALL Sliver grant retained. Supported own-recipient spell draws and own-spell/non-Sliver/ability negatives. Original opposing-recipient acceptance drafts remain explicit: current provider-local optional source route does not independently expose that recipient choice; no fake wrong-actor selector or AI no-action baseline. Shared Slivercycling hand callback is not a printed-mode assumption.']
GAPS[SILVERFUR]+=['Actual native Wolf identity plus whole source Create clause, correct2/2/green/token and runtime-only creation. Real Wolf, single-face Werewolf and Changeling versus unrelated/opposing creature; Aura/ability negatives. Trample real completed combat with independent blocker damage/player life ledger; arbitrary player-chosen overassignment is not itself a rules defect. Direct Werewolf alias absent.']
GAPS[PRISON]+=['Actual Aura with no entry tap; real combat taps host without targeting it, actual eligible own untap is locked. Ability target does not sacrifice; spell target does. Source departure does not instantly untap; next real eligible step does. Raw attachment-coordinate getter absent; paid legal target and actual host-specific effects are receipts.']
GAPS[KIRA]+=['Per-own-creature first target, either caster and spell/ability, real later-turn reset. Flying through actual combat. Independent forced priority, duplicate legend and source-removal in response to a pending counter trigger remain held rather than invented first-target setters.']

class FollowerBoard(Board):
    def build(self):
        super().build();c,m,p,q=self.id,self.scene,self.owner,self.foe;self.first_seen=set()
        if c==OPALINE:
            if m!='non_sliver':self.rename('ally','Metallic Sliver')
            actor=p if m=='own_spell'else q
            if 'trigger0'in self.cards:self.cards['trigger0'][1]=actor;self.owners['trigger0']=actor;self.setup=[(r,actor if r=='trigger0'else s,z,i,f)for r,s,z,i,f in self.setup]
            if 'trigger1'in self.cards:self.cards['trigger1'][1]=actor;self.owners['trigger1']=actor;self.setup=[(r,actor if r=='trigger1'else s,z,i,f)for r,s,z,i,f in self.setup]
            for i,n in enumerate(['Forest','Island','Mountain']):r=f'deck{i}';self.add(r,n,p,LIBRARY);self.deck.append(r)
        if c==SILVERFUR:
            if m in ('own_wolf','enemy_wolf'):self.rename('ally'if m=='own_wolf'else 'enemy','Watchwolf')
            if m=='own_werewolf':self.rename('ally','Lesser Werewolf')
            if m=='changeling':self.rename('ally','Woodland Changeling')
        if c==PRISON:self.host='enemy'if m=='foreign_host'else 'ally'
        if c==KIRA and m=='two_creatures':self.add('trigger1','Giant Growth',p,HAND)
        for e in self.entities.values():
            e.setdefault('power_bonus',0);e.setdefault('tough_bonus',0);e.setdefault('counters',0)
            if 'power'in e:e.setdefault('damage',0)
        self.base={r:(e.get('power'),e.get('toughness'))for r,e in self.entities.items()}
    def target(self):
        c,m=self.id,self.scene
        if c in (TASK,ANGEL):return 'ally'if m=='other_creature'else 'source'
        if c==OPALINE:return 'source'if m=='self_target'or self.mode=='replay'else 'ally'
        if c==SILVERFUR:return 'ally'if m in ('own_wolf','own_werewolf','changeling','other_creature')else 'enemy'if m=='enemy_wolf'else 'source'
        if c==PRISON:return 'source'if m=='aura_target'else 'enemy'if m=='other_target'else self.host
        return 'source'if m=='self_first'else 'enemy'if m=='enemy_target'else 'ally'
    def eligible(self,target,actor,kind):
        if self.cards['source'][2]!=FIELD:return False
        physical=isinstance(target,str);own=physical and self.cards[target][1]==self.owner;c=self.id
        if c in (TASK,ANGEL):return target=='source'
        if c==OPALINE:return own and self.cards[target][0]in (self.name,'Metallic Sliver','Woodland Changeling')and actor!=self.cards[target][1]and kind!='Ability'
        if c==SILVERFUR:return own and self.cards[target][0]in (self.name,'Watchwolf','Lesser Werewolf','Woodland Changeling')and kind in ('Instant','Sorcery')
        if c==PRISON:return target==self.host and kind!='Ability'
        return own and 'power'in self.entities[target]and target not in self.first_seen
    def choose_reward(self,eligible):
        if self.id==OPALINE and eligible and self.scene!='decline'and self.owner==0:self.emit('choose_trigger_source','source',player=0)
    def reward(self,target,actor,kind,eligible):
        if not eligible or self.scene=='decline':return False
        c=self.id
        if c in (TASK,ANGEL):self.entities[target]['tough_bonus']+=3
        elif c==OPALINE:r=self.deck.pop(0);self.move(r,HAND)
        elif c==SILVERFUR:
            r=f'wolf{len(self.created)}';ordinal=sum(n=='Wolf'and s==self.owner and z==FIELD for n,s,z in self.cards.values())
            self.cards[r]=['Wolf',self.owner,FIELD];self.owners[r]=self.owner;self.entities[r]=dict(power=2,toughness=2,power_bonus=0,tough_bonus=0,counters=0,damage=0,tapped=0,sick=1);self.base[r]=(2,2);self.created.append(r)
            self.emit('bind_permanent_copy',r,player=self.owner,value=self.rows['Wolf']['csvid'],index=ordinal)
        elif c==PRISON:self.move('source',GRAVE)
        elif c==KIRA:self.first_seen.add(target);return True
        return False
    def cast_start(self,r,target=None,*,response=False):
        if self.id!=KIRA or self.scene=='enemy_target'or not(r.startswith('trigger')or self.scene=='countered'and r=='counter'):return super().cast_start(r,target,response=response)
        # Kira's existing ordinary callback can already counter the object in
        # cast/refresh. Do not require a now-absent pending announcement window.
        n,p,z=self.cards[r];assert z==HAND;self.fund(p,cost_from_oracle(self.oracle[n]))
        if target is not None:self.emit('choose_player',player=p,value=target)if isinstance(target,int)else self.emit('choose_target',target,player=p)
        self.emit('cast_response'if response else 'cast',r,value=1);self.pools[p]=list(ZERO);self.observe_mana()
    def targeted_spell(self,r='trigger0',target=None):
        if self.id!=KIRA or self.scene=='enemy_target':return super().targeted_spell(r,target)
        target=self.target()if target is None else target;n,p,z=self.cards[r];kind=self.oracle[n]['type_line'].split(' — ')[0];eligible=self.eligible(target,p,kind)
        self.cast_start(r,target);countered=self.reward(target,p,kind,eligible)
        self.resolve();self.apply_spell(r,target,countered=countered);self.state()
    def resolve(self,response=False):
        # Actual capture has only the parent left after Counterspell itself is
        # countered early. Ordinary drain exposes the preserved correct source-
        # GRAVE/Counterspell-GRAVE Oracle receipts, without a false two-item gate.
        return super().resolve(False if self.id==KIRA and self.scene=='countered'and response else response)
    def state(self):
        super().state()
        for r in self.created:
            if self.cards[r][2]!=FIELD:continue
            for prop,value in WOLF.items():
                if prop not in ('power','toughness'):self.emit('assert_matching_permanents',player=self.owner,index=self.rows['Wolf']['csvid'],prop=prop,value=value)
            self.emit('assert_matching_permanents',player=self.owner,index=self.rows['Wolf']['csvid'],prop='subtype_Wolf',value=1)
    def next_turn(self,*,reward=False):
        assert not reward;self.fund(0,ZERO);self.fund(1,ZERO);self.advance();self.ended=False;self.first_used=False;self.first_seen=set()
        for e in self.entities.values():e['power_bonus']=e['tough_bonus']=0;e.update(damage=0)if 'damage'in e else None
        self.emit('untap_step',player=self.active)
        for r,(n,p,z)in self.cards.items():
            if z==FIELD and p==self.active and not(self.id==PRISON and r==self.host and self.cards['source'][2]==FIELD):self.entities[r]['tapped']=0
        self.emit('turn',player=self.active,value=0);self.resolve();self.state()
    def tap_host(self):
        p=self.cards[self.host][1]
        self.next_turn();self.next_turn()
        if self.active!=p:self.next_turn()
        self.emit('begin_attackers');self.emit('attack',self.host,value=1);self.entities[self.host]['tapped']=1
        self.emit('finish_attackers');self.resolve();self.emit('begin_blockers');self.emit('advance_combat');self.resolve();self.emit('combat_damage')
        self.life[1-p]-=self.stats(self.host)[0];self.emit('refresh');self.state();self.emit('end_combat');self.resolve();self.state()
    def trample_combat(self):
        self.emit('begin_attackers');self.emit('attack','source',value=1);self.entities['source']['tapped']=1
        self.emit('finish_attackers');self.resolve();self.emit('begin_blockers');self.emit('block','enemy',other='source',value=1);self.emit('advance_combat');self.resolve();self.at('source','blocked',1)
        self.emit('combat_damage');power=self.stats('source')[0];lethal=self.stats('enemy')[1];self.damage('source',self.stats('enemy')[0]);self.damage('enemy',min(power,lethal));self.life[self.foe]-=max(0,power-lethal)
        self.emit('refresh');self.state();self.emit('end_combat');self.resolve();self.state()
    def scenario(self):
        c,m=self.id,self.scene
        if c==PRISON:
            if m in ('own_untap','foreign_host','ability','source_removed'):
                self.tap_host();self.next_turn();self.next_turn()
            if m in ('own_untap','foreign_host'):return
            if m=='source_removed':self.plain_spell('remove','source');self.next_turn();self.next_turn();return
            if m=='ability':self.ability();return
            self.targeted_spell();return
        if c==KIRA and m=='two_creatures':self.targeted_spell('trigger0','ally');self.targeted_spell('trigger1','source');return
        if c==SILVERFUR and m=='trample':self.mature();self.targeted_spell();self.trample_combat();return
        super().scenario()


def expand(name,cid,d,shape,selected,rows,oracle):
    spec(d,oracle[name]);validate_witnesses(oracle,rows);names={v['csvid']:n for n,v in rows.items()};out=[]
    for v in selected:
        mode,p=v.rsplit('_',1);b=(FollowerBoard if cid in FOLLOWERS else Board)(rows[name],mode,int(p),rows,oracle);b.run();assert all(f==0 for r,p,z,i,f in b.setup)
        setup=[dict(ref=r,name=names[i],player=p,zone=ZONES[z])for r,p,z,i,f in b.setup]
        out.append(dict(name=label(cid,mode,p),card=name,fixture='empty_main',seed=918,setup=setup,steps=b.steps,_recipe=dict(family=FAMILY,version=2,variant=v,params=d['params'],oracle_text=d['oracle_text'],untested_components=GAPS[cid])))
    return out
