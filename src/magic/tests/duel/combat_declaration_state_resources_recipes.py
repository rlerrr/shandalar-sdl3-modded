"""Whole-card combat declarations, permanent state and resource receipts."""
from collections import Counter
from functools import lru_cache
import copy,json
from pathlib import Path
from activated_pump_tap_costs_recipes import Board as PaidBoard
from activated_damage_tap_costs_recipes import operation as base_operation
from recipes import cost_from_oracle

FAMILY,PREFIX,SEED='combat_declaration_state_resources','CombatDeclarationStateResourcesRecipe',908
PROFILE=Path(__file__).with_name('data')/'combat_declaration_state_resources_wave9_profiles.json'
ORDEAL,BRIMAZ,RADHA,BASALT,VERTIGO,TEARS,AGELESS,CHAOS=13506,13674,8828,2405,8156,3457,1742,13608
HAND,FIELD,LIBRARY,GRAVE,EXILE=range(5)
ZONES=('hand','battlefield','library','graveyard','exile');ZERO=(0,)*6
MODES={ORDEAL:('one_attack','threshold','sacrifice_early','destroyed','foreign_host','replay','short_mana'),
 BRIMAZ:('attack','block','other_attack','other_block','flying_illegal','token_vigilance','replay','short_mana'),
 RADHA:('attack','attack_spend','tap_green','fresh_tap','other_attack','replay','short_mana'),
 BASALT:('blocked','artifact_illegal','blocker_bounced','source_bounced','unblocked','replay','short_mana'),
 VERTIGO:('blocked','vigilance','other_block','source_bounced','unblocked','attack_illegal','replay','short_mana'),
 TEARS:('blocked','source_bounced','attacker_bounced','other_block','unblocked','attack_illegal','replay','short_mana'),
 AGELESS:('blocked','coat_subtypes','flying_block','other_block','unblocked','replay','short_mana'),
 CHAOS:('one','two','empty_hand','wrong_player','decline','replay','short_mana')}
DEFAULT={ORDEAL:'threshold',BRIMAZ:'attack',RADHA:'attack_spend',BASALT:'blocked',VERTIGO:'vigilance',TEARS:'blocked',AGELESS:'coat_subtypes',CHAOS:'two'}
WITNESSES={'Grizzly Bears','Phyrexian Walker','Ornithopter','Wall of Stone','Steadfast Guard','Suntail Hawk','Hill Giant',
 'Unsummon','Disenchant','Auratog','Coat of Arms','Fog','Shock','Forest','Island','Mountain','Plains','Swamp'}
NATIVE_TOKENS={'Cat Soldier':dict(csvid=18706,power=1,toughness=1,color=32,artifact=0,subtypes=['Cat','Soldier'],producer=BRIMAZ),
 'Wall':dict(csvid=18851,power=0,toughness=2,color=0,artifact=1,subtypes=[],producer=BASALT)}
GAPS={c:['Two actual player seats, normal combat; no synthetic history, state/counter setter or callback. Multiplayer and planeswalker defenders are outside this driver.'] for c in MODES}
GAPS[RADHA]+=['Native attack callback adds mana mandatorily. Accepted printed MAY path is covered; a human decline offer is not manufactured and AI optional policy is not a rules baseline.']
GAPS[BASALT]+=['Direct Wall subtype alias is absent; actual generated native Wall identity and Defender attack rejection are checked.']
GAPS[AGELESS]+=['Bird/Giant replacement and Wall removal are independently observed through real Coat of Arms rather than a subtype setter or fabricated identity.']
GAPS[CHAOS]+=['Same-controller attacker and Curse controller establish the primary choice protocol. Distinct controller optional-trigger ownership is not inferred; wrong-player negative is retained. Human decline is tested without forcing AI strategy.']

def label(cid,mode,p):return f'{PREFIX}_{cid}_{mode}_{p}'
def exact(a,b):return json.dumps(a,sort_keys=True,ensure_ascii=False)==json.dumps(b,sort_keys=True,ensure_ascii=False)
@lru_cache(maxsize=1)
def profiles():return json.loads(PROFILE.read_bytes())
def classify(record,cid):
    pin=profiles()['sources'].get(record.get('name'))
    if not pin or cid not in MODES or pin['registry']['csvid']!=cid or not exact(pin['oracle'],record) or record.get('layout')!='normal' or record.get('card_faces'):raise ValueError('whole pinned normal combat-declaration primary required')
    return dict(csvid=cid,mana_cost=record['mana_cost'],mechanism={ORDEAL:'attack_counter_sacrifice_life',BRIMAZ:'vigilant_attack_block_tokens',RADHA:'attack_and_tap_mana',BASALT:'end_combat_sacrifice_wall',VERTIGO:'blocking_tap_freeze',TEARS:'blocking_owner_return',AGELESS:'blocking_permanent_type_ability',CHAOS:'enchanted_player_attack_discard_draw'}[cid])
def variants(shape):return [f'{m}_{p}' for m in MODES[shape['csvid']] for p in (0,1) if not(shape['csvid']==CHAOS and m=='decline' and p==1)]
def spec(d,r):
    pin=profiles()['sources'].get(r.get('name'));s=classify(r,pin['registry']['csvid']) if pin else None
    if not s or d.get('family')!=FAMILY or type(d.get('version')) is not int or d['version']!=2 or not exact(d.get('params'),s) or d.get('oracle_text')!=r['oracle_text']:raise ValueError('whole combat-declaration recipe required')
    v=d.get('variants')
    if type(v) is not list or not v or len(v)!=len(set(v)) or set(v)-set(variants(s)):raise ValueError('distinct supported variants required')
    return dict(s,family=FAMILY)
def validate_witnesses(oracle,rows):
    p=profiles()
    if set(p)!={'sources','witnesses','native_tokens'} or set(p['witnesses'])!=WITNESSES or {x['registry']['csvid'] for x in p['sources'].values()}!=set(MODES) or set(p['native_tokens'])!=set(NATIVE_TOKENS):raise ValueError('exact primary/witness/native-token scope required')
    for group in ('sources','witnesses'):
        for n,x in p[group].items():
            if not exact(x['oracle'],oracle.get(n)) or not exact(x['registry'],rows.get(n)):raise ValueError('changed pinned card: '+n)
            if group=='sources':classify(oracle[n],rows[n]['csvid'])
    for n,t in NATIVE_TOKENS.items():
        x=p['native_tokens'][n];producer=next(v for v in p['sources'].values() if v['registry']['csvid']==t['producer'])
        if not exact(x['registry'],rows[n]) or rows[n]['csvid']!=t['csvid'] or x['derived_expectations']!=t or not exact(x['producer_oracle'],producer['oracle']):raise ValueError('real producer-derived token identity required')

def operation(s):
    op,ref,other,prop,p,v,z,i,col=s
    if op=='choose_trigger_source':return dict(op=op,ref=ref,player=p)
    return base_operation(s)

