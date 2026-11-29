"""Whole pinned combat keyword triggers through paid actions and real combat."""
from pathlib import Path
from functools import lru_cache
from collections import Counter
import copy,json
from combat_trigger_rider_composition_recipes import PilotBoard as Ledger
from recipes import cost_from_oracle

FAMILY,PREFIX,SEED='combat_keyword_trigger_composition','CombatKeywordTriggerCompositionRecipe',911
PROFILE=Path(__file__).with_name('data')/'combat_keyword_trigger_composition_wave9_profiles.json'
CATHEDRAL,ARCHANGEL,FUMIKO,KENTARO,PALE,PENTARCH,VIRULENT,LOYALIST=12549,12624,7469,7503,7366,8628,9050,12993
HAND,FIELD,LIBRARY,GRAVE,EXILE=range(5);ZONES=('hand','battlefield','library','graveyard','exile');ZERO=(0,)*6
MODES={CATHEDRAL:('solo','two','foe_attack','mana','land_slot','replay'),
 ARCHANGEL:('solo','two_attackers','foe_attack','two_sources','source_removed','flying','replay','short_mana'),
 FUMIKO:('blocked_one','blocked_three','blocking_three','required_exclusions','owner_not_required','replay','short_mana'),
 KENTARO:('generic_samurai','printed_samurai','short_alt','non_samurai','foe_samurai','bushido','replay','short_mana'),
 PALE:('blocked','blocks','own_destroy','foe_destroy','source_destroy','artifact_destroy','mill_permanent','mill_spell','replay','short_mana'),
 PENTARCH:('destroy_creature','destroy_enchantment','wrong_color_target','short_fee','sick','flanking','enemy_flanking','defend','replay','short_mana'),
 VIRULENT:('own_hit','foe_hit','non_sliver','blocked','two_sources','high_power','noncombat','replay','short_mana'),
 LOYALIST:('two','three','fresh','token_block','nontoken_block','first_strike','trample','expiry','replay','short_mana')}
DEFAULT={CATHEDRAL:'solo',ARCHANGEL:'solo',FUMIKO:'blocked_three',KENTARO:'generic_samurai',PALE:'foe_destroy',PENTARCH:'destroy_creature',VIRULENT:'own_hit',LOYALIST:'three'}
WITNESSES={'Grizzly Bears','Phyrexian Walker','Armored Cancrix','Hill Giant','Wall of Stone','Giant Spider','Benalish Cavalry','Sliver Construct','Steel Wall','Suntail Hawk',
 'Devoted Retainer','Forest','Island','Unsummon','Giant Growth','Doom Blade','Disenchant',"Accorder's Shield",'Millstone','Fecundity','Raise the Alarm','Amoeboid Changeling','Prodigal Pyromancer'}
TOKEN=dict(csvid=18822,power=1,toughness=1,color=32,artifact=0,token=1)
GAPS={c:['Two seats and ordinary player-directed combat. Multiplayer/planeswalker defenders, individual granted-trigger stack identities and arbitrary damage division are unobserved. All primary permanents are actually cast or played; no counter, token, history, subtype or combat-state setters.'] for c in MODES}
GAPS[CATHEDRAL]+=['Real land allowance and mana activation, without a nonmana selector. Additional exalted trigger identities are represented by aggregate exact combat/P-T only.']
GAPS[ARCHANGEL]+=['Resting/fresh creatures contribute exalted; multiple physical sources are separately paid and bound by copy ordinal. Exact granted-trigger stack source/category is not asserted.']
GAPS[FUMIKO]+=['Actual required-attack declaration, not a fabricated distinction between aliased BEGIN_COMBAT/MUST_ATTACK events. Variable bushido derives only from actual attackers.']
GAPS[KENTARO]+=['Production represents the printed alternative casting permission through an unrespondable fake activation. It is not certified as an extra printed activated ability. Actual selected hand card, generic payment, resulting creature and normal timing are checked; response/counter timing of the generated spell remains unobserved until a dedicated bridge calibration.']
GAPS[PALE]+=['Only battlefield permanents are replaced. Discard/mill permanent-card negative contrasts are retained. Token last-zone/death replacement and multiple simultaneous deaths remain unobserved.']
GAPS[PENTARCH]+=['Actual color choice and target-specific activation probes; global availability may stay true because source itself or another permanent is legal. Illegal choices are never queued. AI strategy is not a rules expectation.']
GAPS[VIRULENT]+=['Poison arises only from real damage. Noncombat contrast uses a real Amoeboid type grant and paid/tapped Prodigal ability; no assertion relies on a fabricated Sliver flag. Terminal ten-poison game loss is unobserved in this bounded pilot.']
GAPS[LOYALIST]+=['Soldiers are created only by actual paid Raise the Alarm, with native registry and producing Oracle pins. Token names/subtypes beyond supported observations are not claimed; no fabricated token Oracle.']

