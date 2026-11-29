"""Paid Enchant-player continuous rules through actual gameplay actions."""
from pathlib import Path
from functools import lru_cache
import json
from recipes import COLORS
from counter_condition_recurrence_recipes import exact
from aura_damage_and_lifecycle_riders_recipes import Board as AuraBoard
from activated_pump_discard_counter_costs_recipes import ZERO
FAMILY='player_aura_static_rule_receipts'
PROFILE=Path(__file__).with_name('data')/'player_aura_static_rule_receipts_wave9_profiles.json'
BLOOD,HOLD,EXHAUST,HUNT,SPLENDOR=12156,11914,12158,11918,17194
CONTROL_VARIANTS={BLOOD:('player_damage_0',),HOLD:('player_stats_1',),EXHAUST:('second_cast_1',),HUNT:('required_attack_0',),SPLENDOR:('forbidden_tome_1',)}
EARLY_MODES={cid:tuple(v.rsplit('_',1)[0]for v in vs)for cid,vs in CONTROL_VARIANTS.items()}

COMMON=('countered','unfunded','short','wrong_color','remove_aura','replay','self_player')
MODES={
 BLOOD:('player_damage',*COMMON,'other_player','creature_damage','combat','foreign_source','two_copies','life_loss'),
 HOLD:('player_stats',*COMMON,'growth','zero_toughness','indestructible_zero','later_creature','two_copies','change_control'),
 EXHAUST:('second_cast',*COMMON,'first_allowed','other_player','countered_first','next_turn','before_entry','land_not_spell','failed_not_cast'),
 HUNT:('required_attack',*COMMON,'other_player','two_eligible','one_omitted','tapped_exempt','defender_exempt','fresh_exempt','fresh_haste'),
 SPLENDOR:('forbidden_tome',*COMMON,'other_player','mana_exception','creature_mana_lost','loyalty_exception','flying_lost','growth','later_creature')}

MODELS={BLOOD:'enchanted_player_damage_double_replacement',HOLD:'enchanted_player_all_creatures_minus1_minus1',EXHAUST:'enchanted_player_one_actual_cast_per_turn',HUNT:'enchanted_player_all_able_creatures_required_attack',SPLENDOR:'enchanted_player_creatures_base1_1_lose_abilities_activation_exceptions'}
WITNESSES=frozenset(('Control Magic', 'Counterspell', 'Curse of Bloodletting', "Curse of Death's Hold", 'Darksteel Myr', 'Divination', 'Elvish Mystic', 'Forest', 'Giant Growth', 'Grizzly Bears', 'Hill Giant', 'Island', 'Jace Beleren', 'Jayemdae Tome', 'Millstone', 'Mountain', 'Naturalize', 'Plains', 'Raging Goblin', 'Shock', 'Sign in Blood', 'Sol Ring', 'Spined Wurm', 'Squire', 'Suntail Hawk', 'Swamp', 'Think Twice', 'Twiddle', 'Wall of Stone'))
GAPS=(
 'A diagnostic one-per-card control proves only its declared real paid effect. Complete pilot acceptance requires separate printed player scope, source removal, history, combat, activation and exception boundaries.',
 'All positive noninstant casts occur on their actual controller main turn. Both initial wallets clear; actual scheduled turns/untap/upkeep establish histories and reset casts. No counter, history, controller, ability, color or attack-state setter is emitted.',
 'Raw callbacks and direct mode0 can bypass general legality. Global restrictions are exercised with real funded targetless cast/activation rejection and physical hand/pool/tap/stack receipts; a source query alone never certifies all legality or an unexecuted suffix.',
 'Partial prevention/replacement ordering, copy-without-cast corner cases, multiplayer and extra-combat permutations are explicit separate observation limits. No arbitrary AI preference, strict unused choice, protocol or observer sentinel is a known rule failure.',
 'Required attacks use real production requirement dispatch and declaration completion, with real aging/tap/Defender/Haste histories. No invented priority or attack/sickness flag bypass.',
 'Mana and loyalty exceptions require real normal activations; creature mana abilities already lost by the creature clause are not restored by a player-level exception. Pure-artifact mana and noncreature loyalty are distinct full-pilot controls.')
@lru_cache(None)
def profiles():return json.loads(PROFILE.read_text(encoding='utf8'))
def classify(record,csvid):
    if type(csvid)is not int or csvid not in MODES or record.get('layout')!='normal':raise ValueError('reviewed whole normal player Aura required')
    return dict(csvid=csvid,printed_cost=record['mana_cost'],model=MODELS[csvid])