class Board(PaidBoard):
    def build(self):
        p,q,c=self.owner,self.foe,self.id;self.scene=DEFAULT[c] if self.mode=='replay' else self.mode;m=self.scene
        self.tokens={};self.counter={};self.attackers=[];self.blocks={};self.changed=False;self.coat=False;self.deck=[];self.freeze=None
        self.add('ally','Grizzly Bears',p);self.add('guard','Phyrexian Walker',p)
        if c==ORDEAL:
            self.add('host','Grizzly Bears',q if m=='foreign_host' else p)
            self.add('auratog','Auratog',p)
            if m=='destroyed':self.add('remove','Disenchant',q,HAND)
        elif c==BASALT:
            self.add('enemy','Wall of Stone',q);self.add('artifact','Ornithopter',q)
        elif c==BRIMAZ:self.add('enemy','Ornithopter' if m=='flying_illegal' else 'Phyrexian Walker',q)
        elif c in (VERTIGO,TEARS):self.add('enemy','Steadfast Guard' if m=='vigilance' else 'Grizzly Bears',q)
        elif c==AGELESS:
            self.add('enemy','Hill Giant' if m=='coat_subtypes' else 'Phyrexian Walker' if m=='other_block' else 'Ornithopter',q)
            if m=='coat_subtypes':
                self.add('coat','Coat of Arms',p,HAND);self.add('bird','Suntail Hawk',p);self.add('wall','Wall of Stone',p)
        elif c==RADHA:
            self.add('fog','Fog',p,HAND)
            if m=='attack_spend':self.add('shock0','Shock',p,HAND);self.add('shock1','Shock',p,HAND)
        elif c==CHAOS:
            if m!='empty_hand':self.add('discard','Plains',p,HAND)
            for i,n in enumerate(('Forest','Island','Mountain','Swamp')):
                ref=f'deck{i}';self.add(ref,n,p,LIBRARY);self.deck.append(ref)
        if m in ('source_bounced','blocker_bounced','attacker_bounced'):self.add('bounce','Unsummon',q,HAND)
        self.base={r:(e.get('power'),e.get('toughness')) for r,e in self.entities.items()}
    def source_cost(self):return cost_from_oracle(self.oracle[self.name])
    def cast(self,ref,target=None,*,fund=True):
        n,p,z=self.cards[ref];assert z==HAND;due=cost_from_oracle(self.oracle[n])
        if fund:self.fund(p,due)
        if isinstance(target,int):self.emit('choose_player',player=p,value=target)
        elif target:self.emit('choose_target',target,player=p)
        self.emit('cast',ref,value=1);self.pools[p]=[a-b for a,b in zip(self.pools[p],due)];assert min(self.pools[p])>=0;self.observe_mana()
        self.resolve();permanent=any(k in self.oracle[n]['type_line'] for k in ('Creature','Artifact','Enchantment','Planeswalker'))
        self.move(ref,FIELD if permanent else GRAVE)
        if 'Creature' in self.oracle[n]['type_line']:self.entities[ref]['sick']=1
    def start(self):
        self.emit('turn',player=self.owner);self.emit('present_ai_dialogs',value=1);self.fund(0,ZERO);self.fund(1,ZERO)
        if self.mode=='short_mana':
            pool=list(self.source_cost());i=next(i for i,n in enumerate(pool) if n);pool[i]-=1;self.fund(self.owner,pool);self.emit('cast','source',value=0);self.state();return False
        self.cast('source','host' if self.id==ORDEAL else (self.owner if self.scene=='wrong_player' else self.foe) if self.id==CHAOS else None)
        if self.id==ORDEAL:self.counter['host']=0
        if self.id==AGELESS and self.scene=='coat_subtypes':self.cast('coat');self.coat=True;self.sync_coat()
        self.state();return True
    def state(self):
        self.sync_coat();super().state()
        for ref,num in self.counter.items():
            if self.cards[ref][2]==FIELD:self.emit('assert_counter',ref,prop='plus1',value=num)
        for ref,t in self.tokens.items():
            if self.cards[ref][2]!=FIELD:continue
            cid=self.rows[t['name']]['csvid'];self.at(ref,'csvid',cid)
            for prop,v in (('token',1),('color',t['color']),('artifact',t['artifact'])):self.emit('assert_matching_permanents',player=t['owner'],index=cid,prop=prop,value=v)
            for subtype in t['subtypes']:self.emit('assert_matching_permanents',player=t['owner'],index=cid,prop='subtype_'+subtype,value=1)
        if self.id==CHAOS:
            for i,r in enumerate(self.deck):self.emit('assert_zone_card',player=self.owner,zone=LIBRARY,index=i,value=self.rows[self.cards[r][0]]['csvid'])
    def sync_coat(self):
        if not self.coat:return
        groups={'source':{'Bird','Giant'} if self.changed else {'Wall'},'bird':{'Bird'},'wall':{'Wall'},'enemy':{'Giant'},'ally':{'Bear'},'guard':{'Phyrexian','Walker'}}
        for r,types in groups.items():
            if self.cards[r][2]!=FIELD:continue
            bonus=sum(self.cards[s][2]==FIELD and bool(types&t) for s,t in groups.items() if s!=r)
            power,toughness=self.base[r];self.entities[r]['power']=power+bonus;self.entities[r]['toughness']=toughness+bonus
    def token(self,name,owner,*,attacking=False,blocking=None):
        t=dict(NATIVE_TOKENS[name],name=name,owner=owner);ordinal=sum(x['name']==name and x['owner']==owner and self.cards[r][2]==FIELD for r,x in self.tokens.items());ref=f'token{len(self.tokens)}'
        self.cards[ref]=[name,owner,FIELD];self.owners[ref]=owner;self.tokens[ref]=t
        self.entities[ref]=dict(power=t['power'],toughness=t['toughness'],tapped=0,damage=0)
        self.base[ref]=(t['power'],t['toughness']);self.emit('bind_permanent_copy',ref,player=owner,value=t['csvid'],index=ordinal)
        if attacking:self.attackers.append(ref);self.at(ref,'attacking',1)
        if blocking:self.blocks.setdefault(blocking,[]).append(ref)
        return ref
    def visit(self,p,*,locked=None):
        assert p!=self.active;self.advance()
        for e in self.entities.values():
            if 'damage' in e:e['damage']=0
        self.emit('untap_step',player=p)
        for r,(n,who,z) in self.cards.items():
            if who==p and z==FIELD:self.entities[r]['tapped']=int(r==locked)
        self.emit('turn',player=p,value=0);self.state()
    def mature(self):self.visit(self.foe);self.visit(self.owner)
    def attack(self,refs,rejected=()):
        self.attackers=list(refs);self.blocks={};self.emit('begin_attackers')
        for r in rejected:self.emit('attack',r,value=0)
        for r in refs:
            self.emit('attack',r,value=1);self.entities[r]['tapped']=int(r!='source' or self.id!=BRIMAZ)
            if self.cards[r][0]=='Steadfast Guard' or r in self.tokens and self.tokens[r]['name']=='Cat Soldier':self.entities[r]['tapped']=0
        chaos=self.id==CHAOS and self.scene!='wrong_player' and refs and self.scene not in ('decline','empty_hand')
        if chaos:
            if self.owner==0:self.emit('choose_trigger_source','source',player=0)
            self.emit('choose_zone_card',player=self.owner,value=self.rows['Plains']['csvid'])
        self.emit('finish_attackers');self.resolve()
        if self.id==BRIMAZ and 'source' in refs:self.token('Cat Soldier',self.owner,attacking=True)
        if self.id==RADHA and 'source' in refs:self.pools[self.owner][4]+=2
        if self.id==ORDEAL and 'host' in refs and self.cards['source'][2]==FIELD:
            self.counter['host']+=1;self.entities['host']['power']+=1;self.entities['host']['toughness']+=1
            if self.counter['host']>=3:self.move('source',GRAVE);self.life[self.owner]+=10
        if chaos:
            self.move('discard',GRAVE);self.move(self.deck.pop(0),HAND)
        for r in self.attackers:self.at(r,'attacking',1)
        self.state()
    def block(self,assignments=()):
        self.emit('begin_blockers')
        for b,a,legal in assignments:
            self.emit('block',b,other=a,value=legal)
            if legal:self.blocks.setdefault(a,[]).append(b)
        self.emit('advance_combat');self.resolve()
        source_attacker=any(a=='source' for a in self.blocks)
        source_blocks=next((a for a,bs in self.blocks.items() if 'source' in bs),None)
        if self.id==BRIMAZ and source_blocks:self.token('Cat Soldier',self.owner,blocking=source_blocks)
        if self.id==VERTIGO and source_blocks:self.entities[source_blocks]['tapped']=1;self.freeze=source_blocks
        if self.id==AGELESS and source_blocks:self.changed=True;self.sync_coat()
        for a in self.attackers:self.at(a,'blocked',int(a in self.blocks))
        self.state()
    def hit(self,ref,n):
        if self.cards[ref][2]!=FIELD:return
        e=self.entities[ref];e['damage']=e.get('damage',0)+max(0,n)
        if e['damage']>=e['toughness']:
            if ref in self.tokens:self.vanish(ref)
            else:self.move(ref,GRAVE)
    def vanish(self,ref):self.cards[ref][2]=5;self.at(ref,'in_play',0)
    def finish(self):
        self.emit('combat_damage')
        # Every multiple-block scene has a zero-power attacker: no arbitrary
        # allocation strategy is mistaken for a rules expectation.
        for a in self.attackers:
            if self.cards[a][2]!=FIELD:continue
            bs=[b for b in self.blocks.get(a,[]) if self.cards[b][2]==FIELD]
            ap=max(0,self.entities[a]['power'])
            if a not in self.blocks:self.life[1-self.active]-=ap;continue
            if not bs:continue
            if len(bs)>1:assert ap==0
            self.hit(a,sum(max(0,self.entities[b]['power']) for b in bs))
            if len(bs)==1:self.hit(bs[0],ap)
        self.emit('refresh');self.emit('assert_unused_choices');self.emit('assert_stack');self.state()
        self.emit('end_combat');self.resolve()
        if self.id==BASALT:
            for b in self.blocks.get('source',[]):
                if self.cards[b][2]==FIELD:self.move(b,GRAVE);self.token('Wall',self.cards[b][1])
        if self.id==TEARS:
            for a,bs in self.blocks.items():
                if 'source' in bs and self.cards[a][2]==FIELD:self.move(a,HAND)
        self.state()
    def clean(self):
        self.emit('cleanup');self.emit('refresh')
        for r,e in self.entities.items():
            if 'power' in e:
                power,toughness=self.base[r];n=self.counter.get(r,0);e['power']=power+n;e['toughness']=toughness+n;e['damage']=0
        self.state()
    def bounce(self,ref):
        self.cast('bounce',ref);self.move(ref,HAND);self.state()
    def direct_mana(self):
        p=self.owner
        if self.scene=='fresh_tap':self.emit('require_can_activate','source',value=0);self.emit('activate','source',value=0);self.state();return
        self.emit('require_can_activate','source',value=1);self.emit('activate','source',value=1);self.emit('assert_stack');self.entities['source']['tapped']=1;self.pools[p][3]=1;self.state()
        self.cast('fog',fund=False);self.state()
    def scenario(self):
        c,m,p,q=self.id,self.scene,self.owner,self.foe
        if c==ORDEAL:
            if m=='sacrifice_early':
                self.emit('require_can_activate','auratog',value=1)
                if p==0:self.emit('choose_target','source',player=p)
                self.emit('activate','auratog',value=1);self.move('source',GRAVE);self.life[p]+=10;self.emit('assert_stack',value=1);self.resolve();self.entities['auratog']['power']+=2;self.entities['auratog']['toughness']+=2;self.state();self.clean();return
            if m=='destroyed':self.cast('remove','source');self.move('source',GRAVE);self.state();return
            count=3 if m=='threshold' else 1
            for i in range(count):
                if i:self.visit(1-self.active);self.visit(1-self.active)
                self.attack(['host']);self.block();self.finish();self.clean()
        elif c==RADHA:
            if m in ('tap_green','fresh_tap'):self.direct_mana();return
            self.attack(['ally'] if m=='other_attack' else ['source'])
            if m=='attack_spend':
                for r in ('shock0','shock1'):self.cast(r,q,fund=False);self.life[q]-=2;self.state()
            self.block();self.finish();self.clean()
        elif c==BRIMAZ:
            if m in ('block','other_block','flying_illegal'):
                self.attack(['enemy']);self.block([('source' if m!='other_block' else 'guard','enemy',int(m!='flying_illegal'))]);self.finish();self.clean()
            else:
                self.attack(['ally'] if m=='other_attack' else ['source']);self.block();self.finish();self.clean()
                if m=='token_vigilance':
                    self.visit(q);self.visit(p);self.attack(['source','token0']);self.block();self.finish();self.clean()
        elif c==BASALT:
            self.attack(['source']);self.block([] if m=='unblocked' else [('artifact' if m=='artifact_illegal' else 'enemy','source',int(m!='artifact_illegal'))])
            if m=='blocker_bounced':self.bounce('enemy')
            if m=='source_bounced':self.bounce('source')
            self.finish();self.clean()
            for r,t in self.tokens.items():
                if t['name']=='Wall':
                    self.visit(q);self.emit('begin_attackers');self.emit('attack',r,value=0);self.emit('finish_attackers');self.resolve();self.attackers=[];self.blocks={};self.block();self.finish();break
        elif c in (VERTIGO,TEARS):
            if m=='attack_illegal':self.attack([],rejected=['source']);self.block();self.finish();return
            self.attack(['enemy']);self.block([] if m=='unblocked' else [('guard' if m=='other_block' else 'source','enemy',1)])
            if m=='source_bounced':self.bounce('source')
            if m=='attacker_bounced':self.bounce('enemy')
            self.finish();self.clean()
            if c==VERTIGO and self.freeze:
                self.visit(p);self.visit(q,locked='enemy');self.visit(p);self.visit(q)
        elif c==AGELESS:
            self.attack(['enemy']);self.block([] if m=='unblocked' else [('guard' if m=='other_block' else 'source','enemy',1)])
            self.finish();self.clean();self.visit(p)
            self.attack(['source'] if self.changed else [],rejected=[] if self.changed else ['source']);self.block();self.finish();self.clean()
        elif c==CHAOS:self.attack(['ally','guard'] if m=='two' else ['ally']);self.block();self.finish();self.clean()
    def run(self):
        if not self.start():return
        c,m=self.id,self.scene
        if c in (BASALT,) or c==BRIMAZ and m not in ('block','other_block','flying_illegal') or c==RADHA and m!='fresh_tap':self.mature()
        elif c==BRIMAZ:self.visit(self.foe)
        elif c in (VERTIGO,TEARS):
            if m=='attack_illegal':self.mature()
            else:self.visit(self.foe)
        elif c==AGELESS:self.visit(self.foe)
        elif c==ORDEAL and m=='foreign_host':self.visit(self.foe)
        replay=self.mode=='replay'
        if replay:self.emit('capture');cut=len(self.steps)
        self.scenario()
        if replay:
            tail=copy.deepcopy(self.steps[cut:]);self.emit('record_state');self.emit('ai_roundtrip');self.emit('restore');self.steps.extend(tail);self.emit('assert_recorded_state')