def label(c,m,p):return f'{PREFIX}_{c}_{m}_{p}'
def exact(a,b):return json.dumps(a,sort_keys=True,ensure_ascii=False)==json.dumps(b,sort_keys=True,ensure_ascii=False)
@lru_cache(maxsize=1)
def profiles():return json.loads(PROFILE.read_bytes())
def classify(r,c):
    x=profiles()['sources'].get(r.get('name'))
    if not x or c not in MODES or x['registry']['csvid']!=c or not exact(x['oracle'],r) or r.get('layout')!='normal' or r.get('card_faces'):raise ValueError('whole pinned normal keyword-trigger primary required')
    return dict(csvid=c,mana_cost=r['mana_cost'],mechanism={CATHEDRAL:'land_mana_exalted',ARCHANGEL:'flying_multiple_granted_exalted',FUMIKO:'variable_bushido_required_opponents',KENTARO:'bushido_samurai_generic_alternative',PALE:'bushido_battlefield_permanent_exile_replacement',PENTARCH:'flanking_chosen_color_paid_destroy',VIRULENT:'all_sliver_poisonous_combat',LOYALIST:'haste_battalion_team_keywords_token_block'}[c])
def variants(s):return [f'{m}_{p}' for m in MODES[s['csvid']] for p in (0,1)]
def spec(d,r):
    x=profiles()['sources'].get(r.get('name'));s=classify(r,x['registry']['csvid']) if x else None
    if not s or d.get('family')!=FAMILY or type(d.get('version')) is not int or d['version']!=2 or not exact(d.get('params'),s) or d.get('oracle_text')!=r['oracle_text']:raise ValueError('exact whole keyword-trigger declaration required')
    v=d.get('variants')
    if type(v) is not list or not v or len(v)!=len(set(v)) or set(v)-set(variants(s)):raise ValueError('distinct supported variants required')
    return dict(s,family=FAMILY)
def validate_witnesses(oracle,rows):
    p=profiles()
    if set(p)!={'sources','witnesses','native_tokens'} or set(p['witnesses'])!=WITNESSES or {x['registry']['csvid'] for x in p['sources'].values()}!=set(MODES):raise ValueError('exact primary/witness scope required')
    for group in ('sources','witnesses'):
        for n,x in p[group].items():
            if not exact(x['oracle'],oracle.get(n)) or not exact(x['registry'],rows.get(n)):raise ValueError('changed pin: '+n)
            if group=='sources':classify(oracle[n],rows[n]['csvid'])
    t=p['native_tokens'].get('Soldier',{})
    if set(p['native_tokens'])!={'Soldier'} or not exact(t.get('registry'),rows['Soldier']) or t.get('derived_expectations')!=TOKEN or not exact(t.get('producer_oracle'),oracle['Raise the Alarm']):raise ValueError('real producer-derived native token pin required')