def variants(shape):return[f'{m}_{p}'for p in(0,1)for m in MODES[shape['csvid']]]
def validate_variants(shape,chosen):
    if type(chosen)is not list or not chosen or any(type(v)is not str for v in chosen)or len(set(chosen))!=len(chosen)or set(chosen)-set(variants(shape)):raise ValueError('distinct reviewed variants required')
def spec(d,record):
    pin=profiles()['sources'].get(record.get('name'))
    if not pin or not exact(pin['oracle'],record):raise ValueError('whole pinned Oracle required')
    shape=classify(record,pin['registry']['csvid'])
    if d.get('family')!=FAMILY or type(d.get('version'))is not int or d['version']!=2 or not exact(d.get('params'),shape)or d.get('oracle_text')!=record['oracle_text']:raise ValueError('exact typed declaration required')
    validate_variants(shape,d.get('variants'));return dict(shape,family=FAMILY)
def validate_witnesses(oracle,rows):
    data=profiles()
    if set(data)!={'sources','witnesses'}or set(data['witnesses'])!=WITNESSES or{v['registry']['csvid']for v in data['sources'].values()}!=set(MODES):raise ValueError('exact profile population required')
    for group,pins in data.items():
        for n,v in pins.items():
            if not exact(oracle.get(n),v['oracle'])or not exact(rows.get(n),v['registry']):raise ValueError('Oracle/registry changed:'+n)
            if oracle[n]['layout']!='normal'or rows[n]['kind']!='card'or rows[n]['handler']in(None,'NULL','0'):raise ValueError('normal implemented card required')
            if group=='sources'and rows[n]['handler']in('card_dummy','manalinkeh_card_dummy'):raise ValueError('substantive primary required')
def expand(name,csvid,declaration,shape,chosen,rows,oracle):
    validate_witnesses(oracle,rows);validate_variants(shape,chosen)
    if type(csvid)is not int or csvid!=shape['csvid']or profiles()['sources'][name]['registry']['csvid']!=csvid:raise ValueError('exact source identity required')
    out=[]
    for v in chosen:
        mode,p=v.rsplit('_',1);b=Board(rows[name],int(p),mode,rows,oracle);b.run()
        out.append(dict(name=f'PlayerAuraStaticRuleReceiptsRecipe_{csvid}_{v}',card=name,fixture='empty_main',seed=9021,setup=b.setup,steps=b.steps,
          _recipe=dict(family=FAMILY,version=2,variant=v,params=declaration['params'],oracle_text=declaration['oracle_text'],untested_components=list(GAPS))))
    return out