def expand(name,cid,d,shape,selected,rows,oracle):
    spec(d,oracle[name]);validate_witnesses(oracle,rows);names={r['csvid']:n for n,r in rows.items()};result=[]
    for v in selected:
        mode,p=v.rsplit('_',1);b=Board(rows[name],mode,int(p),rows,oracle);b.run()
        result.append(dict(name=label(cid,mode,p),card=name,fixture='empty_main',seed=SEED,
         setup=[dict(ref=r,name=names[i],player=who,zone=ZONES[z]) for r,who,z,i,f in b.setup],steps=[operation(s) for s in b.steps],
         _recipe=dict(family=FAMILY,version=2,variant=v,params=d['params'],oracle_text=d['oracle_text'],untested_components=GAPS[cid])))
    return result

"""Additive followers; the calibrated eight-card prefix remains unchanged."""
PILOT_IDS=frozenset(MODES);PilotBoard=Board;pilot_classify=classify;pilot_variants=variants;pilot_expand=expand
ASCEND,MAGEMARK,INERTIA,PREDATION,SHALLOW,FORSAKEN,REPOSITORY=10504,8023,13609,13610,13611,13612,12357
AISLING,WARHOUNDS,JEDIT,KAZUUL,SPORES,THRAX,UTVARA=557,3131,8795,10786,2543,10360,12863
EREBOS,NYLEA,PURPHOROS,THASSA=13505,13507,13508,13509
DUST,FROST,KAIJIN,MEMBRANE,MOCKERY=841,10485,7499,8741,14960
DROMOKA,OJUTAI,SILUMGAR,DWYNEN,ATARKA,LANNERY=14542,14598,14628,15116,14517,17364
ENTRANCER,LABYRINTH,VENOM,AUTHORITY,COLOSSUS,WURM,FOGELEM,MARDU,ASYLUM,CARRIAGE,GEIST,PRIDE=3056,2220,383,684,11795,620,2977,14316,4772,15936,11961,9211
ORDEALS={EREBOS,NYLEA,PURPHOROS,THASSA};CURSES={INERTIA,PREDATION,SHALLOW,FORSAKEN};DRAGONS={DROMOKA,OJUTAI,SILUMGAR,ATARKA,UTVARA}
END_SAC={COLOSSUS,FOGELEM,MARDU,CARRIAGE};BOUNCE_BLOCK={KAIJIN,MEMBRANE};FREEZE_BLOCK={FROST,LABYRINTH,SPORES,DUST}
AURAS={MAGEMARK,MOCKERY,VENOM,AUTHORITY}|ORDEALS
FOLLOW_MODES={
 ASCEND:('one','seven','foe_attack','source_removed','replay','short_mana'),
 MAGEMARK:('host_blocked','ally_enchanted','two_blockers','unenchant','replay','short_mana'),
 INERTIA:('tap','untap','two','wrong_player','decline','replay','short_mana'),
 PREDATION:('one','two','wrong_player','source_removed','replay','short_mana'),
 SHALLOW:('one','two','wrong_player','decline','replay','short_mana'),
 FORSAKEN:('one','two','foreign_attacker','wrong_player','replay','short_mana'),
 REPOSITORY:('one','two','spend_green','zero_charge','foe_attack','replay','short_mana'),
 AISLING:('attack','block','other_block','source_removed','replay','short_mana'),
 WARHOUNDS:('one','two','unblocked','source_removed','replay','short_mana'),
 JEDIT:('attack','block','forestwalk','token_walk','no_forest','replay','short_mana'),
 KAZUUL:('one','two','pay','own_attack','replay','short_mana'),
 SPORES:('blocked','flying','other_block','source_removed','replay','short_mana'),
 THRAX:('attack','fresh','sacrifice_other','death_not_sacrifice','replay','short_mana'),
 UTVARA:('self','two_dragons','ordinary','foe_attack','replay','short_mana'),
 EREBOS:('one_attack','threshold','sacrifice_early','destroyed','replay','short_mana'),
 NYLEA:('one_attack','threshold','sacrifice_early','decline_search','destroyed','replay','short_mana'),
 PURPHOROS:('one_attack','threshold','sacrifice_early','creature_reward','destroyed','replay','short_mana'),
 THASSA:('one_attack','threshold','sacrifice_early','destroyed','replay','short_mana'),
 DUST:('blocked','other_block','source_removed','unblocked','replay','short_mana'),
 FROST:('blocked','other_block','source_removed','unblocked','replay','short_mana'),
 KAIJIN:('blocked','other_block','source_removed','unblocked','replay','short_mana'),
 MEMBRANE:('flying','ground','other_block','source_removed','replay','short_mana'),
 MOCKERY:('own_host','foreign_host','decline','host_blocks','replay','short_mana'),
 DROMOKA:('self','two_dragons','ordinary','foe_attack','replay','short_mana'),
 OJUTAI:('self','two_dragons','ordinary','source_removed','replay','short_mana'),
 SILUMGAR:('self','two_dragons','ordinary','hexproof','replay','short_mana'),
 DWYNEN:('self','team','elf_only','foreign_elf','replay','short_mana'),
 ATARKA:('self','two_dragons','ordinary','trample','replay','short_mana'),
 LANNERY:('fresh','spend_green','sacrifice_other','non_treasure','replay','short_mana'),
 ENTRANCER:('blocked','unblocked','source_removed','owner_return','replay','short_mana'),
 LABYRINTH:('blocked','other_block','unblocked','source_attack','replay','short_mana'),
 VENOM:('attack','block','wall','indestructible','replay','short_mana'),
 AUTHORITY:('three','four','indestructible','source_removed','replay','short_mana'),
 COLOSSUS:('attack','block','trample','source_bounced','replay','short_mana'),
 WURM:('blocked','other_block','trample_after','unblocked','replay','short_mana'),
 FOGELEM:('attack','block','flying','source_bounced','replay','short_mana'),
 MARDU:('attack','block','unblocked','source_bounced','replay','short_mana'),
 ASYLUM:('attack','foe_attack','own_targets','source_removed','replay','short_mana'),
 CARRIAGE:('attack','block','trample','source_bounced','replay','short_mana'),
 GEIST:('attack','angel_blocked','hexproof','source_removed','replay','short_mana'),
 PRIDE:('one','two','no_mana','token_attack','replay','short_mana')}
