"""Paid Aura resource triggers: real causal actions, ownership and exact ledgers."""
from pathlib import Path
from functools import lru_cache
import json
from recipes import COLORS
from counter_condition_recurrence_recipes import exact
from aura_damage_and_lifecycle_riders_recipes import Board as AuraBoard
from activated_pump_discard_counter_costs_recipes import ZERO
FAMILY='aura_life_and_card_trigger_receipts'
PROFILE=Path(__file__).with_name('data')/'aura_life_and_card_trigger_receipts_wave9_profiles.json'
WISH,FRUIT,HARVEST,SUNBOND,WARD,DOSE,LEAK,PIERCED=12936,14557,11710,13817,18377,11648,190,11919
CONTROL_VARIANTS={WISH:('dies_0',),FRUIT:('dies_1',),HARVEST:('dies_0',),SUNBOND:('gain_1',),WARD:('artifact_leave_0',),DOSE:('upkeep_1',),LEAK:('unpaid_1',),PIERCED:('player_upkeep_0',)}
MODES={cid:tuple(v.rsplit('_',1)[0]for v in vs)for cid,vs in CONTROL_VARIANTS.items()}
MODELS={WISH:'own_creature_death_LKI_power_target_loss_Aura_owner_gain',FRUIT:'creature_death_LKI_toughness_Aura_owner_life_exact_draw',HARVEST:'artifact_grave_Aura_owner_gain6',SUNBOND:'recipient_controller_life_gain_to_permanent_plus1_counters',WARD:'permanent_hexproof_historic_leave_Aura_owner_draw2',DOSE:'artifact_or_creature_skip_untap_controller_upkeep_loss1',LEAK:'enchantment_controller_upkeep_optional_mana_prevents_damage2',PIERCED:'enchanted_player_upkeep_player_or_controlled_PW_damage1'}
MINION,ARTIFACT_CURSE,THIRST=1916,932,12160
MODELS.update({MINION:'creature_controller_upkeep_optional_mana_prevents_damage2',ARTIFACT_CURSE:'artifact_controller_upkeep_damage2_or_real_sacrifice',THIRST:'enchanted_player_upkeep_all_attached_Curse_count_damage'})
CONTROL_VARIANTS.update({MINION:('pay2_0',),ARTIFACT_CURSE:('take_damage_0',),THIRST:('two_1',)})
WITNESSES=frozenset(('Boomerang', 'Claws of Gix', 'Counterspell', "Curse of Death's Hold", 'Darksteel Relic', 'Fall of the Thran', 'Forest', 'Giant Growth', 'Grizzly Bears', 'Healing Salve', 'Hill Giant', 'Holy Strength', 'Isamaru, Hound of Konda', 'Island', 'Jace Beleren', 'Millstone', 'Mountain', 'Murder', 'Naturalize', 'Plains', 'Revoke Existence', 'Scaled Wurm', 'Shatter', 'Shatterstorm', 'Shock', 'Sign in Blood', 'Sol Ring', 'Spined Wurm', 'Squire', 'Stonework Puma', 'Swamp', 'Swords to Plowshares', 'Twiddle', "Urza's Armor"))
GAPS=(
 'A diagnostic single control proves its declared paid causal receipt only; full pilot acceptance additionally requires all independent printed type/target/payment/ownership/lifecycle clauses and counterfactual controls.',
 'Every positive noninstant cast is on its actual controller main turn. Both seeded pools clear before exact costs, real turn/untap/upkeep require zero pools, and no history/life/counter/attachment/type/callback setter is emitted.',
 'No generic TYPE_CREATURE target helper substitutes for card-specific Aura target predicates. Negative Aura admission must isolate its actual native Enchantment callback; genuine errors stop before unexecuted tails.',
 'Optional mana/dialog paths use only actual offered inputs. AI payment/sacrifice preferences and a missing zero-effect target offer are not known rule failures. Human resolving-payment input order waits calibration.',
 'Historic is independently printed Artifact/Legendary/Saga membership and actual departure draw, never an invented raw flag. Real Saga entry effects must be accounted for; no later chapter scheduling is simulated.',
 'Triggered Aura/recipient ownership is distinct from foreign granted activated execution. No actor override or nonexistent bridge is claimed. Exact life loss versus damage/prevention, LKI and drawn identities follow pinned Oracle, not measured output.')
@lru_cache(None)
def profiles():return json.loads(PROFILE.read_text(encoding='utf8'))
def classify(record,csvid):
    if type(csvid)is not int or csvid not in MODES or record.get('layout')!='normal':raise ValueError('reviewed whole normal trigger Aura required')
    return dict(csvid=csvid,printed_cost=record['mana_cost'],model=MODELS[csvid])