class ControlBoard(AuraBoard):
    def __init__(self,*a):
        super().__init__(*a);self.enchanted_player=self.foe
    def witnesses(self):
        p,q=self.owner,self.foe
        self.add('subject','Grizzly Bears',q);self.add('caster_creature','Spined Wurm',p)
        if self.id==BLOOD:self.add('hit','Shock',p,'hand')
        if self.id==EXHAUST:
            self.add('first','Divination',q,'hand');self.add('second','Divination',q,'hand')
        if self.id==SPLENDOR:self.add('tome','Jayemdae Tome',q)
        for seat in(0,1):
            for i,n in enumerate(('Forest','Island','Mountain','Plains','Swamp','Forest','Island','Mountain','Plains','Swamp','Forest','Island','Mountain','Plains','Swamp','Forest')):self.add(f'library{seat}_{i}',n,seat,'library')
    def affected(self,r):return self.live('source')and self.objects[r]['player']==self.enchanted_player
    def stat(self,r,prop):
        base=1 if self.id==SPLENDOR and self.affected(r)else int(self.oracle[self.objects[r]['name']][prop])
        return base+self.plus.get(r,0)-self.minus.get(r,0)+self.temp.get(r,[0,0])[int(prop=='toughness')]-(1 if self.id==HOLD and self.affected(r)else 0)
    def packet(self,target,n,source,*,combat=False):
        if self.id==BLOOD and self.live('source')and isinstance(target,int)and target==self.enchanted_player:n*=2
        super().packet(target,n,source,combat=combat)
    def pending(self,ref,*,response=False,target=None):
        if ref=='source':
            self.pool(self.owner,self.price(ref),fund=True);self.emit('choose_player',player=self.owner,value=self.enchanted_player);self.emit('cast_response'if response else'cast',ref,value=1);self.mana[self.owner]=ZERO.copy();self.choices();self.emit('assert_stack',value=2 if response else 1);self.pool(self.owner)
        else:super().pending(ref,response=response,target=target)
    def state(self):
        for r,o in self.objects.items():
            if self.live(r):self.emit('require_card',r,prop='in_play',value=1);self.emit('require_card',r,prop='csvid',value=self.rows[o['name']]['csvid'])
        super().state()
    def attach_source(self):self.cast('source','battlefield');self.attached='player';self.state()
    def go(self,p,**kw):
        assert p==1-self.active and all(x==ZERO for x in self.mana)
        self.emit('advance_scheduled_turn',value=p);self.emit('untap_step',player=p);self.emit('upkeep_step',player=p);self.choices();self.emit('assert_stack',value=0);self.emit('turn',player=p,value=0);self.active=p;self.temp.clear();self.marks.clear()
        for r,o in self.objects.items():
            if self.live(r)and o['player']==p:self.tapped[r]=False
        self.deaths()
    def draw_cards(self,p,n):
        library=[r for r,o in self.objects.items()if o['player']==p and o['zone']=='library'];assert len(library)>=n
        for r in library[:n]:self.move(r,'hand')
    def damage_receipts(self):
        for r in self.objects:
            if self.live(r)and self.creature(r):self.observe(r,'damage',self.marks.get(r,0))
    def run(self):
        self.emit('turn',player=self.owner,value=0);self.emit('present_ai_dialogs',value=1)
        for p in(0,1):self.pool(p,ZERO,fund=True)
        self.state();self.age_for(self.owner);self.attach_source()
        if self.id==BLOOD:
            self.pool(self.owner,self.price('hit'),fund=True);self.emit('choose_player',player=self.owner,value=self.enchanted_player);self.emit('cast','hit',value=1);self.mana[self.owner]=ZERO.copy();self.choices();self.emit('assert_stack',value=1);self.pool(self.owner);self.settle();self.move('hit','graveyard');self.packet(self.enchanted_player,2,'hit');self.state()
        if self.id==EXHAUST:
            p=self.enchanted_player;self.go(p);self.cast('first','graveyard');self.draw_cards(p,2);self.state()
            self.pool(p,self.price('second'),fund=True);self.emit('cast','second',value=0);self.choices();self.state();self.observe('second','in_hand',1)
        if self.id==HUNT:
            p=self.enchanted_player;self.go(p);self.emit('begin_required_attackers');self.emit('can_finish_attackers',value=0);self.emit('attack','subject',value=1);self.tapped['subject']=True;self.emit('can_finish_attackers',value=1);self.emit('finish_attackers');self.choices();self.emit('begin_blockers');self.emit('advance_combat');self.choices();self.emit('combat_damage');self.emit('resolve');self.choices();self.packet(1-p,self.stat('subject','power'),'subject',combat=True);self.deaths();self.damage_receipts();self.emit('end_combat');self.state()
        if self.id==SPLENDOR:
            p=self.enchanted_player;self.go(p);self.pool(p,[4,0,0,0,0,0],fund=True);self.emit('activate','tome',value=0);self.choices();self.state()