MODES.update(FOLLOW_MODES);DEFAULT.update({c:v[0] for c,v in FOLLOW_MODES.items()});DEFAULT[ASCEND]='seven';DEFAULT[REPOSITORY]='spend_green'
HUMAN_ONLY={(INERTIA,'decline'),(SHALLOW,'decline'),(MOCKERY,'decline')}
WITNESSES.update({'Armored Cancrix','Furnace Whelp','Llanowar Elves','Darksteel Myr','Holy Strength','Murder','Twiddle','Giant Growth','Giant Spider','Sakura-Tribe Elder','Sailor of Means','Stone Rain','Wall of Denial'})
NATIVE_TOKENS.update({
 'Cat Warrior':dict(csvid=18707,power=2,toughness=2,color=8,artifact=0,subtypes=['Cat','Warrior'],producer=JEDIT),
 'Ogre':dict(csvid=18795,power=3,toughness=3,color=16,artifact=0,subtypes=[],producer=KAZUUL),
 'Dragon':dict(csvid=18719,power=6,toughness=6,color=16,artifact=0,subtypes=['Dragon'],producer=UTVARA),
 'Zombie':dict(csvid=18860,power=2,toughness=2,color=2,artifact=0,subtypes=['Zombie'],producer=SHALLOW),
 'Angel':dict(csvid=18687,power=4,toughness=4,color=32,artifact=0,subtypes=['Angel'],producer=GEIST),
 'Kithkin Soldier':dict(csvid=18775,power=1,toughness=1,color=32,artifact=0,subtypes=['Kithkin','Soldier'],producer=PRIDE),
 'Treasure':dict(csvid=18840,power=0,toughness=0,color=0,artifact=1,subtypes=[],producer=LANNERY),
 'Armored Cancrix':dict(csvid=11091,power=2,toughness=5,color=4,artifact=0,subtypes=[],producer=MOCKERY)})
for c in FOLLOW_MODES:GAPS[c]=['Real two-seat declarations, paid whole source and actual phase transitions. No manufactured histories, counter/token setup or callbacks. Multiplayer and planeswalker-defender routing are outside this driver.']
GAPS[INERTIA]+=['Only attacker equal to Aura controller for positive choices; distinct cross-controller chooser identity is an explicit unsupported variant. No acting-player override or wrong-actor protocol baseline.']
GAPS[SPORES]+=['Direct fungus counter getter is unavailable. Four real upkeep removals and actual untap timing prove the duration; no counter setter.']
GAPS[PRIDE]+=['The optional payment is represented by actual sufficient/absent white mana. No unoffered AI decline input or policy baseline.']
GAPS[KAZUUL]+=['Actual defending player and payer are distinct. Only real available payment menus are scripted; multiplayer choice is not modeled.']
GAPS[AUTHORITY]+=['Real end-combat destruction and next end step are separate; ordinary combat is arranged not to kill the eligible victim first.']
GAPS[SHALLOW]+=['Positive optional choice is same-controller. Cross-controller token-recipient rules remain correct; wrong-actor optional choice identity is not fabricated.']
GAPS[MOCKERY]+=['Clone is actually generated and bound, never seeded as a token. Copy ETB witnesses with extra noncopy rules are outside this exact vanilla copy control.']
GAPS[ASCEND]+=['Finite actual seven-attacker threshold; no quest setter. AI optional policy is not forced.']

def classify(record,cid):
    if cid in PILOT_IDS:return pilot_classify(record,cid)
    pin=profiles()['sources'].get(record.get('name'))
    if cid not in FOLLOW_MODES or not pin or pin['registry']['csvid']!=cid or not exact(pin['oracle'],record) or record.get('layout')!='normal' or record.get('card_faces'):raise ValueError('whole pinned normal combat follower required')
    return dict(csvid=cid,mana_cost=record['mana_cost'],mechanism='audited_combat_'+str(cid))
def variants(shape):
    c=shape['csvid']
    if c in PILOT_IDS:return pilot_variants(shape)
    return [f'{mode}_{p}' for mode in MODES[c] for p in (0,1) if not(p==1 and (c,mode) in HUMAN_ONLY)]