class Board(Ledger):
    def build(self):
        c,p,q=self.id,self.owner,self.foe;self.scene=DEFAULT[c] if self.mode=='replay' else self.mode;m=self.scene
        self.temp={};self.protection=set();self.deathtouch=set();self.trample=set();self.first=set();self.host=None;self.ice=0
        self.attackers=[];self.blocks={};self.pending=[];self.tokens={};self.loyalty={};self.poison=[0,0];self.sliver_grants=set();self.replacing=False
        self.add('ally','Sliver Construct' if c==VIRULENT else 'Grizzly Bears',p)
        self.add('enemy','Sliver Construct' if c==VIRULENT and m=='foe_hit' else 'Armored Cancrix',q)
        if c==CATHEDRAL:
            if m=='two':self.add('second','Hill Giant',p)
            if m=='mana':self.add('spend','Steel Wall',p,HAND)
            if m=='land_slot':self.add('extra_land','Forest',p,HAND)
        if c==ARCHANGEL:
            self.add('resting','Phyrexian Walker',p)
            if m=='two_sources':self.add('second_source',self.name,p,HAND)
            if m=='source_removed':self.add('bounce','Unsummon',p,HAND)
        if c==FUMIKO:
            if m in ('blocked_three','blocking_three'):
                self.add('enemy2','Phyrexian Walker' if m=='blocked_three' else 'Armored Cancrix',q)
                self.add('enemy3','Phyrexian Walker' if m=='blocked_three' else 'Armored Cancrix',q)
            if m=='blocked_three':self.add('second','Hill Giant',p)
            if m=='required_exclusions':
                self.add('wall','Wall of Stone',q);self.add('fresh','Grizzly Bears',q,HAND);self.add('tap','Unsummon',q,HAND)
        if c==KENTARO:
            if m in ('generic_samurai','printed_samurai','short_alt'):self.add('samurai','Devoted Retainer',p,HAND)
            elif m=='non_samurai':self.add('other_hand','Grizzly Bears',p,HAND)
            elif m=='foe_samurai':self.add('samurai','Devoted Retainer',q,HAND)
        if c==PALE:
            if m in ('own_destroy','foe_destroy','source_destroy'):self.add('kill','Doom Blade',p,HAND)
            if m=='artifact_destroy':self.add('artifact',"Accorder's Shield",q);self.add('kill_artifact','Disenchant',p,HAND)
            if m.startswith('mill'):
                self.add('miller','Millstone',p);self.add('top','Forest' if m=='mill_permanent' else 'Giant Growth',q,LIBRARY);self.add('next','Island',q,LIBRARY)
        if c==PENTARCH:
            self.rename('enemy','Giant Spider' if m.startswith('destroy') else 'Benalish Cavalry' if m=='enemy_flanking' else 'Armored Cancrix')
            if m=='destroy_enchantment':self.add('enchantment','Fecundity',p,HAND)
        if c==VIRULENT:
            if m=='non_sliver':self.add('non_sliver','Grizzly Bears',p)
            if m=='two_sources':self.add('second_source',self.name,p,HAND)
            if m=='high_power':self.add('grow','Giant Growth',p,HAND)
            if m=='noncombat':self.add('changer','Amoeboid Changeling',p);self.add('pinger','Prodigal Pyromancer',p)
        if c==LOYALIST:
            self.add('second','Hill Giant',p)
            if m=='token_block':self.add('raise','Raise the Alarm',q,HAND)
            if m=='first_strike':self.rename('enemy','Grizzly Bears')
            if m=='trample':self.rename('enemy','Suntail Hawk')
        for e in self.entities.values():
            if 'power' in e:e['damage']=0
        self.base={r:(e.get('power'),e.get('toughness')) for r,e in self.entities.items()}
    def stats(self,r):
        a,b=self.base[r];x,y=self.temp.get(r,(0,0));return a+x,b+y
    def move(self,r,z):
        if z==GRAVE and self.cards[r][2]==FIELD and (self.replacing or self.id==PALE and self.cards['source'][2]==FIELD):z=EXILE
        super().move(r,z)
    def state(self):
        # The shared ledger already certifies exact zones, identities, P/T,
        # sickness, damage and both mana pools. Tokens here have separate pins.
        saved=self.tokens;self.tokens={};super().state();self.tokens=saved
        for p in (0,1):self.emit('assert_poison',player=p,value=self.poison[p])
        for r in self.tokens:
            if self.cards[r][2]==FIELD:
                self.at(r,'csvid',TOKEN['csvid'])
                for prop in ('token','color','artifact'):self.emit('assert_matching_permanents',player=self.cards[r][1],index=TOKEN['csvid'],prop=prop,value=TOKEN[prop])
    def cast(self,r,target=None,*,color=None):
        n,p,z=self.cards[r];assert z==HAND;fee=cost_from_oracle(self.oracle[n]);self.fund(p,fee)
        if isinstance(target,int):self.emit('choose_player',player=p,value=target)
        elif target:self.emit('choose_target',target,player=p)
        self.emit('cast',r,value=1);self.pools[p]=list(ZERO);self.observe_mana()
        if color is not None:self.emit('choose_color',player=p,value=color)
        self.resolve();self.move(r,FIELD if any(k in self.oracle[n]['type_line'] for k in ('Creature','Artifact','Enchantment','Planeswalker')) else GRAVE)
        if 'Creature' in self.oracle[n]['type_line']:self.entities[r]['sick']=int('Haste' not in self.oracle[n].get('keywords',[]))
        if r=='second_source':self.emit('bind_permanent_copy',r,player=p,value=self.id,index=1)
    def start(self):
        self.emit('turn',player=self.owner);self.emit('present_ai_dialogs',value=1);self.fund(0,ZERO);self.fund(1,ZERO)
        if self.mode=='short_mana':
            pool=list(cost_from_oracle(self.oracle[self.name]));i=next(i for i,n in enumerate(pool) if n);pool[i]-=1;self.fund(self.owner,pool);self.emit('cast','source',value=0);self.state();return False
        if self.id==CATHEDRAL:self.emit('play_land','source',value=1);self.move('source',FIELD);self.entities['source']['tapped']=1;self.resolve()
        else:self.cast('source',color=3 if self.id==PENTARCH else None)
        self.state();return True
    def visit(self,p):
        assert p!=self.active and not self.pending;self.advance();self.clean_model();self.emit('untap_step',player=p)
        for r,(n,s,z) in self.cards.items():
            if s==p and z==FIELD:self.entities[r]['tapped']=0
        self.emit('turn',player=p,value=0);self.state()
    def clean_model(self):
        super().clean_model();self.first=set();self.sliver_grants=set()
    def is_sliver(self,r):return 'Sliver' in self.oracle.get(self.cards[r][0],{}).get('type_line','') or self.cards[r][0]=='Amoeboid Changeling' or r in self.sliver_grants
    def attack(self,refs,rejected=(),*,required=False,omission=False):
        self.attackers=list(refs);self.blocks={};self.emit('begin_required_attackers' if required else 'begin_attackers')
        if omission:self.emit('can_finish_attackers',value=0)
        for r in rejected:self.emit('attack',r,value=0)
        for r in refs:self.emit('attack',r,value=1);self.entities[r]['tapped']=1
        if required:self.emit('can_finish_attackers',value=1)
        self.emit('finish_attackers');self.resolve()
        if self.active==self.owner and len(refs)==1 and self.cards['source'][2]==FIELD:
            if self.id==CATHEDRAL:self.pump(refs[0],1,1)
            if self.id==ARCHANGEL:
                count=sum(s==self.owner and z==FIELD and 'power' in self.entities[r] for r,(n,s,z) in self.cards.items())
                sources=sum(n==self.name and s==self.owner and z==FIELD for n,s,z in self.cards.values());self.pump(refs[0],count*sources,count*sources)
        if self.id==LOYALIST and 'source' in refs and len(refs)>=3:
            for r,(n,p,z) in self.cards.items():
                if p==self.owner and z==FIELD and 'power' in self.entities[r]:self.trample.add(r);self.first.add(r)
        for r in refs:self.at(r,'attacking',1)
        self.state()
    def block(self,assignments=(),rejected=()):
        self.emit('begin_blockers')
        for b,a in rejected:self.emit('block',b,other=a,value=0)
        for b,a in assignments:self.emit('block',b,other=a,value=1);self.blocks.setdefault(a,[]).append(b)
        self.emit('advance_combat');self.resolve()
        involved=bool(self.blocks.get('source')) or any('source' in bs for bs in self.blocks.values())
        if self.cards['source'][2]==FIELD and involved and self.id in (FUMIKO,KENTARO,PALE):
            n=len(self.attackers) if self.id==FUMIKO else 1;self.pump('source',n,n)
        if self.id==PENTARCH and self.blocks.get('source'):
            for b in self.blocks['source']:
                if 'Flanking' not in self.oracle.get(self.cards[b][0],{}).get('keywords',[]):self.pump(b,-1,-1)
        for a in self.attackers:self.at(a,'blocked',int(a in self.blocks))
        self.state()
    def damage(self,r,n,*,source=None,deathtouch=False):
        if isinstance(r,int):self.life[r]-=max(0,n);return
        if self.cards[r][2]!=FIELD:return
        e=self.entities[r];e['damage']=e.get('damage',0)+max(0,n)
        if e['damage']>=self.stats(r)[1]:self.move(r,GRAVE)
    def poison_for_hit(self,target,n,source):
        if self.id!=VIRULENT or not isinstance(target,int) or n<=0 or not self.is_sliver(source):return
        count=sum(name==self.name and z==FIELD for name,p,z in self.cards.values());self.poison[target]+=count
    def finish(self):
        self.emit('combat_damage');self.replacing=self.id==PALE and self.cards['source'][2]==FIELD
        for first_round in (True,False):
            hits=[]
            for a in self.attackers:
                if self.cards[a][2]!=FIELD:continue
                ap=max(0,self.stats(a)[0]);bs=[b for b in self.blocks.get(a,[]) if self.cards[b][2]==FIELD]
                if (a in self.first)==first_round:
                    if a not in self.blocks:hits.append((1-self.active,ap,a))
                    elif not bs:
                        if a in self.trample:hits.append((1-self.active,ap,a))
                    else:
                        assert len(bs)==1;b=bs[0]
                        if a in self.trample:
                            lethal=max(0,self.stats(b)[1]-self.entities[b].get('damage',0));assigned=min(ap,lethal);hits.extend(((b,assigned,a),(1-self.active,ap-assigned,a)))
                        else:hits.append((b,ap,a))
                for b in bs:
                    if (b in self.first)==first_round:hits.append((a,max(0,self.stats(b)[0]),b))
            # All recipients in one native damage step use the same live sources.
            for r,n,s in hits:self.poison_for_hit(r,n,s)
            for r,n,s in hits:self.damage(r,n,source=s)
        self.replacing=False;self.emit('refresh');self.emit('assert_unused_choices',value=0);self.state();self.emit('end_combat');self.resolve();self.state()
    def combat(self,refs,blocks=(),rejected=(),**kwargs):self.attack(refs,**kwargs);self.block(blocks,rejected);self.finish();self.clean()
    def cathedral(self):
        m,p=self.scene,self.owner
        if m=='land_slot':self.emit('play_land','extra_land',value=0);self.state();return
        if m=='mana':
            self.mature();self.emit('require_can_activate','source',value=1);self.emit('activate','source',value=1);self.entities['source']['tapped']=1;self.pools[p][0]=1;self.state()
            # A real one-generic creature spends the generated colorless mana.
            self.emit('cast','spend',value=1);self.pools[p][0]=0;self.observe_mana();self.resolve();self.move('spend',FIELD);self.entities['spend']['sick']=1;self.state();return
        if m=='foe_attack':self.visit(self.foe);self.combat(['enemy']);return
        self.combat(['ally','second'] if m=='two' else ['ally'])
    def archangel(self):
        m=self.scene
        if m=='two_sources':self.cast('second_source');self.state()
        if m=='source_removed':self.cast('bounce','source');self.move('source',HAND);self.state()
        if m=='foe_attack':self.visit(self.foe);self.combat(['enemy']);return
        if m=='flying':self.mature();self.combat(['source'],rejected=[('enemy','source')]);return
        self.combat(['ally','resting'] if m=='two_attackers' else ['ally'])
    def fumiko(self):
        m=self.scene
        if m in ('blocking_three','required_exclusions'):
            self.visit(self.foe)
            if m=='required_exclusions':
                self.cast('fresh');self.state();self.attack(['enemy'],required=True,rejected=['wall','fresh'],omission=True);self.block();self.finish();self.clean();return
            self.combat(['enemy','enemy2','enemy3'],[('source','enemy')],required=True,omission=True);return
        if m=='owner_not_required':self.mature();self.attack(['ally'],required=True);self.block();self.finish();self.clean();return
        self.mature();self.combat(['source','ally','second'] if m=='blocked_three' else ['source'],[('enemy','source')])
    def kentaro(self):
        m,p=self.scene,self.owner
        if m=='bushido':self.mature();self.combat(['source'],[('enemy','source')]);return
        if m=='printed_samurai':self.cast('samurai');self.state();return
        if m in ('short_alt','non_samurai','foe_samurai'):
            self.fund(p,ZERO if m=='short_alt' else (2,0,0,0,0,0));self.emit('can_activate','source',value=0);self.state();return
        self.fund(p,(1,0,0,0,0,0));self.emit('require_can_activate','source',value=1);self.emit('choose_zone_card',player=p,value=self.rows['Devoted Retainer']['csvid']);self.emit('activate','source',value=1);self.pools[p]=list(ZERO);self.observe_mana();self.resolve();self.move('samurai',FIELD);self.entities['samurai']['sick']=1;self.emit('bind_permanent','samurai',player=p,value=self.rows['Devoted Retainer']['csvid']);self.state()
    def pale(self):
        m,p=self.scene,self.owner
        if m=='blocked':self.mature();self.combat(['source'],[('enemy','source')]);return
        if m=='blocks':self.visit(self.foe);self.combat(['enemy'],[('source','enemy')]);return
        if m=='artifact_destroy':self.cast('kill_artifact','artifact');self.move('artifact',GRAVE);self.state();return
        if m.startswith('mill'):
            self.fund(p,(2,0,0,0,0,0));self.emit('require_can_activate','miller',value=1);self.emit('choose_player',player=p,value=self.foe);self.emit('activate','miller',value=1);self.entities['miller']['tapped']=1;self.pools[p]=list(ZERO);self.observe_mana();self.emit('assert_stack',value=1);self.resolve();self.move('top',GRAVE);self.move('next',GRAVE);self.state();return
        target={'own_destroy':'ally','foe_destroy':'enemy','source_destroy':'source'}[m];self.cast('kill',target);self.move(target,GRAVE);self.state()
    def pentarch(self):
        m,p=self.scene,self.owner
        if m in ('flanking','enemy_flanking'):
            self.mature();self.combat(['source'],[('enemy','source')]);return
        if m=='defend':self.visit(self.foe);self.combat(['enemy'],[('source','enemy')]);return
        if m=='sick':self.fund(p,(0,0,0,0,0,2));self.emit('can_activate','source',value=0);self.state();return
        self.mature()
        if m=='wrong_color_target':self.fund(p,(0,0,0,0,0,2));self.emit('probe_activation_target','source',other='enemy',index=-1,value=0);self.state();return
        if m=='short_fee':self.fund(p,(0,0,0,0,0,1));self.emit('can_activate','source',value=0);self.state();return
        target='enemy'
        if m=='destroy_enchantment':
            self.cast('enchantment');target='enchantment';self.state()
        self.fund(p,(0,0,0,0,0,2));self.emit('require_can_activate','source',value=1);self.emit('probe_activation_target','source',other=target,index=-1,value=1);self.emit('choose_target',target,player=p);self.emit('activate','source',value=1);self.entities['source']['tapped']=1;self.pools[p]=list(ZERO);self.observe_mana();self.emit('assert_stack',value=1);self.resolve();self.move(target,GRAVE);self.state()
    def virulent(self):
        m,p=self.scene,self.owner
        if m=='two_sources':self.cast('second_source');self.state()
        if m=='high_power':self.cast('grow','ally');self.pump('ally',3,3);self.state()
        if m=='noncombat':
            self.emit('require_can_activate','changer',value=1);self.emit('choose_target','pinger',player=p);self.emit('choose_dialog',player=p,value=0);self.emit('activate','changer',value=1);self.entities['changer']['tapped']=1;self.emit('assert_stack',value=1);self.resolve();self.sliver_grants.add('pinger');self.state()
            self.emit('require_can_activate','pinger',value=1);self.emit('choose_player',player=p,value=self.foe);self.emit('activate','pinger',value=1);self.entities['pinger']['tapped']=1;self.emit('assert_stack',value=1);self.resolve();self.damage(self.foe,1);self.state();return
        if m=='foe_hit':self.visit(self.foe);self.combat(['enemy']);return
        if m=='non_sliver':
            # Existing native Grizzly witness is genuinely non-Sliver.
            self.combat(['enemy'] if self.active==self.foe else ['non_sliver']);return
        self.combat(['ally'],[('enemy','ally')] if m=='blocked' else [])
    def loyalist(self):
        m,p,q=self.scene,self.owner,self.foe
        if m=='token_block':
            self.cast('raise')
            for i in range(2):
                r=f'token{i}';self.emit('bind_permanent_copy',r,player=q,value=TOKEN['csvid'],index=i);self.cards[r]=['Soldier',q,FIELD];self.owners[r]=q;self.tokens[r]=True;self.entities[r]=dict(power=1,toughness=1,tapped=0,sick=1,damage=0);self.base[r]=(1,1)
            self.state()
        if m!='fresh':self.mature()
        refs=['source','ally'] if m=='two' else ['source','ally','second']
        blocks=[('enemy','ally')] if m in ('nontoken_block','first_strike','trample') else []
        rejected=[('token0','ally')] if m=='token_block' else []
        self.combat(refs,blocks,rejected)
        if m=='expiry':
            self.visit(q);self.visit(p);self.combat(['source'],[('enemy','source')])
    def run(self):
        if not self.start():return
        if self.mode=='replay':self.emit('capture');cut=len(self.steps)
        {CATHEDRAL:self.cathedral,ARCHANGEL:self.archangel,FUMIKO:self.fumiko,KENTARO:self.kentaro,PALE:self.pale,PENTARCH:self.pentarch,VIRULENT:self.virulent,LOYALIST:self.loyalist}[self.id]();self.state()
        if self.mode=='replay':
            tail=copy.deepcopy(self.steps[cut:]);self.emit('record_state');self.emit('ai_roundtrip');self.emit('restore');self.steps.extend(tail);self.emit('assert_recorded_state')