def variants(shape):
    cid=shape['csvid'];return[f'{mode}_{p}'for p in(0,1)for mode in MODES[cid]if not(p==1 and ((cid in(LEAK,MINION)and mode in('pay1','pay2','pay3','decline'))or(cid==HARVEST and mode=='sacrifice')))]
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
            if (oracle[n]['layout']!='normal'and not(group=='witnesses'and n=='Fall of the Thran'and oracle[n]['layout']=='saga'))or rows[n]['kind']!='card'or rows[n]['handler']in(None,'NULL','0'):raise ValueError('normal implemented card required')
            if group=='sources'and rows[n]['handler']in('card_dummy','manalinkeh_card_dummy'):raise ValueError('substantive primary required')
def expand(name,csvid,declaration,shape,chosen,rows,oracle):
    validate_witnesses(oracle,rows);validate_variants(shape,chosen)
    if type(csvid)is not int or csvid!=shape['csvid']or profiles()['sources'][name]['registry']['csvid']!=csvid:raise ValueError('exact source identity required')
    out=[]
    for v in chosen:
        mode,p=v.rsplit('_',1);b=Board(rows[name],int(p),mode,rows,oracle);b.run()
        out.append(dict(name=f'AuraLifeAndCardTriggerReceiptsRecipe_{csvid}_{v}',card=name,fixture='empty_main',seed=9020,setup=b.setup,steps=b.steps,
          _recipe=dict(family=FAMILY,version=2,variant=v,params=declaration['params'],oracle_text=declaration['oracle_text'],untested_components=list(GAPS))))
    return out

class ControlBoard(AuraBoard):
    def __init__(self,*a):
        self.host_prepared=False;self.enchanted_player=None
        super().__init__(*a)
        if self.id==PIERCED:self.enchanted_player=self.foe
    def witnesses(self):
        p,q=self.owner,self.foe
        if self.id!=PIERCED:
            host='Hill Giant'if self.id==WISH else'Sol Ring'if self.id in(HARVEST,WARD)else'Holy Strength'if self.id==LEAK else'Grizzly Bears'
            self.add('host',host,p,'hand'if self.id==LEAK else'battlefield')
        self.add('other','Spined Wurm',p);self.add('away','Squire',q)
        if self.id in(WISH,FRUIT):self.add('kill','Murder',p,'hand')
        if self.id==HARVEST:self.add('kill','Shatter',p,'hand')
        if self.id==WARD:self.add('bounce','Boomerang',p,'hand')
        if self.id==SUNBOND:self.add('heal','Healing Salve',p,'hand')
        if self.id==DOSE:self.add('tap','Twiddle',p,'hand')
        if self.id==LEAK:self.add('recipient','Grizzly Bears',p)
        for seat in(0,1):
            for i,n in enumerate(('Forest','Island','Mountain','Plains','Swamp','Forest','Island','Mountain','Plains','Swamp','Forest','Island','Mountain','Plains','Swamp','Forest')):self.add(f'library{seat}_{i}',n,seat,'library')
    def bonus(self,r):
        b=super().bonus(r)
        if self.id==LEAK and r=='recipient'and self.host_prepared and self.live('host'):b=[b[0]+1,b[1]+2]
        return b
    def state(self):
        for r,o in self.objects.items():
            if self.live(r):
                self.emit('require_card',r,prop='in_play',value=1);self.emit('require_card',r,prop='csvid',value=self.rows[o['name']]['csvid'])
        super().state()
    def draw_cards(self,p,n):
        library=[r for r,o in self.objects.items()if o['player']==p and o['zone']=='library'];assert len(library)>=n
        for r in library[:n]:self.move(r,'hand')
    def gain(self,p,n):
        self.life[p]+=n
        if self.id==SUNBOND and self.enhanced('host')and self.objects['host']['player']==p:self.plus['host']=self.plus.get('host',0)+n
    def remove_from_field(self,ref,zone,*,death=False):
        attached=ref=='host'and self.enhanced('host')
        power=self.stat(ref,'power')if attached and death and self.id==WISH else 0
        toughness=self.stat(ref,'toughness')if attached and death and self.id==FRUIT else 0
        historic=attached and self.id==WARD and any(t in self.oracle[self.objects[ref]['name']]['type_line']for t in('Artifact','Legendary','Saga'))
        super().remove_from_field(ref,zone,death=death)
        if attached and death:
            if self.id==WISH:self.life[self.foe]-=max(0,power);self.gain(self.owner,max(0,power))
            if self.id==FRUIT:self.gain(self.owner,max(0,toughness));self.draw_cards(self.owner,max(0,toughness))
            if self.id==HARVEST:self.gain(self.owner,6)
        if historic:self.draw_cards(self.owner,2)
    def pending(self,ref,*,response=False,target=None):
        if ref=='source'and self.id==PIERCED:
            self.pool(self.owner,self.price(ref),fund=True);self.emit('choose_player',player=self.owner,value=self.enchanted_player)
            self.emit('cast_response'if response else'cast',ref,value=1);self.mana[self.owner]=ZERO.copy();self.choices();self.emit('assert_stack',value=2 if response else 1);self.pool(self.owner)
        else:super().pending(ref,response=response,target=target)
    def attach_source(self):
        self.cast('source','battlefield');self.attached='player'if self.id==PIERCED else'host';self.state()
    def go(self,p,**kw):
        assert p==1-self.active and all(x==ZERO for x in self.mana)
        saved=self.tapped.copy();self.emit('advance_turn');self.emit('untap_step',player=p)
        if self.live('source')and self.id==PIERCED and p==self.enchanted_player:self.emit('choose_player',player=self.owner,value=p)
        self.emit('upkeep_step',player=p);self.choices();self.emit('assert_stack',value=0);self.emit('turn',player=p,value=0);self.active=p;self.temp.clear();self.marks.clear()
        for r,o in self.objects.items():
            if self.live(r)and o['player']==p:self.tapped[r]=saved[r]if self.id==DOSE and r=='host'and self.enhanced('host')else False
        if self.live('source'):
            if self.id==PIERCED and p==self.enchanted_player:self.packet(p,1,'source')
            if self.id==DOSE and self.enhanced('host')and p==self.objects['host']['player']:self.life[p]-=1
            if self.id==LEAK and self.enhanced('host')and p==self.objects['host']['player']:self.packet(p,2,'source')
        self.deaths()
    def run(self):
        self.emit('turn',player=self.owner,value=0);self.emit('present_ai_dialogs',value=1)
        for p in(0,1):self.pool(p,ZERO,fund=True)
        self.age_for(self.owner)
        if self.id==LEAK:self.cast('host','battlefield',target='recipient');self.host_prepared=True;self.state()
        self.attach_source()
        if self.id in(WISH,FRUIT,HARVEST):
            self.pending('kill',target='host')
            if self.id==WISH:self.emit('choose_player',player=self.owner,value=self.foe)
            self.settle();self.move('kill','graveyard');self.remove_from_field('host','graveyard',death=True);self.state()
        if self.id==WARD:
            self.cast('bounce','graveyard',target='host');self.remove_from_field('host','hand');self.state()
        if self.id==SUNBOND:
            self.pool(self.owner,self.price('heal'),fund=True);self.emit('choose_dialog',player=self.owner,value=1);self.emit('choose_player',player=self.owner,value=self.owner)
            self.emit('cast','heal',value=1);self.mana[self.owner]=ZERO.copy();self.choices();self.emit('assert_stack',value=1);self.pool(self.owner);self.settle();self.move('heal','graveyard');self.gain(self.owner,3);self.state()
        if self.id==DOSE:
            self.pending('tap',target='host');self.emit('choose_dialog',player=self.owner,value=0);self.settle();self.move('tap','graveyard');self.tapped['host']=True;self.state();self.age_for(self.owner);self.state()
        if self.id==LEAK:self.age_for(self.owner);self.state()
        if self.id==PIERCED:self.go(self.enchanted_player);self.state()