class FollowBoard(PilotBoard):
    def build(self):
        c,p,q=self.id,self.owner,self.foe;self.scene=DEFAULT[c] if self.mode=='replay' else self.mode;m=self.scene
        self.tokens={};self.counter={};self.attackers=[];self.blocks={};self.changed=False;self.coat=False;self.deck=[];self.freeze=None
        self.resource={};self.temp={};self.indestructible=set();self.double=set();self.trample=set();self.first=set();self.end_sac=set();self.end_bounce=[];self.end_destroy=[];self.end_control=[];self.end_exile=[];self.library_order={0:[],1:[]};self.prevented=False;self.fungus_left=0;self.lost_defender=False;self.attach=None;self.enchanted=set();self.shuffle=0;self.changed_colors=set()
        self.add('ally','Grizzly Bears',p);self.add('guard','Phyrexian Walker',p)
        if c in ORDEALS:
            self.add('host','Grizzly Bears',p);self.attach='host';self.add('auratog','Auratog',p)
            if m=='destroyed':self.add('remove','Disenchant',q,HAND)
            if c==EREBOS:self.add('discard0','Plains',q,HAND);self.add('discard1','Island',q,HAND)
            if c==THASSA:
                for i,n in enumerate(('Forest','Island','Mountain','Swamp')):self.add(f'deck{i}',n,p,LIBRARY);self.deck.append(f'deck{i}')
            if c==NYLEA:
                self.add('search0','Forest',p,LIBRARY);self.add('search1','Island',p,LIBRARY)
            if c==PURPHOROS:self.add('victim','Armored Cancrix',q)
        elif c in CURSES:
            self.add('enemy','Grizzly Bears',q);self.add('target','Wall of Stone',q)
            if c==INERTIA and m=='untap':self.add('twiddle','Twiddle',q,HAND)
        elif c==ASCEND:
            for i in range(7):self.add(f'raider{i}','Phyrexian Walker',p)
            self.add('enemy','Phyrexian Walker',q)
            if m=='seven':self.add('fog','Fog',p,HAND)
        elif c==REPOSITORY:self.add('enemy','Phyrexian Walker',q);self.add('fog','Fog',p,HAND)
        elif c in DRAGONS:
            self.add('dragon','Furnace Whelp',p);self.add('foreign_dragon','Furnace Whelp',q);self.add('enemy','Wall of Denial' if c==ATARKA and m=='trample' else 'Wall of Stone',q);self.add('small','Llanowar Elves',p)
            self.add('enemy_small','Llanowar Elves',q);self.add('land','Forest',q)
            if c==ATARKA:self.trample.add('source')
            if c==SILUMGAR:self.add('hostile','Giant Growth',q,HAND);self.add('friendly','Giant Growth',p,HAND)
        elif c==DWYNEN:
            self.add('elf','Llanowar Elves',p);self.add('resting_elf','Llanowar Elves',p);self.add('foe_elf','Llanowar Elves',q)
        elif c in (JEDIT,GEIST):
            self.add('enemy','Phyrexian Walker',q);self.add('flyer','Ornithopter',q);self.add('forest','Forest' if m!='no_forest' else 'Island',q)
            self.add('hostile','Giant Growth',q,HAND);self.add('friendly','Giant Growth',p,HAND)
        elif c==KAZUUL:self.add('enemy','Phyrexian Walker',q);self.add('enemy1','Phyrexian Walker',q)
        elif c==MOCKERY:
            self.add('host','Armored Cancrix',q if m in ('foreign_host','host_blocks') else p);self.attach='host';self.add('enemy','Phyrexian Walker',q)
        elif c==PRIDE:self.add('enemy','Phyrexian Walker',q)
        elif c==LANNERY:
            self.add('fog','Fog',p,HAND);self.add('helper','Sakura-Tribe Elder',p);self.add('spare','Ornithopter',p);self.add('other_maker','Sailor of Means',p,HAND)
        elif c==THRAX:
            self.add('victim','Grizzly Bears',q);self.add('own_victim','Grizzly Bears',p);self.add('helper','Sakura-Tribe Elder',p)
            if m=='death_not_sacrifice':self.add('kill','Murder',p,HAND)
        elif c in (VENOM,AUTHORITY,MAGEMARK):
            self.add('host','Phyrexian Walker' if c==MAGEMARK else 'Wall of Stone',p);self.attach='host'
            self.add('enemy','Wall of Stone' if m=='wall' else 'Darksteel Myr' if m=='indestructible' else 'Giant Spider' if m=='four' else 'Hill Giant',q)
            if m=='indestructible':self.indestructible.add('enemy')
            if c==VENOM and m in ('attack','wall'):self.cards['host'][0]='Armored Cancrix';self.setup=[(r,s,z,self.rows['Armored Cancrix']['csvid'] if r=='host' else i,f) for r,s,z,i,f in self.setup];self.entities['host']=dict(power=2,toughness=5,tapped=0,sick=0)
            if c==MAGEMARK:
                self.add('extra_aura','Holy Strength',p,HAND);self.add('fog','Fog',p,HAND);self.add('enemy2','Phyrexian Walker',q)
        elif c==ASYLUM:
            self.add('enemy','Grizzly Bears',q);self.add('land','Forest',p);self.add('hostile','Giant Growth',q,HAND);self.add('friendly','Giant Growth',p,HAND);self.add('twiddle','Twiddle',q,HAND)
            if m=='own_targets':self.add('stone','Stone Rain',p,HAND)
        else:
            self.add('enemy','Ornithopter' if m=='flying' else 'Darksteel Myr' if c==ENTRANCER else 'Phyrexian Walker' if c in (AISLING,WURM) else 'Grizzly Bears',q)
            if c==AISLING:self.add('blackwall','Wall of Stone',q)
            if c==WARHOUNDS:self.add('blocker','Wall of Stone',q);self.add('blocker2','Armored Cancrix',q)
            if c==ENTRANCER:self.indestructible.add('enemy')
            if c==WURM and m=='trample_after':self.add('nextblock','Darksteel Myr',q);self.indestructible.add('nextblock')
        if m in ('source_removed','source_bounced','owner_return'):self.add('bounce','Unsummon' if 'Creature' in self.oracle[self.name]['type_line'] else 'Disenchant',q,HAND)
        if c in (DUST,INERTIA):self.add('untapper','Twiddle',q,HAND)
        self.base={r:(e.get('power'),e.get('toughness')) for r,e in self.entities.items()}
    def keywords(self,r):
        if r in self.tokens:return {'Flying'} if self.tokens[r]['name'] in ('Dragon','Angel') else set()
        return set(self.oracle[self.cards[r][0]].get('keywords',[]))
    def start(self):
        self.emit('turn',player=self.owner);self.emit('present_ai_dialogs',value=1);self.fund(0,ZERO);self.fund(1,ZERO)
        if self.id==EREBOS:self.emit('discard_policy',value=1)
        if self.mode=='short_mana':
            pool=list(self.source_cost());i=next(i for i,n in enumerate(pool) if n);pool[i]-=1;self.fund(self.owner,pool);self.emit('cast','source',value=0);self.state();return False
        curse_target=self.owner if self.scene in ('wrong_player','foreign_attacker') else self.foe
        self.cast('source',self.attach if self.id in AURAS else curse_target if self.id in CURSES else None)
        if 'Haste' in self.keywords('source'):self.entities['source']['sick']=0
        if 'Trample' in self.keywords('source'):self.trample.add('source')
        if self.attach:self.enchanted.add(self.attach)
        if self.id in ORDEALS:self.counter['host']=0
        if self.id in (ASCEND,REPOSITORY):self.resource['source']=0
        if self.id==THRAX:self.counter['source']=0
        if self.id==MAGEMARK and self.scene=='ally_enchanted':self.cast('extra_aura','ally');self.enchanted.add('ally');self.temp['ally']=(1,2)
        self.sync_static();self.state();return True
    def sync_static(self):
        c=self.id
        for r,e in self.entities.items():
            if 'power' not in e or self.cards[r][2]!=FIELD:continue
            a,b=self.base[r];n=self.counter.get(r,0);dp,dt=self.temp.get(r,(0,0));e['power'],e['toughness']=a+n+dp,b+n+dt
            if self.cards['source'][2]==FIELD:
                if c==ASCEND and self.resource.get('source',0)>=7 and self.cards[r][1]==self.owner:e['power']+=5;e['toughness']+=5
                if c==MAGEMARK and self.cards[r][1]==self.owner and r in self.enchanted:e['power']+=1;e['toughness']+=1
                if c==DWYNEN and r!='source' and self.cards[r][1]==self.owner and 'Elf' in self.oracle[self.cards[r][0]]['type_line']:e['power']+=1;e['toughness']+=1
    def state(self):
        self.sync_static();super().state()
        if self.id in (ASCEND,REPOSITORY) and self.cards['source'][2]==FIELD:self.emit('assert_counter','source',prop='quest' if self.id==ASCEND else 'charge',value=self.resource.get('source',0))
        if self.id==NYLEA:self.emit('assert_shuffle_count',player=self.owner,value=self.shuffle)
        for p,refs in self.library_order.items():
            for i,r in enumerate(refs):self.emit('assert_zone_card',player=p,zone=LIBRARY,index=i,value=self.rows[self.cards[r][0]]['csvid'])
        if self.id==AISLING:
            for r in ('enemy','blackwall','guard'):
                if r in self.cards and self.cards[r][2]==FIELD:
                    mask=8 if r in self.changed_colors else sum(1<<{'B':1,'U':2,'G':3,'R':4,'W':5}[c] for c in self.oracle[self.cards[r][0]].get('colors',[]))
                    self.emit('assert_card',r,prop='color',value=mask)
    def token(self,name,owner,*,attacking=False,blocking=None,tapped=False):
        ordinal=sum(n==name and p==owner and z==FIELD for n,p,z in self.cards.values());t=dict(NATIVE_TOKENS[name],name=name,owner=owner);ref=f'token{len(self.tokens)}'
        self.cards[ref]=[name,owner,FIELD];self.owners[ref]=owner;self.tokens[ref]=t;self.entities[ref]=dict(tapped=int(tapped),damage=0)
        if name!='Treasure':self.entities[ref].update(power=t['power'],toughness=t['toughness'])
        self.base[ref]=(t['power'],t['toughness']);self.emit('bind_permanent_copy',ref,player=owner,value=t['csvid'],index=ordinal)
        if attacking:self.attackers.append(ref);self.at(ref,'attacking',1)
        if blocking:self.blocks.setdefault(blocking,[]).append(ref)
        return ref
    def accept(self,n=1):
        if self.owner==0:
            for _ in range(n):self.emit('choose_trigger_source','source',player=0)
    def tap_spell(self,ref,spell='untapper',untap=False):
        n,p,z=self.cards[spell];due=cost_from_oracle(self.oracle[n]);self.fund(p,due);self.emit('choose_target',ref,player=p);self.emit('cast',spell,value=1);self.pools[p]=list(ZERO);self.observe_mana();self.emit('choose_dialog',player=p,value=int(untap));self.resolve();self.move(spell,GRAVE);self.entities[ref]['tapped']=int(not untap);self.state()
    def bounce(self,ref):
        name=self.cards['bounce'][0];self.cast('bounce',ref);self.move(ref,HAND if name=='Unsummon' else GRAVE);self.enchanted.discard(ref);self.state()
    def add_count(self,ref,n):self.counter[ref]=self.counter.get(ref,0)+n;self.sync_static()
    def pump(self,ref,dp,dt):
        old=self.temp.get(ref,(0,0));self.temp[ref]=(old[0]+dp,old[1]+dt);self.sync_static()
    def reward_choices(self):
        c,p,q=self.id,self.owner,self.foe
        if c==EREBOS:self.emit('choose_player',player=p,value=q)
        if c==PURPHOROS:
            if self.scene=='creature_reward':self.emit('choose_target','victim',player=p)
            else:self.emit('choose_player',player=p,value=q)
        if c==NYLEA:
            if self.scene=='decline_search':self.emit('choose_zone',player=p,value=-1)
            else:
                for n in ('Forest','Island'):self.emit('choose_zone_card',player=p,value=self.rows[n]['csvid'])
    def reward(self):
        c,p,q=self.id,self.owner,self.foe
        if c==EREBOS:self.move('discard0',GRAVE);self.move('discard1',GRAVE)
        if c==THASSA:
            for _ in range(2):self.move(self.deck.pop(0),HAND)
        if c==PURPHOROS:
            if self.scene=='creature_reward':self.hit('victim',3)
            else:self.life[q]-=3
        if c==NYLEA:
            self.shuffle+=1
            if self.scene!='decline_search':
                for r in ('search0','search1'):
                    self.move(r,FIELD);self.emit('bind_permanent_copy',r,player=p,value=self.rows[self.cards[r][0]]['csvid'],index=0);self.entities[r]['tapped']=1
    def attack(self,refs,rejected=()):
        c,m,p,q=self.id,self.scene,self.owner,self.foe;self.attackers=list(refs);self.blocks={};self.emit('begin_attackers')
        for r in rejected:self.emit('attack',r,value=0)
        for r in refs:self.emit('attack',r,value=1);self.entities[r]['tapped']=int('Vigilance' not in self.keywords(r))
        live=self.cards['source'][2]==FIELD;own=self.active==p;dragons=[r for r in refs if 'Dragon' in self.oracle[self.cards[r][0]]['type_line']] if c in DRAGONS else []
        curses=c in CURSES and m!='wrong_player' and bool(refs)
        if live:
            if c==ASCEND and own:self.accept(len(refs))
            if c in (INERTIA,SHALLOW) and curses and m!='decline':self.accept()
            if c==INERTIA and curses and m!='decline':self.emit('choose_target','target',player=p);self.emit('choose_dialog',player=p,value=int(m=='untap'))
            if c==OJUTAI and own:
                for _ in dragons:self.emit('choose_target','enemy',player=p)
            if c==DROMOKA and own:
                toughness={r:e['toughness'] for r,e in self.entities.items() if 'power' in e and self.cards[r][1]==p and self.cards[r][2]==FIELD}
                self.bolster_targets=[]
                for _ in dragons:
                    r=min(toughness,key=toughness.get);minimum=toughness[r]
                    if sum(n==minimum for n in toughness.values())>1:self.emit('choose_target',r,player=p)
                    self.bolster_targets.append(r);toughness[r]+=2
            if c==MOCKERY and self.attach in refs and m!='decline':self.accept()
            if c==PRIDE and own and m not in ('no_mana','token_attack'):
                # White costs auto-pay when only the exact floating pip exists.
                pass
            if c in ORDEALS and 'host' in refs and self.counter['host']==2:self.reward_choices()
            if c==THRAX and 'source' in refs:
                if q==0:self.emit('choose_target','victim',player=q)
                self.accept()
        self.emit('finish_attackers');self.resolve()
        if live:
            if c==ASCEND and own:self.resource['source']+=len(refs)
            if c==REPOSITORY and own:self.resource['source']+=len(refs)
            if curses:
                if c==INERTIA and m!='decline':self.entities['target']['tapped']=int(m!='untap')
                if c==PREDATION:
                    for r in refs:self.add_count(r,1)
                if c==FORSAKEN:self.life[self.active]+=len(refs)
                if c==SHALLOW and m!='decline':self.token('Zombie',self.active,tapped=True)
            if c in ORDEALS and 'host' in refs:
                self.add_count('host',1)
                if self.counter['host']>=3:self.move('source',GRAVE);self.reward()
            if c in DRAGONS and own:
                if c==UTVARA:
                    for _ in dragons:self.token('Dragon',p)
                if c==DROMOKA:
                    for r in self.bolster_targets:self.add_count(r,2)
                if c==OJUTAI and dragons:self.entities['enemy']['tapped']=1;self.freeze='enemy'
                if c==SILUMGAR:
                    for r,(n,s,z) in list(self.cards.items()):
                        if s==q and z==FIELD and 'power' in self.entities[r]:
                            self.pump(r,-len(dragons),-len(dragons))
                            if self.entities[r]['toughness']<=0:self.move(r,GRAVE)
                if c==ATARKA:self.double.update(dragons)
            if c==DWYNEN and 'source' in refs:self.life[p]+=sum('Elf' in self.oracle[self.cards[r][0]]['type_line'] for r in refs)
            if c==JEDIT and 'source' in refs:self.token('Cat Warrior',p)
            if c==GEIST and 'source' in refs:self.end_exile.append(self.token('Angel',p,attacking=True,tapped=True))
            if c==KAZUUL and not own:
                if m=='pay':self.pools[q][0]-=3*len(refs)
                else:
                    for _ in refs:self.token('Ogre',p)
            if c==MOCKERY and self.attach in refs and m!='decline':self.end_exile.append(self.token('Armored Cancrix',p))
            if c==PRIDE and own:
                count=sum(r not in self.tokens for r in refs)
                if m!='no_mana':
                    self.pools[p][5]-=count
                    for _ in range(count):self.token('Kithkin Soldier',p,attacking=True,tapped=True)
            if c==LANNERY and 'source' in refs:self.token('Treasure',p)
            if c==THRAX and 'source' in refs and self.cards['victim'][2]==FIELD:self.move('victim',GRAVE);self.add_count('source',1)
            if c in END_SAC and 'source' in refs:self.end_sac.add('source')
            if c==ASYLUM and own and refs:self.move('source',GRAVE)
        for r in self.attackers:self.at(r,'attacking',1)
        self.state()
    def block(self,assignments=()):
        c,p=self.id,self.owner;self.emit('begin_blockers')
        for b,a,legal in assignments:
            self.emit('block',b,other=a,value=legal)
            if legal:self.blocks.setdefault(a,[]).append(b)
        self.emit('advance_combat');self.resolve()
        live=self.cards['source'][2]==FIELD;sb=next((a for a,bs in self.blocks.items() if 'source' in bs),None)
        host=self.attach or 'source';involved=[]
        if host in self.blocks:involved.extend(self.blocks[host])
        for a,bs in self.blocks.items():
            if host in bs:involved.append(a)
        if live:
            if c==AISLING:
                for r in involved:self.changed_colors.add(r)
            if c==WARHOUNDS:
                for r in self.blocks.get('source',[]):
                    self.move(r,LIBRARY);self.library_order[self.cards[r][1]].insert(0,r)
            if c==ENTRANCER:self.end_control+=self.blocks.get('source',[])
            if c in BOUNCE_BLOCK and sb:self.end_bounce.append(sb)
            if c in (FROST,LABYRINTH) and sb:self.freeze=sb
            if c==SPORES and sb:self.freeze=sb;self.fungus_left=4
            if c==DUST and sb:self.freeze=sb
            if c==WURM and sb:self.lost_defender=True
            if c==JEDIT and sb:self.token('Cat Warrior',p)
            if c in END_SAC and sb and c!=COLOSSUS:self.end_sac.add('source')
            if c in (VENOM,AUTHORITY):
                for r in involved:
                    eligible='Wall' not in self.oracle[self.cards[r][0]]['type_line'] if c==VENOM else self.entities[r]['toughness']<=3
                    if eligible:self.end_destroy.append(r)
            if c==MAGEMARK:
                for a,bs in self.blocks.items():
                    if a in self.enchanted and self.cards[a][1]==p:self.pump(a,len(bs),len(bs))
        for a in self.attackers:self.at(a,'blocked',int(a in self.blocks))
        self.state()
    def hit(self,ref,n):
        if self.cards[ref][2]!=FIELD:return
        e=self.entities[ref];e['damage']=e.get('damage',0)+max(0,n)
        if e['damage']>=e['toughness'] and ref not in self.indestructible:
            if ref in self.tokens:self.vanish(ref)
            else:self.move(ref,GRAVE)
    def finish(self):
        self.emit('combat_damage')
        if not self.prevented:
            for a in self.attackers:
                if self.cards[a][2]!=FIELD:continue
                bs=[b for b in self.blocks.get(a,[]) if self.cards[b][2]==FIELD];ap=max(0,self.entities[a]['power']);double=a in self.double
                if a not in self.blocks:self.life[1-self.active]-=ap*(2 if double else 1);continue
                if not bs:
                    if a in self.trample:self.life[1-self.active]-=ap*(2 if double else 1)
                    continue
                assert len(bs)==1 or ap==0,'nonzero allocation is never prescribed'
                if len(bs)>1:self.hit(a,sum(max(0,self.entities[b]['power']) for b in bs));continue
                b=bs[0];bp=max(0,self.entities[b]['power']);lethal=max(0,self.entities[b]['toughness']-self.entities[b].get('damage',0))
                for strike in range(2 if double else 1):
                    if self.cards[a][2]!=FIELD:break
                    if self.cards[b][2]!=FIELD:
                        if a in self.trample:self.life[1-self.active]-=ap
                        continue
                    lethal=max(0,self.entities[b]['toughness']-self.entities[b].get('damage',0))
                    if a in self.trample:self.life[1-self.active]-=max(0,ap-lethal)
                    self.hit(b,min(ap,lethal) if a in self.trample else ap)
                    if not double or strike==1:
                        if self.cards[b][2]==FIELD:self.hit(a,bp)
                        elif not double:self.hit(a,bp)
        self.emit('refresh');self.emit('assert_unused_choices');self.emit('assert_stack');self.state();self.emit('end_combat');self.resolve()
        self.destroyed_this_way=[]
        for r in self.end_destroy:
            if self.cards[r][2]==FIELD and r not in self.indestructible:self.move(r,GRAVE);self.destroyed_this_way.append(r)
        for r in self.end_sac:
            if self.cards[r][2]==FIELD:self.move(r,GRAVE)
        for r in self.end_bounce:
            if self.cards[r][2]==FIELD:self.move(r,HAND)
        for r in self.end_control:
            if self.cards[r][2]==FIELD:
                self.cards[r][1]=self.owner;self.emit('bind_permanent_copy',r,player=self.owner,value=self.rows[self.cards[r][0]]['csvid'],index=0);self.entities[r]['sick']=1
        for r in self.end_exile:
            if self.cards[r][2]==FIELD:self.vanish(r)
        self.end_destroy=[];self.end_sac=set();self.end_bounce=[];self.end_control=[];self.end_exile=[];self.state()
    def clean(self):
        self.emit('cleanup');self.emit('refresh')
        if self.id==AUTHORITY and self.destroyed_this_way and self.cards['host'][2]==FIELD:self.add_count('host',len(self.destroyed_this_way))
        self.temp={r:(1,2) for r in self.enchanted if r=='ally' and self.id==MAGEMARK and self.cards.get('extra_aura',[None,None,None])[2]==FIELD};self.double.clear()
        for e in self.entities.values():
            if 'damage' in e:e['damage']=0
        self.state()
    def spell_fog(self):self.cast('fog');self.prevented=True
    def turn_cycle(self):self.visit(1-self.active);self.visit(1-self.active)
    def defender_sequence(self):
        c,m,p,q=self.id,self.scene,self.owner,self.foe
        if c==LABYRINTH and m=='source_attack':self.visit(p);self.attack(['source']);self.block();self.finish();self.clean();return
        self.attack(['enemy']);self.block([] if m=='unblocked' else [('guard' if m=='other_block' else 'source','enemy',1)])
        if m=='source_removed':self.bounce('source')
        self.finish();self.clean()
        if self.freeze and self.cards['enemy'][2]==FIELD:
            if c==SPORES:
                for i in range(5):
                    self.visit(p);self.visit(q,locked='enemy' if i<4 else None)
                    self.emit('upkeep_step',player=q);self.emit('refresh');self.fungus_left=max(0,self.fungus_left-1);self.emit('turn',player=q,value=0);self.state()
            elif c==DUST:
                self.visit(p);self.visit(q);self.attack([],rejected=['enemy']);self.block();self.finish();self.clean();self.visit(p);self.visit(q);self.attack(['enemy']);self.block();self.finish();self.clean()
            else:self.visit(p);self.visit(q,locked='enemy');self.visit(p);self.visit(q)
    def scenario(self):
        c,m,p,q=self.id,self.scene,self.owner,self.foe
        if c in ORDEALS:
            if m=='destroyed':self.cast('remove','source');self.move('source',GRAVE);self.state();return
            if m in ('sacrifice_early','decline_search','creature_reward'):
                self.emit('require_can_activate','auratog',value=1)
                if p==0:self.emit('choose_target','source',player=p)
                self.reward_choices();self.emit('activate','auratog',value=1);self.move('source',GRAVE);self.resolve();self.reward();self.pump('auratog',2,2);self.state();self.clean();return
            for i in range(3 if m=='threshold' else 1):
                if i:self.turn_cycle()
                self.attack(['host']);self.block();self.finish();self.clean()
        elif c in CURSES:
            if c==INERTIA and m=='untap':self.tap_spell('target','twiddle')
            if m=='source_removed':self.bounce('source')
            self.attack(['enemy'] if m=='foreign_attacker' else ['ally','guard'] if m=='two' else ['ally']);self.block();self.finish();self.clean()
        elif c==ASCEND:
            if m=='source_removed':self.bounce('source')
            refs=['enemy'] if m=='foe_attack' else [f'raider{i}' for i in range(7)] if m=='seven' else ['ally'];self.attack(refs);self.block()
            if m=='seven':self.spell_fog()
            self.finish();self.clean()
        elif c==REPOSITORY:
            if m=='zero_charge':self.emit('require_can_activate','source',value=0);self.state();return
            self.attack(['enemy'] if m=='foe_attack' else ['ally','guard'] if m in ('two','spend_green') else ['ally']);self.block();self.finish()
            if m=='spend_green':
                self.emit('require_can_activate','source',value=1);self.emit('choose_color',player=p,value=3);self.emit('activate','source',value=1);self.resource['source']-=1;self.pools[p][3]+=1;self.emit('assert_stack');self.state();self.cast('fog',fund=False);self.state()
            self.clean()
        elif c in DRAGONS:
            if m=='hexproof':self.emit('can_target_creature','hostile',other='source',value=0);self.emit('can_target_creature','friendly',other='source',value=1)
            refs=['foreign_dragon'] if m=='foe_attack' else ['ally'] if m=='ordinary' else ['source','dragon'] if m=='two_dragons' else ['source']
            self.attack(refs)
            if m=='source_removed':self.bounce('source')
            self.block([('enemy','source',1)] if m=='trample' else []);self.finish();self.clean()
            if c==OJUTAI and self.freeze:self.visit(q,locked='enemy');self.visit(p);self.visit(q)
        elif c==DWYNEN:
            refs=['elf'] if m=='elf_only' else ['foe_elf'] if m=='foreign_elf' else ['source','elf','ally'] if m=='team' else ['source'];self.attack(refs);self.block([('guard','source',0)] if False else []);self.finish();self.clean()
        elif c==WARHOUNDS:
            self.attack(['source']);self.block([] if m=='unblocked' else [('blocker','source',1),('blocker2','source',1)] if m=='two' else [('blocker','source',1)])
            if m=='source_removed':self.bounce('source')
            self.finish();self.clean()
        elif c==AISLING:
            self.attack(['enemy'] if m in ('block','other_block') else ['source']);self.block([('guard' if m=='other_block' else 'source','enemy',1)] if m in ('block','other_block') else [('blackwall','source',1)])
            if m=='source_removed':self.bounce('source')
            self.finish();self.clean()
        elif c in FREEZE_BLOCK|BOUNCE_BLOCK:self.defender_sequence()
        elif c in END_SAC:
            self.attack(['enemy'] if m=='block' else ['source']);self.block([('source','enemy',1)] if m=='block' else [('enemy','source',1)] if m=='trample' else [])
            if m=='source_bounced':self.bounce('source')
            self.finish();self.clean()
        elif c==WURM:
            self.attack(['enemy']);self.block([] if m=='unblocked' else [('guard' if m=='other_block' else 'source','enemy',1)]);self.finish();self.clean();self.visit(p)
            self.trample.add('source');self.attack(['source'] if self.lost_defender else [],rejected=[] if self.lost_defender else ['source']);self.block([('nextblock','source',1)] if m=='trample_after' else []);self.finish();self.clean()
        elif c in (VENOM,AUTHORITY,MAGEMARK):
            host='ally' if c==MAGEMARK and m in ('ally_enchanted','unenchant') else 'host';attack=m not in ('block','three','four','indestructible','source_removed') or c==MAGEMARK
            self.attack([host] if attack else ['enemy'])
            self.block([('enemy',host,1),('enemy2',host,1)] if c==MAGEMARK and m=='two_blockers' else [('enemy',host,1)] if attack else [('host','enemy',1)])
            if c==MAGEMARK:self.spell_fog()
            if m=='source_removed':self.bounce('source')
            self.finish();self.clean()
        elif c==ENTRANCER:
            self.attack(['source']);self.block([] if m=='unblocked' else [('enemy','source',1)])
            if m=='source_removed':self.bounce('source')
            self.finish();self.clean()
            if m=='owner_return':self.bounce('enemy');self.state()
        elif c==JEDIT:
            self.attack(['enemy'] if m=='block' else ['source']);self.block([('source','enemy',1)] if m=='block' else [('enemy','source',0)] if m in ('forestwalk','token_walk') else [('enemy','source',1)] if m=='no_forest' else [])
            self.finish();self.clean()
            if m=='token_walk':self.visit(q);self.visit(p);self.attack(['token0']);self.block([('enemy','token0',0)]);self.finish();self.clean()
        elif c==KAZUUL:
            refs=['ally'] if m=='own_attack' else ['enemy','enemy1'] if m=='two' else ['enemy']
            if m=='pay':self.fund(q,(3,0,0,0,0,0))
            self.attack(refs);self.block();self.finish();self.clean()
        elif c==MOCKERY:
            if m=='host_blocks':self.attack(['ally']);self.block([('host','ally',1)])
            else:self.attack(['host']);self.block()
            self.finish();self.clean()
        elif c==GEIST:
            if m=='hexproof':self.emit('can_target_creature','hostile',other='source',value=0);self.emit('can_target_creature','friendly',other='source',value=1)
            self.attack(['source'])
            if m=='source_removed':self.bounce('source')
            self.block([('enemy','token0',0),('flyer','token0',1)] if m=='angel_blocked' else []);self.finish();self.clean()
        elif c==ASYLUM:
            self.emit('can_target_creature','hostile',other='ally',value=0);self.emit('can_target_creature','friendly',other='ally',value=0)
            self.emit('can_target_creature','hostile',other='enemy',value=1)
            if m=='own_targets':self.fund(p,cost_from_oracle(self.oracle['Stone Rain']));self.emit('require_can_cast','stone',value=0);self.fund(p,ZERO)
            if m=='source_removed':self.bounce('source');self.emit('can_target_creature','hostile',other='ally',value=1)
            self.attack(['enemy'] if m=='foe_attack' else ['ally']);self.block();self.finish();self.clean()
            self.emit('can_target_creature','hostile',other='ally',value=int(m!='foe_attack'))
            if m=='own_targets':
                # cleanup ends the turn; use the legal post-combat main before
                # cleanup for a real sorcery rather than fabricate a window.
                self.visit(q);self.visit(p);self.fund(p,cost_from_oracle(self.oracle['Stone Rain']));self.emit('require_can_cast','stone',value=1);self.cast('stone','land');self.move('land',GRAVE);self.state()
        elif c==PRIDE:
            self.fund(p,(0,0,0,0,0,2 if m=='two' else int(m!='no_mana')));self.attack(['ally','guard'] if m=='two' else ['ally']);self.block();self.finish();self.clean()
            if m=='token_attack':
                self.visit(q);self.visit(p);self.fund(p,(0,0,0,0,0,1));self.attack(['token0']);self.block();self.finish();self.clean()
        elif c==LANNERY:
            self.attack(['source']);self.block();self.finish()
            if m in ('spend_green','sacrifice_other'):
                which='token0'
                if m=='sacrifice_other':self.cast('other_maker');which=self.token('Treasure',p)
                self.emit('require_can_activate',which,value=1);self.emit('choose_color',player=p,value=3);self.emit('activate',which,value=1);self.vanish(which);self.pools[p][3]+=1;self.pump('source',1,0);self.emit('assert_stack');self.state();self.cast('fog',fund=False);self.state()
            if m=='non_treasure':
                self.emit('activate','helper',value=1);self.move('helper',GRAVE);self.resolve();self.state()
            self.clean()
        elif c==THRAX:
            if m in ('sacrifice_other','death_not_sacrifice'):
                if m=='sacrifice_other':
                    self.accept();self.emit('activate','helper',value=1);self.move('helper',GRAVE);self.resolve();self.add_count('source',1)
                else:self.cast('kill','own_victim');self.move('own_victim',GRAVE)
                self.state();self.clean()
            else:self.attack(['source']);self.block();self.finish();self.clean()
        else:raise AssertionError(c)
    def run(self):
        if not self.start():return
        c,m=self.id,self.scene;p,q=self.owner,self.foe
        blocking=c in FREEZE_BLOCK|BOUNCE_BLOCK|{WURM} or c in (AISLING,JEDIT) and m in ('block','other_block') or c in END_SAC and m=='block' or c in (VENOM,AUTHORITY) and m in ('block','three','four','indestructible','source_removed')
        foe_attack=blocking or m=='foe_attack' or c==KAZUUL and m!='own_attack' or c==DWYNEN and m=='foreign_elf' or c==FORSAKEN and m=='foreign_attacker' or c==MOCKERY and m=='foreign_host'
        if foe_attack:self.visit(q)
        elif c in (THRAX,LANNERY) and m in ('fresh',):pass
        elif c in DRAGONS|END_SAC|{JEDIT,GEIST,WARHOUNDS,ENTRANCER,AISLING}:self.mature()
        if c==MOCKERY and m=='host_blocks':self.visit(q);self.visit(p)
        replay=self.mode=='replay'
        if replay:self.emit('capture');cut=len(self.steps)
        self.scenario()
        if replay:
            tail=copy.deepcopy(self.steps[cut:]);self.emit('record_state');self.emit('ai_roundtrip');self.emit('restore');self.steps.extend(tail);self.emit('assert_recorded_state')