def expand(name,cid,d,shape,selected,rows,oracle):
    spec(d,oracle[name]);validate_witnesses(oracle,rows);names={r['csvid']:n for n,r in rows.items()};result=[]
    for v in selected:
        mode,p=v.rsplit('_',1);b=Board(rows[name],mode,int(p),rows,oracle);b.run()
        setup=[dict(ref=r,name=names[i],player=who,zone=ZONES[z]) for r,who,z,i,f in b.setup];assert all(f==0 for r,who,z,i,f in b.setup)
        result.append(dict(name=label(cid,mode,p),card=name,fixture='empty_main',seed=SEED,setup=setup,steps=b.steps,_recipe=dict(family=FAMILY,version=2,variant=v,params=d['params'],oracle_text=d['oracle_text'],untested_components=GAPS[cid])))
    return result

# Append-only exact followers; accepted pilot renderer/metadata stays unchanged.
PilotBoard,pilot_classify=Board,classify
PILOT_MODES=copy.deepcopy(MODES)
HATAMOTO,TAKENO,FRENZY,TAJIC=7289,7400,8930,13230
FOLLOW_MODES={HATAMOTO:('legendary_samurai','nonlegendary_samurai','legendary_other','foreign_support','support_removed','vigilance','bushido','replay','short_mana'),
 TAKENO:('bushido_one','bushido_five','enemy_samurai','other_type','source_excluded','combat','source_removed','replay','short_mana'),
 FRENZY:('own_unblocked','own_blocked','foe_unblocked','non_sliver','two_sources','source_removed','expiry','replay','short_mana'),
 TAJIC:('two','three','source_not_attacking','destroy','combat_indestructible','exile','expiry','replay','short_mana')}