COMMON=('remove_aura','host_bounce','countered','source_short','lost_target','replay')
MODES={
 WISH:('dies',*COMMON,'foreign_denied','growth_lki','small_power','self_player','prevented_loss','combat_death','exile_no_death'),
 FRUIT:('dies',*COMMON,'foreign','growth_lki','big_toughness','combat_death','exile_no_death','scope_denied'),
 HARVEST:('dies',*COMMON,'foreign','artifact_creature','combat_death','exile_no_death','scope_denied','sacrifice'),
 SUNBOND:('gain',*COMMON,'foreign_gain','aura_owner_gain','other_gain','second_gain','life_loss','damage_only','remove_keeps','combat','countered_heal','scope_denied'),
 WARD:('artifact_leave',*COMMON,'legendary_leave','saga_leave','nonhistoric_leave','foreign_leave','hexproof','own_target','removed_hexproof','historic_destroy','historic_exile','no_permanent'),
 DOSE:('upkeep',*COMMON,'foreign_upkeep','other_upkeep','second_upkeep','external_untap','artifact_mana','prevention_loss','scope_denied'),
 LEAK:('unpaid',*COMMON,'foreign','other_upkeep','second_upkeep','pay1','pay2','pay3','decline','prevented','scope_denied'),
 PIERCED:('player_upkeep','remove_aura','countered','source_short','replay','own_player','planeswalker','prevented_player','other_upkeep','two_upkeeps'),
}