def Board(row,mode,p,rows,oracle):
    return (PilotBoard if row['csvid'] in PILOT_IDS else FollowBoard)(row,mode,p,rows,oracle)

pilot_operation=operation
def operation(s):
    if s[0]=='discard_policy':return dict(op=s[0],value=s[5])
    if s[0]=='assert_shuffle_count':return dict(op=s[0],player=s[4],value=s[5])
    return pilot_operation(s)

def expand(name,cid,d,shape,selected,rows,oracle):
    if cid in PILOT_IDS:return pilot_expand(name,cid,d,shape,selected,rows,oracle)
    spec(d,oracle[name]);validate_witnesses(oracle,rows);names={r['csvid']:n for n,r in rows.items()};result=[]
    for v in selected:
        mode,p=v.rsplit('_',1);b=FollowBoard(rows[name],mode,int(p),rows,oracle);b.run()
        result.append(dict(name=label(cid,mode,p),card=name,fixture='empty_main',seed=SEED,setup=[dict(ref=r,name=names[i],player=who,zone=ZONES[z]) for r,who,z,i,f in b.setup],steps=[operation(s) for s in b.steps],_recipe=dict(family=FAMILY,version=2,variant=v,params=d['params'],oracle_text=d['oracle_text'],untested_components=GAPS[cid])))
    return result