MODES.update(FOLLOW_MODES);DEFAULT.update({HATAMOTO:'legendary_samurai',TAKENO:'bushido_five',FRENZY:'own_unblocked',TAJIC:'three'})
WITNESSES|={'Konda, Lord of Eiganjo','Isamaru, Hound of Konda','Swords to Plowshares'}
for c in FOLLOW_MODES:GAPS[c]=['Actual paid primary and supporting spells with real turns/combat, both seats. No counter/subtype/history setters or fabricated keyword triggers. Individual granted trigger stack identities, multiplayer and planeswalker defenders remain unobserved.']
GAPS[HATAMOTO]+=['Legendary and Samurai are independently pinned printed types. Support is actually cast; vigilance is proved by real attack without tap and the bushido reward expires separately from the static bonus.']
GAPS[TAKENO]+=['Supporting Samurai are actually paid and cast so native bushido initialization is real. Static expected bonus derives independently from each whole Oracle Bushido magnitude, excludes source/enemy/non-Samurai, and is distinguished from the later block trigger.']
GAPS[FRENZY]+=['All-controller grant, stacked sources, blocked/non-Sliver negatives and cleanup are tested. Unprinted hand-cycling route is not certified by an implementation-category query; no unsupported hand action is queued.']
GAPS[TAJIC]+=['Battalion requires this creature among at least three actual declared attackers. Indestructibility is tested by actual destroy spell and lethal combat; exile remains effective. Sacrifice and third-player declarations are explicit unobserved contrasts.']