class Board(ControlBoard):
    def __init__(self,*a):
        self.wish_target=None;self.loyalty=0;self.saga_lore=0
        super().__init__(*a)
        self.wish_target=self.owner if self.mode=='self_player'else self.foe
        if self.id==PIERCED and self.mode in('own_player','other_upkeep'):self.enchanted_player=self.owner
    def price(self,ref):
        # The shared positive-cost helper intentionally excludes zero. This
        # exact pinned witness really costs{0}; normal paid casting still runs.
        if self.oracle[self.objects[ref]['name']]['mana_cost']=='{0}':return ZERO.copy()
        return super().price(ref)
    def witnesses(self):
        super().witnesses();p,q,m=self.owner,self.foe,self.mode
        # The diagnostic scene's entire emission path remains exact.
        if m in tuple(v.rsplit('_',1)[0]for v in CONTROL_VARIANTS[self.id]):return
        def host(name=None,player=None,zone=None):
            old=self.objects['host'];change={k:v for k,v in(('name',name),('player',player),('zone',zone))if v is not None};old.update(change);next(x for x in self.setup if x['ref']=='host').update(change)
        def put(ref,name,who=p,zone='hand'):
            if ref not in self.objects:self.add(ref,name,who,zone)
        if m in('foreign','foreign_gain','aura_owner_gain','foreign_upkeep','foreign_leave','foreign_denied'):
            host(player=q)
            if self.id==LEAK:self.objects['recipient']['player']=q;next(x for x in self.setup if x['ref']=='recipient')['player']=q
        if m=='small_power':host(name='Squire')
        if m=='big_toughness':host(name='Scaled Wurm')
        if m=='combat_death':
            if self.id==HARVEST:host(name='Stonework Puma')
            self.objects['away']['name']='Scaled Wurm';next(x for x in self.setup if x['ref']=='away')['name']='Scaled Wurm'
        if self.id==HARVEST and m in('artifact_creature','exile_no_death'):host(name='Stonework Puma')
        if self.id==WARD:
            if m in('nonhistoric_leave','hexproof','own_target','removed_hexproof'):host(name='Grizzly Bears')
            if m=='legendary_leave':host(name='Isamaru, Hound of Konda',zone='hand')
            if m=='saga_leave':host(name='Fall of the Thran',zone='hand')
            if m=='foreign_leave':put('wipe','Shatterstorm')
            if m=='historic_destroy':put('kill','Shatter')
            if m=='historic_exile':put('exile','Revoke Existence')
            if m in('hexproof','removed_hexproof'):
                put('enemy_kill','Murder',q)
                for ref in('other','away'):
                    self.objects[ref]['zone']='hand';next(x for x in self.setup if x['ref']==ref)['zone']='hand'
        if m in('remove_aura','removed_hexproof','remove_keeps'):put('removal','Naturalize')
        if m=='host_bounce':put('bounce','Boomerang')
        if m=='lost_target':put('bounce','Boomerang',q)
        if m=='countered':put('counter','Counterspell',q)
        if m=='replay':pass
        if m=='growth_lki':put('growth','Giant Growth')
        if m=='exile_no_death':put('exile','Swords to Plowshares')
        if m in('foreign_gain','second_gain','remove_keeps'):put('heal2','Healing Salve',q if m=='foreign_gain'else p)
        if m=='life_loss':put('loss','Sign in Blood')
        if m=='damage_only':put('hit','Shock')
        if m=='countered_heal':put('counter','Counterspell',q)
        if m=='sacrifice':put('claw','Claws of Gix')
        if m=='external_untap':put('untap','Twiddle')
        if m=='artifact_mana':host(name='Sol Ring');put('millstone','Millstone')
        if m in('prevented_loss','prevention_loss','prevented','prevented_player'):put('player_armor',"Urza's Armor",q if m in('prevented_loss','prevented_player')else p)
        if m=='planeswalker':put('walker','Jace Beleren',q)
        if m in('pay1','pay2','pay3'):
            for i in range(3):put('pay'+str(i),'Mountain',p,'battlefield')
        if m=='source_short'and self.id==WARD:put('tap','Twiddle')
        if m in('scope_denied','foreign_denied','no_permanent'):
            if m=='scope_denied':host(name='Grizzly Bears'if self.id in(HARVEST,LEAK)else'Swamp',zone='battlefield')
            for ref in('other','away'):
                self.objects[ref]['zone']='hand';next(x for x in self.setup if x['ref']==ref)['zone']='hand'
            if m=='no_permanent':
                for ref,o in self.objects.items():
                    if o['zone']=='battlefield':o['zone']='hand';next(x for x in self.setup if x['ref']==ref)['zone']='hand'
    def state(self):
        super().state()
        if 'walker'in self.objects and self.live('walker'):self.count('walker',self.loyalty,'loyalty')
        if 'host'in self.objects and self.live('host')and self.objects['host']['name']=='Fall of the Thran':self.count('host',self.saga_lore,'lore')
    def replay_action(self,action):
        from copy import deepcopy
        names=('objects','life','mana','tapped','attached','minus','plus','marks','temp','damage_history','active','host_prepared','enchanted_player','player_armor','loyalty','saga_lore')
        saved=deepcopy({n:getattr(self,n)for n in names});self.emit('capture');self.emit('record_state');action();self.emit('restore');self.emit('assert_recorded_state')
        for n,v in deepcopy(saved).items():setattr(self,n,v)
        action()
    def remove_from_field(self,ref,zone,*,death=False):
        if self.id==WISH and ref=='host'and self.enhanced('host')and death:
            power=max(0,self.stat('host','power'));AuraBoard.remove_from_field(self,ref,zone,death=death);self.life[self.wish_target]-=power;self.gain(self.owner,power)
        else:super().remove_from_field(ref,zone,death=death)
    def prepare_host(self):
        for ref in('player_armor','walker'):
            if ref in self.objects:
                pl=self.objects[ref]['player']
                if self.active!=pl:self.go(pl)
                self.cast(ref,'battlefield')
                if ref=='player_armor':self.player_armor=pl
                else:self.loyalty=int(self.oracle['Jace Beleren']['loyalty'])
                self.state()
        if self.id!=PIERCED and self.objects['host']['zone']=='hand':
            pl=self.objects['host']['player']
            if self.active!=pl:self.go(pl)
            self.cast('host','battlefield',target='recipient'if self.id==LEAK else None)
            if self.id==LEAK:self.host_prepared=True
            if self.objects['host']['name']=='Fall of the Thran':
                # Real chapterI destroys all lands; this witness scene contains
                # no battlefield lands. No token or later-chapter shortcut.
                self.saga_lore=1
            self.state()
        if self.active!=self.owner:self.go(self.owner)
    def payment(self,p):
        if self.id!=LEAK or not self.enhanced('host')or p!=self.objects['host']['player']:return 0
        if self.owner==0:
            if self.mode=='decline':self.emit('choose_cancel_mana',player=p);return 0
            amount=int(self.mode[-1])if self.mode in('pay1','pay2','pay3')else 0
            self.emit('choose_x',player=p,value=amount)
            for i in range(amount):self.emit('choose_mana_source','pay'+str(i))
            return amount
        return 0
    def go(self,p,**kw):
        assert p==1-self.active and all(x==ZERO for x in self.mana)
        saved=self.tapped.copy();self.emit('advance_turn');self.emit('untap_step',player=p)
        if self.live('source')and self.id==PIERCED and p==self.enchanted_player:
            if self.mode=='planeswalker':self.emit('choose_target','walker',player=self.owner)
            else:self.emit('choose_player',player=self.owner,value=p)
        paid=self.payment(p)
        self.emit('upkeep_step',player=p);self.choices();self.emit('assert_stack',value=0);self.emit('turn',player=p,value=0);self.active=p;self.temp.clear();self.marks.clear()
        for r,o in self.objects.items():
            if self.live(r)and o['player']==p:self.tapped[r]=saved[r]if self.id==DOSE and r=='host'and self.enhanced('host')else False
        for i in range(paid):self.tapped['pay'+str(i)]=True
        if self.live('source'):
            if self.id==PIERCED and p==self.enchanted_player:
                if self.mode=='planeswalker':self.loyalty-=1
                else:self.packet(p,1,'source')
            if self.id==DOSE and self.enhanced('host')and p==self.objects['host']['player']:self.life[p]-=1
            if self.id==LEAK and self.enhanced('host')and p==self.objects['host']['player']:self.packet(p,max(0,2-paid),'source')
        self.deaths()
    def heal(self,ref='heal',target=None,*,countered=False):
        p=self.objects[ref]['player'];who=p if target is None else target
        self.pool(p,self.price(ref),fund=True);self.emit('choose_dialog',player=p,value=1);self.emit('choose_player',player=p,value=who);self.emit('cast',ref,value=1);self.mana[p]=ZERO.copy();self.choices();self.emit('assert_stack',value=1);self.pool(p)
        if countered:
            self.emit('announce_spell',ref);self.pending('counter',response=True);self.settle(response=True);self.move(ref,'graveyard');self.move('counter','graveyard');self.state();return
        self.settle();self.move(ref,'graveyard');self.gain(who,3);self.state()
    def kill_host(self):
        self.pending('kill',target='host')
        if self.id==WISH and self.enhanced('host'):self.emit('choose_player',player=self.owner,value=self.wish_target)
        self.settle();self.move('kill','graveyard');self.remove_from_field('host','graveyard',death=True);self.state()
    def combat(self,*,death=False):
        self.emit('begin_attackers');self.emit('attack','host',value=1);self.tapped['host']=True;self.emit('finish_attackers');self.choices();self.emit('begin_blockers')
        if death:self.emit('block','away',other='host',value=1)
        self.emit('advance_combat');self.choices()
        if death and self.id==WISH and self.enhanced('host'):self.emit('choose_player',player=self.owner,value=self.wish_target)
        self.emit('combat_damage');self.emit('resolve');self.choices()
        if death:self.packet('away',self.stat('host','power'),'host',combat=True);self.packet('host',self.stat('away','power'),'away',combat=True)
        else:self.packet(1-self.objects['host']['player'],self.stat('host','power'),'host',combat=True)
        self.deaths();self.damage_receipts();self.emit('end_combat');self.state()
    def effect(self):
        m=self.mode
        if self.id in(WISH,FRUIT,HARVEST):
            if m=='growth_lki':self.cast('growth','graveyard',target='host');self.temp['host']=[3,3];self.state()
            if m=='combat_death':self.combat(death=True);return
            if m=='exile_no_death':
                power=self.stat('host','power');self.cast('exile','graveyard',target='host');self.gain(self.objects['host']['player'],max(0,power));self.remove_from_field('host','exile');self.state();return
            if m=='sacrifice':
                self.cast('claw','battlefield');self.pool(self.owner,[1,0,0,0,0,0],fund=True);self.emit('choose_target','host',player=self.owner);self.emit('activate','claw',value=1);self.mana[self.owner]=ZERO.copy();self.choices();self.emit('assert_stack',value=1);self.pool(self.owner)
                self.remove_from_field('host','graveyard',death=True);self.settle();self.gain(self.owner,1);self.state();return
            self.kill_host();return
        if self.id==SUNBOND:
            hp=self.objects['host']['player']
            if m=='life_loss':
                self.pool(self.owner,self.price('loss'),fund=True);self.emit('choose_player',player=self.owner,value=hp);self.emit('cast','loss',value=1);self.mana[self.owner]=ZERO.copy();self.choices();self.emit('assert_stack',value=1);self.pool(self.owner);self.settle();self.move('loss','graveyard');self.life[hp]-=2;self.draw_cards(hp,2);self.state();return
            if m=='damage_only':
                self.pool(self.owner,self.price('hit'),fund=True);self.emit('choose_player',player=self.owner,value=hp);self.emit('cast','hit',value=1);self.mana[self.owner]=ZERO.copy();self.choices();self.emit('assert_stack',value=1);self.pool(self.owner);self.settle();self.move('hit','graveyard');self.packet(hp,2,'hit');self.state();return
            if m=='foreign_gain':self.go(hp);self.heal('heal2',hp);return
            self.heal(target=self.foe if m=='other_gain'else self.owner,countered=m=='countered_heal')
            if m=='second_gain':self.heal('heal2')
            if m=='remove_keeps':self.remove_aura();self.heal('heal2')
            if m=='combat':self.combat()
            return
        if self.id==WARD:
            if m in('hexproof','removed_hexproof'):
                if m=='removed_hexproof':self.remove_aura()
                self.pool(self.foe,self.price('enemy_kill'),fund=True);self.emit('require_can_cast','enemy_kill',value=int(m=='removed_hexproof'));self.pool(self.foe);self.state();return
            if m=='foreign_leave':
                self.cast('wipe','graveyard');self.remove_from_field('host','graveyard',death=True);self.state();return
            if m=='historic_destroy':self.kill_host();return
            if m=='historic_exile':self.cast('exile','graveyard',target='host');self.remove_from_field('host','exile');self.state();return
            self.cast('bounce','graveyard',target='host');self.remove_from_field('host','hand');self.state();return
        if self.id==DOSE:
            if m=='artifact_mana':
                self.emit('require_can_activate','host',value=1);self.emit('activate','host',value=1);self.tapped['host']=True;self.mana[self.owner][0]=2;self.choices();self.emit('assert_stack',value=0);self.pool(self.owner)
                self.emit('cast','millstone',value=1);self.mana[self.owner]=ZERO.copy();self.choices();self.emit('assert_stack',value=1);self.pool(self.owner);self.settle();self.move('millstone','battlefield');self.state()
            else:
                self.pending('tap',target='host');self.emit('choose_dialog',player=self.owner,value=0);self.settle();self.move('tap','graveyard');self.tapped['host']=True;self.state()
            hp=self.objects['host']['player']
            if m=='other_upkeep':self.go(1-hp);self.state();return
            self.age_for(hp);self.state()
            if m=='second_upkeep':self.age_for(hp);self.state()
            if m=='external_untap':
                self.pending('untap',target='host');self.emit('choose_dialog',player=self.owner,value=1);self.settle();self.move('untap','graveyard');self.tapped['host']=False;self.state()
            if m=='artifact_mana':self.emit('can_activate','host',value=0)
            return
        if self.id==LEAK:
            hp=self.objects['host']['player']
            if m=='other_upkeep':self.go(1-hp);self.state();return
            self.age_for(hp);self.state()
            if m=='second_upkeep':self.age_for(hp);self.state()
            return
        if self.id==PIERCED:
            if m=='other_upkeep':self.go(self.foe)
            elif self.enchanted_player==self.active:self.age_for(self.enchanted_player)
            else:self.go(self.enchanted_player)
            self.state()
            if m=='two_upkeeps':self.age_for(self.enchanted_player);self.state()
    def run(self):
        if self.mode in tuple(v.rsplit('_',1)[0]for v in CONTROL_VARIANTS[self.id]):return super().run()
        m=self.mode;self.emit('turn',player=self.owner,value=0);self.emit('present_ai_dialogs',value=1)
        for p in(0,1):self.pool(p,ZERO,fund=True)
        self.age_for(self.owner)
        if m in('scope_denied','foreign_denied','no_permanent'):
            self.pool(self.owner,self.price('source'),fund=True);self.emit('require_can_cast','source',value=0);self.pool(self.owner);self.state();return
        self.prepare_host()
        if m=='source_short':
            if self.id==WARD:
                self.pending('tap',target='host');self.emit('choose_dialog',player=self.owner,value=0);self.settle();self.move('tap','graveyard');self.tapped['host']=True
            fee=self.price('source');fee[next(i for i,x in enumerate(fee)if x)]-=1;self.pool(self.owner,fee,fund=True);self.emit('cast','source',value=0);self.choices();self.state();return
        if m=='countered':self.countered();self.state();return
        if m=='lost_target':self.lose_pending_target();return
        self.attach_source()
        if m=='host_bounce':self.cast('bounce','graveyard',target='host');self.remove_from_field('host','hand');self.state();return
        if m=='remove_aura':self.remove_aura()
        if m=='replay':self.replay_action(self.effect)
        else:self.effect()