class Board(ControlBoard):
    """Independent Oracle ledger; actual native actions create every history."""
    def __init__(self,*args):
        super().__init__(*args)
        if self.mode=='self_player':self.enchanted_player=self.owner
        self.original_players={r:o['player']for r,o in self.objects.items()}
        self.doublers=1
    def witnesses(self):
        super().witnesses()
        m,p,q=self.mode,self.owner,self.foe
        if m in EARLY_MODES[self.id]:return
        # Setup ownership and controller facts are recorded together, before play.
        if m=='self_player':
            for r in('subject','caster_creature'):
                seat=p if r=='subject'else q
                self.objects[r]['player']=seat
                next(o for o in self.setup if o['ref']==r)['player']=seat
            for r in('first','second','tome'):
                if r in self.objects:
                    self.objects[r]['player']=p;next(o for o in self.setup if o['ref']==r)['player']=p
        if m=='remove_aura':self.add('removal','Naturalize',p,'hand')
        if m=='two_copies':self.add('source2',self.name,p,'hand')
        if m=='growth':self.add('growth','Giant Growth',p,'hand')
        if m=='later_creature':self.add('later','Grizzly Bears',q,'hand')
        if self.id==BLOOD:
            if m=='foreign_source':self.objects['hit']['player']=q;next(o for o in self.setup if o['ref']=='hit')['player']=q
            if m=='life_loss':self.add('loss','Sign in Blood',p,'hand')
        if self.id==HOLD:
            if m in('zero_toughness','indestructible_zero'):
                n='Suntail Hawk'if m=='zero_toughness'else'Darksteel Myr'
                self.objects['subject']['name']=n;next(o for o in self.setup if o['ref']=='subject')['name']=n
            if m=='two_copies':
                self.objects['subject']['name']='Hill Giant';next(o for o in self.setup if o['ref']=='subject')['name']='Hill Giant'
            if m=='change_control':self.add('control','Control Magic',p,'hand')
        if self.id==EXHAUST:
            if m=='countered_first':self.add('counter_first','Counterspell',p,'hand')
            if m=='before_entry':
                self.add('instant_first','Think Twice',q,'hand')
                self.objects['second']['name']='Think Twice';next(o for o in self.setup if o['ref']=='second')['name']='Think Twice'
            if m=='land_not_spell':self.add('land','Forest',q,'hand')
            if m=='other_player':
                for r in('first','second'):
                    self.objects[r]['player']=p;next(o for o in self.setup if o['ref']==r)['player']=p
        if self.id==HUNT:
            if m in('two_eligible','one_omitted'):self.add('subject2','Squire',q)
            if m=='tapped_exempt':self.add('tap','Twiddle',p,'hand')
            if m=='defender_exempt':
                self.objects['subject']['name']='Wall of Stone';next(o for o in self.setup if o['ref']=='subject')['name']='Wall of Stone'
            if m in('fresh_exempt','fresh_haste'):
                self.objects['subject']['zone']='hand';next(o for o in self.setup if o['ref']=='subject')['zone']='hand'
                if m=='fresh_haste':self.objects['subject']['name']='Raging Goblin';next(o for o in self.setup if o['ref']=='subject')['name']='Raging Goblin'
        if self.id==SPLENDOR:
            if m=='other_player':
                self.objects['tome']['player']=p;next(o for o in self.setup if o['ref']=='tome')['player']=p
            if m=='mana_exception':self.add('ring','Sol Ring',q,'hand');self.add('sink','Millstone',q,'hand')
            if m=='creature_mana_lost':self.add('elf','Elvish Mystic',q)
            if m=='loyalty_exception':self.add('jace','Jace Beleren',q,'hand')
            if m=='flying_lost':
                self.objects['subject']['name']='Suntail Hawk';next(o for o in self.setup if o['ref']=='subject')['name']='Suntail Hawk'
                self.objects['caster_creature']['name']='Squire';next(o for o in self.setup if o['ref']=='caster_creature')['name']='Squire'
    def packet(self,target,n,source,*,combat=False):
        if self.id==BLOOD and self.live('source')and isinstance(target,int)and target==self.enchanted_player:n*=2**(self.doublers-1)
        super().packet(target,n,source,combat=combat)
    def stat(self,r,prop):
        result=super().stat(r,prop)
        if self.id==HOLD and self.affected(r)and self.live('source2')if'source2'in self.objects else False:result-=1
        return result
    def prepare(self):
        self.emit('turn',player=self.owner,value=0);self.emit('present_ai_dialogs',value=1)
        for p in(0,1):self.pool(p,ZERO,fund=True)
        self.state();self.age_for(self.owner)
    def attach_source(self):
        if self.mode in EARLY_MODES[self.id]:return super().attach_source()
        self.cast('source','battlefield');self.attached='player';self.deaths();self.state()
    def cast_player_spell(self,ref,p,*,draw=0,loss=0):
        actor=self.objects[ref]['player'];self.pool(actor,self.price(ref),fund=True);self.emit('choose_player',player=actor,value=p);self.emit('cast',ref,value=1);self.mana[actor]=ZERO.copy();self.choices();self.emit('assert_stack',value=1);self.pool(actor);self.settle();self.move(ref,'graveyard')
        if draw:self.draw_cards(p,draw)
        if loss:self.life[p]-=loss
    def hit(self,p=None):
        if p is None:p=self.enchanted_player
        self.cast_player_spell('hit',p);self.packet(p,2,'hit');self.state()
    def second_aura(self):
        self.pool(self.owner,self.price('source2'),fund=True);self.emit('choose_player',player=self.owner,value=self.enchanted_player);self.emit('cast','source2',value=1);self.mana[self.owner]=ZERO.copy();self.choices();self.emit('assert_stack',value=1);self.pool(self.owner);self.settle();self.move('source2','battlefield');self.doublers=2;self.deaths();self.state()
    def replay_action(self,fn):
        from copy import deepcopy
        keys=('objects','life','mana','tapped','attached','minus','plus','marks','temp','damage_history','active','enchanted_player','doublers','original_players')
        self.emit('capture');self.emit('record_state');saved=deepcopy({k:getattr(self,k)for k in keys})
        fn();self.emit('restore');self.emit('assert_recorded_state')
        for k,v in deepcopy(saved).items():setattr(self,k,v)
        fn()
    def divination(self,ref='first'):
        p=self.objects[ref]['player'];self.cast(ref,'graveyard');self.draw_cards(p,2);self.state()
    def deny_cast(self,ref='second'):
        p=self.objects[ref]['player'];self.pool(p,self.price(ref),fund=True);self.emit('cast',ref,value=0);self.choices();self.state();self.observe(ref,'in_hand',1)
    def tome(self,allowed):
        p=self.objects['tome']['player'];self.pool(p,[4,0,0,0,0,0],fund=True);self.emit('activate','tome',value=int(allowed));self.choices()
        if allowed:
            self.mana[p]=ZERO.copy();self.tapped['tome']=True;self.emit('assert_stack',value=1);self.pool(p);self.settle();self.draw_cards(p,1)
        self.state()
    def required(self,attackers,*,mandatory=True,blocked=False,omit=False):
        p=self.active;self.emit('begin_required_attackers');self.emit('can_finish_attackers',value=int(not mandatory))
        for i,r in enumerate(attackers):
            self.emit('attack',r,value=1);self.tapped[r]=True
            if omit and i==0:self.emit('can_finish_attackers',value=0)
        self.emit('can_finish_attackers',value=1);self.emit('finish_attackers');self.choices();self.emit('begin_blockers')
        if blocked:self.emit('block','caster_creature',other=attackers[0],value=1)
        self.emit('advance_combat');self.choices();self.emit('combat_damage');self.emit('resolve');self.choices()
        if blocked:
            a=attackers[0];b='caster_creature';self.packet(b,self.stat(a,'power'),a,combat=True);self.packet(a,self.stat(b,'power'),b,combat=True)
        else:
            for a in attackers:self.packet(1-p,self.stat(a,'power'),a,combat=True)
        self.deaths();self.damage_receipts();self.emit('end_combat');self.state()
    def run(self):
        if self.mode in EARLY_MODES[self.id]:return super().run()
        self.prepare();m,p,q=self.mode,self.owner,self.enchanted_player
        if m in('unfunded','short','wrong_color'):
            fee=self.price('source');cost=fee.copy()
            if m=='unfunded':cost=ZERO.copy()
            elif m=='short':cost[next(i for i,x in enumerate(cost)if x)]-=1
            else:cost[0]+=sum(cost[1:]);cost[1:]=[0]*5
            self.pool(p,cost,fund=True);self.emit('cast','source',value=0);self.choices();self.state();self.observe('source','in_hand',1);return
        if m=='countered':self.countered();self.state();return
        if self.id==EXHAUST and m=='before_entry':
            self.pending('source');self.emit('announce_spell','source');self.pending('instant_first',response=True);self.emit('resolve_response');self.move('instant_first','graveyard');self.draw_cards(q,1);self.choices();self.emit('assert_stack',value=0);self.settle();self.move('source','battlefield');self.attached='player';self.state();self.deny_cast();return
        self.attach_source();self.deaths()
        if self.id==BLOOD:
            if m=='remove_aura':self.remove_aura();self.hit()
            elif m=='two_copies':self.second_aura();self.hit()
            elif m=='creature_damage':self.shock('subject')
            elif m=='life_loss':self.cast_player_spell('loss',q,draw=2,loss=2);self.state()
            elif m=='combat':
                self.go(q);self.required(['subject'],mandatory=False)
            elif m=='other_player':self.hit(1-q)
            elif m=='replay':self.replay_action(self.hit)
            else:self.hit()
        elif self.id==HOLD:
            if m=='remove_aura':self.remove_aura()
            elif m=='two_copies':self.second_aura()
            elif m=='growth':self.cast('growth','graveyard',target='subject');self.temp['subject']=[3,3];self.state();self.go(q);self.state()
            elif m=='later_creature':self.go(q);self.cast('later','battlefield');self.state()
            elif m=='change_control':
                self.cast('control','battlefield',target='subject');self.objects['subject']['player']=p;self.emit('bind_permanent','subject',player=p,index=-1,value=self.rows[self.objects['subject']['name']]['csvid']);self.state()
            elif m=='replay':self.replay_action(lambda:self.go(q));self.state()
            else:self.state()
        elif self.id==EXHAUST:
            if m=='self_player':self.deny_cast();return
            target=self.objects['first']['player']
            if self.active!=target:self.go(target)
            if m=='first_allowed':self.divination();return
            if m=='failed_not_cast':
                self.pool(target,ZERO,fund=True);self.emit('cast','first',value=0);self.choices();self.state();self.divination();return
            if m=='land_not_spell':self.emit('play_land','land',value=1);self.move('land','battlefield');self.state();self.divination();return
            if m=='countered_first':
                self.pending('first');self.emit('announce_spell','first');self.pending('counter_first',response=True);self.emit('resolve_response');self.move('first','graveyard');self.move('counter_first','graveyard');self.choices();self.emit('assert_stack',value=0);self.state();self.deny_cast();return
            if m=='other_player':self.divination();self.divination('second');return
            self.divination()
            if m=='remove_aura':self.remove_aura();self.divination('second')
            elif m=='next_turn':self.go(p);self.go(q);self.divination('second')
            elif m=='replay':self.replay_action(self.deny_cast)
            else:self.deny_cast()
        elif self.id==HUNT:
            if m=='remove_aura':self.remove_aura()
            if m=='other_player':self.required(['caster_creature'],mandatory=False);return
            if self.active!=q:self.go(q)
            if m in('fresh_exempt','fresh_haste'):self.cast('subject','battlefield');self.state()
            if m=='tapped_exempt':
                self.pending('tap',target='subject');self.emit('choose_dialog',player=p,value=0);self.settle();self.move('tap','graveyard');self.tapped['subject']=True;self.state()
            exempt=m in('tapped_exempt','defender_exempt','fresh_exempt')
            attackers=[]if exempt else ['subject']+(['subject2']if m in('two_eligible','one_omitted')else[])
            action=lambda:self.required(attackers,mandatory=not(exempt or m=='remove_aura'),omit=m=='one_omitted')
            if m=='replay':self.replay_action(action)
            else:action()
        elif self.id==SPLENDOR:
            if m=='remove_aura':self.remove_aura();self.go(q);self.tome(True)
            elif m=='other_player':self.tome(True)
            elif m=='mana_exception':
                self.go(q);self.cast('ring','battlefield');self.emit('activate','ring',value=1);self.tapped['ring']=True;self.mana[q]=[2,0,0,0,0,0];self.choices();self.emit('assert_stack',value=0);self.pool(q)
                # Consume the actual produced mana without refilling the wallet.
                self.emit('cast','sink',value=1);self.mana[q]=ZERO.copy();self.choices();self.emit('assert_stack',value=1);self.pool(q);self.settle();self.move('sink','battlefield');self.state()
            elif m=='creature_mana_lost':self.go(q);self.emit('activate','elf',value=0);self.choices();self.state()
            elif m=='loyalty_exception':
                self.go(q);self.cast('jace','battlefield');self.count('jace',3,'loyalty');self.emit('choose_dialog',player=q,value=0);self.emit('activate','jace',value=1);self.choices();self.count('jace',5,'loyalty');self.emit('assert_stack',value=1);self.settle();self.draw_cards(0,1);self.draw_cards(1,1);self.state();self.count('jace',5,'loyalty')
            elif m=='flying_lost':self.go(q);self.required(['subject'],mandatory=False,blocked=True)
            elif m=='growth':self.cast('growth','graveyard',target='subject');self.temp['subject']=[3,3];self.state();self.go(q);self.state()
            elif m=='later_creature':self.go(q);self.cast('later','battlefield');self.state()
            elif m=='replay':self.go(q);self.replay_action(lambda:self.tome(False))
            else:
                if self.active!=q:self.go(q)
                self.tome(False)