def classify(r,c):
    if c in PILOT_MODES:return pilot_classify(r,c)
    x=profiles()['sources'].get(r.get('name'))
    if not x or c not in FOLLOW_MODES or x['registry']['csvid']!=c or not exact(x['oracle'],r) or r.get('layout')!='normal' or r.get('card_faces'):raise ValueError('whole pinned normal keyword-trigger follower required')
    return dict(csvid=c,mana_cost=r['mana_cost'],mechanism={HATAMOTO:'bushido_legendary_samurai_stats_vigilance',TAKENO:'bushido_other_own_samurai_magnitude',FRENZY:'all_sliver_unblocked_power',TAJIC:'indestructible_battalion_self_stats'}[c])

class FollowBoard(PilotBoard):
    def build(self):
        super().build();c,m,p,q=self.id,self.scene,self.owner,self.foe
        if c==HATAMOTO:
            if m!='bushido':
                name='Devoted Retainer' if m=='nonlegendary_samurai' else 'Isamaru, Hound of Konda' if m=='legendary_other' else 'Konda, Lord of Eiganjo'
                self.add('support',name,q if m=='foreign_support' else p,HAND)
            if m=='support_removed':self.add('bounce','Unsummon',p,HAND)
        if c==TAKENO:
            if m!='source_excluded':self.add('support','Konda, Lord of Eiganjo' if m=='bushido_five' else 'Isamaru, Hound of Konda' if m=='other_type' else 'Devoted Retainer',q if m=='enemy_samurai' else p,HAND)
            if m=='source_removed':self.add('bounce','Unsummon',p,HAND)
        if c==FRENZY:
            if m!='non_sliver':self.rename('ally','Sliver Construct')
            if m=='foe_unblocked':self.rename('enemy','Sliver Construct')
            if m=='two_sources':self.add('second_source',self.name,p,HAND)
            if m=='source_removed':self.add('bounce','Unsummon',p,HAND)
        if c==TAJIC:
            self.add('second','Hill Giant',p)
            if m=='source_not_attacking':self.add('third','Phyrexian Walker',p)
            if m=='destroy':self.add('kill','Doom Blade',q,HAND)
            if m=='exile':self.add('exile_spell','Swords to Plowshares',q,HAND)
        for e in self.entities.values():
            if 'power' in e:e.setdefault('damage',0)
        self.base={r:(e.get('power'),e.get('toughness')) for r,e in self.entities.items()}
    def bushido(self,r):
        import re
        match=re.search(r'\bBushido (\d+)\b',self.oracle.get(self.cards[r][0],{}).get('oracle_text',''))
        return int(match[1]) if match else 0
    def legendary_samurai(self):
        return any(p==self.owner and z==FIELD and 'Legendary' in self.oracle.get(n,{}).get('type_line','') and 'Samurai' in self.oracle.get(n,{}).get('type_line','') for n,p,z in self.cards.values())
    def stats(self,r):
        a,b=super().stats(r)
        if self.cards['source'][2]==FIELD:
            if self.id==HATAMOTO and r=='source' and self.legendary_samurai():a+=1;b+=2
            if self.id==TAKENO and r!='source' and self.cards[r][1]==self.owner and 'Samurai' in self.oracle.get(self.cards[r][0],{}).get('type_line',''):
                n=self.bushido(r);a+=n;b+=n
        return a,b
    def attack(self,refs,rejected=(),**unused):
        self.attackers=list(refs);self.blocks={};self.emit('begin_attackers')
        for r in rejected:self.emit('attack',r,value=0)
        for r in refs:
            self.emit('attack',r,value=1)
            vigilant='Vigilance' in self.oracle.get(self.cards[r][0],{}).get('keywords',[]) or self.id==HATAMOTO and r=='source' and self.legendary_samurai()
            self.entities[r]['tapped']=int(not vigilant)
        self.emit('finish_attackers');self.resolve()
        if self.id==TAJIC and 'source' in refs and len(refs)>=3:self.pump('source',5,5)
        for r in refs:self.at(r,'attacking',1)
        self.state()
    def block(self,assignments=(),rejected=()):
        self.emit('begin_blockers')
        for b,a in rejected:self.emit('block',b,other=a,value=0)
        for b,a in assignments:self.emit('block',b,other=a,value=1);self.blocks.setdefault(a,[]).append(b)
        self.emit('advance_combat');self.resolve()
        involved=set(self.blocks)|{b for bs in self.blocks.values() for b in bs}
        for r in involved:
            n=self.bushido(r)
            if n:self.pump(r,n,n)
        if self.id==FRENZY:
            count=sum(n==self.name and z==FIELD for n,p,z in self.cards.values())
            for r in self.attackers:
                if r not in self.blocks and self.is_sliver(r):self.pump(r,count,0)
        for a in self.attackers:self.at(a,'blocked',int(a in self.blocks))
        self.state()
    def damage(self,r,n,**kw):
        if isinstance(r,str) and self.cards[r][2]==FIELD and 'Indestructible' in self.oracle.get(self.cards[r][0],{}).get('keywords',[]):
            self.entities[r]['damage']=self.entities[r].get('damage',0)+max(0,n);return
        super().damage(r,n,**kw)
    def hatamoto(self):
        m=self.scene
        if 'support' in self.cards:
            if self.cards['support'][1]!=self.active:self.visit(self.foe)
            self.cast('support');self.state()
        if m=='support_removed':self.cast('bounce','support');self.move('support',HAND);self.state();return
        if m in ('vigilance','bushido'):
            self.mature();self.combat(['source'],[('enemy','source')] if m=='bushido' else [])
    def takeno(self):
        m=self.scene
        if 'support' in self.cards:
            if self.cards['support'][1]!=self.active:self.visit(self.foe)
            self.cast('support');self.state()
        if m=='source_removed':
            self.cast('bounce','source');self.move('source',HAND);self.state();self.mature();self.combat(['support']);return
        if m in ('combat','source_excluded'):
            self.mature();r='support' if m=='combat' else 'source';self.combat([r],[('enemy',r)] if m=='combat' else [])
    def frenzy(self):
        m=self.scene
        if m=='two_sources':self.cast('second_source');self.state()
        if m=='source_removed':self.cast('bounce','source');self.move('source',HAND);self.state()
        if m=='foe_unblocked':self.visit(self.foe);self.combat(['enemy']);return
        self.combat(['ally'],[('enemy','ally')] if m=='own_blocked' else [])
        if m=='expiry':self.visit(self.foe);self.visit(self.owner);self.combat(['ally'],[('enemy','ally')])
    def tajic(self):
        m=self.scene
        if m=='destroy':self.cast('kill','source');self.state();return
        if m=='exile':
            n=self.stats('source')[0];self.cast('exile_spell','source');self.move('source',EXILE);self.life[self.owner]+=n;self.state();return
        self.mature()
        refs=['source','ally'] if m=='two' else ['ally','second','third'] if m=='source_not_attacking' else ['source'] if m=='combat_indestructible' else ['source','ally','second']
        self.combat(refs,[('enemy','source')] if m=='combat_indestructible' else [])
        if m=='expiry':self.visit(self.foe);self.visit(self.owner);self.combat(['source'])
    def run(self):
        if not self.start():return
        if self.mode=='replay':self.emit('capture');cut=len(self.steps)
        {HATAMOTO:self.hatamoto,TAKENO:self.takeno,FRENZY:self.frenzy,TAJIC:self.tajic}[self.id]();self.state()
        if self.mode=='replay':
            tail=copy.deepcopy(self.steps[cut:]);self.emit('record_state');self.emit('ai_roundtrip');self.emit('restore');self.steps.extend(tail);self.emit('assert_recorded_state')

def expand(name,cid,d,shape,selected,rows,oracle):
    spec(d,oracle[name]);validate_witnesses(oracle,rows);names={r['csvid']:n for n,r in rows.items()};result=[]
    for v in selected:
        mode,p=v.rsplit('_',1);b=(PilotBoard if cid in PILOT_MODES else FollowBoard)(rows[name],mode,int(p),rows,oracle);b.run()
        setup=[dict(ref=r,name=names[i],player=who,zone=ZONES[z]) for r,who,z,i,f in b.setup];assert all(f==0 for r,who,z,i,f in b.setup)
        result.append(dict(name=label(cid,mode,p),card=name,fixture='empty_main',seed=SEED,setup=setup,steps=b.steps,_recipe=dict(family=FAMILY,version=2,variant=v,params=d['params'],oracle_text=d['oracle_text'],untested_components=GAPS[cid])))
    return result