"""Exact fixture/input calibration from immutable actual expansion captures."""
CalibratedFollowBoard=FollowBoard
OBSERVER_GAPS={MOCKERY:['When the ordinary host shares the copy CSVID/controller, the all-CSVID token predicate cannot isolate the bound copy. Exact native copy binding, P/T/color/type, actual creation/nonattacking status and end-combat exile remain; direct per-copy token-bit query is unavailable.']}

class FollowBoard(CalibratedFollowBoard):
    def build(self):
        super().build();c,m,p=self.id,self.scene,self.owner
        if self.mode=='short_mana' and c in DRAGONS|{DWYNEN,ASYLUM}:
            refs={r for r,(n,s,z) in self.cards.items() if s==p and z==FIELD and n in ('Llanowar Elves','Forest')}
            self.setup=[(r,s,z,i,f|1 if r in refs else f) for r,s,z,i,f in self.setup]
            for r in refs:self.entities[r]['tapped']=1
        if c==GEIST and m=='source_removed':
            self.cards['bounce'][1]=p;self.owners['bounce']=p
            self.setup=[(r,p if r=='bounce' else s,z,i,f) for r,s,z,i,f in self.setup]
        if c==MAGEMARK and m=='two_blockers' and p==0:self.add('block_bounce','Unsummon',p,HAND)
        if c==PURPHOROS and m=='threshold':self.add('settle_spell','Twiddle',p,HAND)
    def start(self):
        ok=super().start()
        if ok and self.id==DWYNEN and self.scene in ('self','team'):self.mature()
        return ok
    def state(self):
        start=len(self.steps);super().state()
        if self.id==MOCKERY:
            # This API quantifies over every matching native ID, including the
            # ordinary host. Do not assert that the host is itself a token.
            mixed={self.rows[t['name']]['csvid'] for r,t in self.tokens.items() if self.cards[r][2]==FIELD and any(s!=r and s not in self.tokens and n==t['name'] and p==t['owner'] and z==FIELD for s,(n,p,z) in self.cards.items())}
            self.steps[start:]=[s for s in self.steps[start:] if not(s[0]=='assert_matching_permanents' and s[3]=='token' and s[7] in mixed)]
    def reward(self):
        super().reward()
        if self.id==PURPHOROS and self.scene=='threshold':
            # A real paid instant supplies the native priority/damage boundary.
            # Untapping a creature never removes it from combat. All original
            # three damage and five combat damage expectations remain intact.
            self.tap_spell('host','settle_spell',untap=True)
    def finish(self):
        if self.id==MAGEMARK and self.scene=='two_blockers' and self.owner==0 and self.cards['enemy2'][2]==FIELD:
            # The printed per-blocker +2/+2 has already resolved and is checked.
            # Remove one actual blocker before assignment; do not prescribe
            # the human damage-allocation UI or an AI allocation strategy.
            self.cast('block_bounce','enemy2');self.move('enemy2',HAND);self.state()
        super().finish()
    def defender_sequence(self):
        if self.id!=SPORES:return super().defender_sequence()
        m,p,q=self.scene,self.owner,self.foe
        self.attack(['enemy']);self.block([('guard' if m=='other_block' else 'source','enemy',1)])
        if m=='source_removed':self.bounce('source')
        self.finish();self.clean()
        if self.freeze and self.cards['enemy'][2]==FIELD:
            for i in range(5):
                self.visit(p);self.advance()
                for e in self.entities.values():
                    if 'damage' in e:e['damage']=0
                self.emit('untap_step',player=q)
                for r,(n,s,z) in self.cards.items():
                    if s==q and z==FIELD:self.entities[r]['tapped']=int(r=='enemy' and i<4)
                self.state()
                # Calling turn(0) here would invalidate the actual upkeep
                # preparation. Complete upkeep first, then enter the main.
                self.emit('upkeep_step',player=q);self.emit('refresh');self.fungus_left=max(0,self.fungus_left-1)
                self.emit('turn',player=q,value=0);self.state()
    def scenario(self):
        start=len(self.steps);super().scenario()
        if self.id==LANNERY and self.scene in ('spend_green','sacrifice_other'):
            # Preserve the actual +1 receipt, but observe it only after the real
            # Fog action completes the pending graveyard-trigger processing.
            fog=next(i for i in range(start,len(self.steps)) if self.steps[i][0]=='cast' and self.steps[i][1]=='fog')
            early=next(i for i in range(start,fog) if self.steps[i][0:4]==('assert_card','source','','power') and self.steps[i][5]==3)
            receipt=self.steps.pop(early)
            later=next(i for i in range(early,len(self.steps)) if self.steps[i][0:4]==('assert_card','source','','power') and self.steps[i][5]==3)
            self.steps.insert(later,receipt)