# Three released profiles compose the calibrated real upkeep/payment and
# player-Aura path. Every original pilot branch remains delegated verbatim.
MODES.update({MINION:MODES[LEAK],ARTIFACT_CURSE:('take_damage','sacrifice','foreign','other_upkeep','second_upkeep','prevented','indestructible_sac','remove_aura','host_bounce','countered','source_short','lost_target','replay','scope_denied'),THIRST:('one','self_player','two','three','other_player_curse','foreign_controller','remove_one','prevented','other_upkeep','second_upkeep','remove_aura','countered','source_short','replay')})
PilotBoard=Board
class Board(PilotBoard):
    def __init__(self,*a):
        self.curse_targets={};self.last_payment=0
        super().__init__(*a)
        if self.id==THIRST:self.enchanted_player=self.owner if self.mode in('self_player','other_upkeep')else self.foe
    def witnesses(self):
        if self.id not in(MINION,ARTIFACT_CURSE,THIRST):return super().witnesses()
        p,q,m=self.owner,self.foe,self.mode
        if self.id!=THIRST:
            hp=q if m=='foreign'else p
            host='Grizzly Bears'if self.id==MINION else'Darksteel Relic'if m=='indestructible_sac'else'Sol Ring'
            if m=='scope_denied':host='Swamp'if self.id==MINION else'Grizzly Bears'
            self.add('host',host,hp)
        self.add('other','Spined Wurm',p,'hand'if m=='scope_denied'else'battlefield');self.add('away','Scaled Wurm',q,'hand'if m=='scope_denied'else'battlefield')
        if m in('remove_aura','remove_one'):self.add('removal','Naturalize',p,'hand')
        if m in('host_bounce','lost_target'):self.add('bounce','Boomerang',q if m=='lost_target'else p,'hand')
        if m=='countered'and 'counter'not in self.objects:self.add('counter','Counterspell',q,'hand')
        if m in('prevented',):self.add('player_armor',"Urza's Armor",q if self.id==THIRST else p,'hand')
        if self.id==MINION and m in('pay1','pay2','pay3'):
            for i in range(3):self.add('pay'+str(i),'Mountain',p)
        if self.id==ARTIFACT_CURSE and m=='source_short':self.add('tap','Twiddle',p,'hand')
        if self.id==ARTIFACT_CURSE and m=='indestructible_sac':self.add('test_destroy','Shatter',p,'hand')
        if self.id==THIRST:
            recipient=p if m in('self_player','other_upkeep')else q
            count=2 if m=='three'else 1 if m in('two','other_player_curse','foreign_controller','remove_one')else 0
            for i in range(count):
                ref='count'+str(i);who=q if m=='foreign_controller'else p
                self.add(ref,"Curse of Death's Hold",who,'hand');self.curse_targets[ref]=p if m=='other_player_curse'else recipient
        for seat in(0,1):
            for i,n in enumerate(('Forest','Island','Mountain','Plains','Swamp','Forest','Island','Mountain','Plains','Swamp','Forest','Island','Mountain','Plains','Swamp','Forest')):self.add(f'library{seat}_{i}',n,seat,'library')
    def bonus(self,r):
        value=super().bonus(r)
        if self.id==THIRST and self.creature(r):
            n=sum(self.live(ref)and who==self.objects[r]['player']for ref,who in self.curse_targets.items());value=[x-n for x in value]
        return value
    def pending(self,ref,*,response=False,target=None):
        if self.id==THIRST and(ref=='source'or ref in self.curse_targets):
            p=self.objects[ref]['player'];who=self.enchanted_player if ref=='source'else self.curse_targets[ref]
            self.pool(p,self.price(ref),fund=True);self.emit('choose_player',player=p,value=who);self.emit('cast_response'if response else'cast',ref,value=1);self.mana[p]=ZERO.copy();self.choices();self.emit('assert_stack',value=2 if response else 1);self.pool(p)
        else:super().pending(ref,response=response,target=target)
    def attach_source(self):
        if self.id==THIRST:self.cast('source','battlefield');self.attached='player';self.state()
        else:super().attach_source()
    def payment(self,p):
        if self.id!=MINION:return super().payment(p)
        self.last_payment=0
        if not self.enhanced('host')or p!=self.objects['host']['player']:return 0
        if self.owner==0:
            if self.mode=='decline':self.emit('choose_cancel_mana',player=p);return 0
            amount=int(self.mode[-1])if self.mode in('pay1','pay2','pay3')else 0;self.emit('choose_x',player=p,value=amount)
            for i in range(amount):self.emit('choose_mana_source','pay'+str(i))
            self.last_payment=amount
        return self.last_payment
    def go(self,p,**kw):
        if self.id==ARTIFACT_CURSE:
            assert p==1-self.active and all(x==ZERO for x in self.mana)
            saved=self.tapped.copy();due=self.enhanced('host')and p==self.objects['host']['player'];sac=self.mode in('sacrifice','indestructible_sac')
            self.emit('advance_turn');self.emit('untap_step',player=p)
            if due:self.emit('choose_dialog',player=p,value=int(sac))
            self.emit('upkeep_step',player=p);self.choices();self.emit('assert_stack',value=0);self.emit('turn',player=p,value=0);self.active=p;self.temp.clear();self.marks.clear()
            for r,o in self.objects.items():
                if self.live(r)and o['player']==p:self.tapped[r]=False
            if due:
                if sac:self.remove_from_field('host','graveyard',death=True)
                else:self.packet(p,2,'source')
            self.deaths();return
        super().go(p,**kw)
        if self.id==MINION and self.enhanced('host')and p==self.objects['host']['player']:self.packet(p,max(0,2-self.last_payment),'source')
        if self.id==THIRST and self.live('source')and p==self.enchanted_player:
            n=1+sum(self.live(ref)and who==p for ref,who in self.curse_targets.items());self.packet(p,n,'source')
    def follower_effect(self):
        p=self.owner;m=self.mode
        if self.id==THIRST:
            if m=='remove_one':self.cast('removal','graveyard',target='count0');self.move('count0','graveyard');self.state()
            if m=='other_upkeep':self.go(self.foe)
            else:self.age_for(self.enchanted_player)
            self.state()
            if m=='second_upkeep':self.age_for(self.enchanted_player);self.state()
            return
        hp=self.objects['host']['player']
        if m=='indestructible_sac':self.cast('test_destroy','graveyard',target='host');self.state()
        if m=='other_upkeep':self.go(1-hp)
        else:self.age_for(hp)
        self.state()
        if m=='second_upkeep':self.age_for(hp);self.state()
    def run(self):
        if self.id not in(MINION,ARTIFACT_CURSE,THIRST):return super().run()
        m=self.mode;self.emit('turn',player=self.owner,value=0);self.emit('present_ai_dialogs',value=1)
        for p in(0,1):self.pool(p,ZERO,fund=True)
        self.age_for(self.owner)
        if m=='scope_denied':self.pool(self.owner,self.price('source'),fund=True);self.emit('require_can_cast','source',value=0);self.pool(self.owner);self.state();return
        if 'player_armor'in self.objects:
            pl=self.objects['player_armor']['player']
            if self.active!=pl:self.go(pl)
            self.cast('player_armor','battlefield');self.player_armor=pl;self.state()
        for ref in self.curse_targets:
            pl=self.objects[ref]['player']
            if self.active!=pl:self.go(pl)
            self.cast(ref,'battlefield');self.state()
        if self.active!=self.owner:self.go(self.owner)
        if m=='source_short':
            if self.id==ARTIFACT_CURSE:
                self.pending('tap',target='host');self.emit('choose_dialog',player=self.owner,value=0);self.settle();self.move('tap','graveyard');self.tapped['host']=True
            fee=self.price('source');fee[next(i for i,x in enumerate(fee)if x)]-=1;self.pool(self.owner,fee,fund=True);self.emit('cast','source',value=0);self.choices();self.state();return
        if m=='countered':self.countered();self.state();return
        if m=='lost_target':self.lose_pending_target();return
        self.attach_source()
        if m=='host_bounce':self.cast('bounce','graveyard',target='host');self.remove_from_field('host','hand');self.state();return
        if m=='remove_aura':self.remove_aura()
        if m=='replay':self.replay_action(self.follower_effect)
        else:self.follower_effect()