previous_operation=operation
def operation(s):
    if s[0]=='require_can_cast':return dict(op=s[0],ref=s[1],value=s[5])
    return previous_operation(s)

def expand(name,cid,d,shape,selected,rows,oracle):
    if cid in PILOT_IDS:return pilot_expand(name,cid,d,shape,selected,rows,oracle)
    spec(d,oracle[name]);validate_witnesses(oracle,rows);names={r['csvid']:n for n,r in rows.items()};result=[]
    for v in selected:
        mode,p=v.rsplit('_',1);b=FollowBoard(rows[name],mode,int(p),rows,oracle);b.run();setup=[]
        for r,who,z,i,f in b.setup:
            s=dict(ref=r,name=names[i],player=who,zone=ZONES[z])
            if f&1:s['state']=['tapped']
            assert not f&~1;setup.append(s)
        result.append(dict(name=label(cid,mode,p),card=name,fixture='empty_main',seed=SEED,setup=setup,steps=[operation(s) for s in b.steps],_recipe=dict(family=FAMILY,version=2,variant=v,params=d['params'],oracle_text=d['oracle_text'],untested_components=GAPS[cid])))
    return result

"""Only the two unresolved Purphoros priority/damage carrier fixtures."""
BeforeShockFollowBoard=FollowBoard
class FollowBoard(BeforeShockFollowBoard):
    def build(self):
        super().build()
        if self.id==PURPHOROS and self.scene=='threshold':
            self.cards['settle_spell'][0]='Shock'
            self.setup=[(r,p,z,self.rows['Shock']['csvid'] if r=='settle_spell' else i,f) for r,p,z,i,f in self.setup]
    def reward(self):
        if self.id!=PURPHOROS or self.scene!='threshold':return super().reward()
        # Apply the unchanged printed reward model, then drive a real damage
        # action. Shock uses actual R, targets the still-attacking 5/5 host and
        # deals two; the host survives and retains its five combat damage.
        # The nondamaging Twiddle branch remains immutable in revision001.
        CalibratedFollowBoard.reward(self)
        self.cast('settle_spell','host');self.hit('host',2);self.state()
