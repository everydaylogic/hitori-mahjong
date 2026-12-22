import json,re,collections
from mahjong.hand_calculating.hand import HandCalculator
from mahjong.hand_calculating.hand_config import HandConfig,OptionalRules
from mahjong.meld import Meld
C=HandCalculator()
def ml(m):
    k=m['k'];t={'chi':Meld.CHI,'pon':Meld.PON,'ankan':Meld.KAN,'minkan':Meld.KAN,'kakan':Meld.SHOUMINKAN}[k]
    return Meld(meld_type=t,tiles=sorted(m['ids']),opened=k!='ankan')
def run(d,cfg,ids,melds,win,dora):
    return C.estimate_hand_value(sorted(ids),win,melds=[ml(m) for m in melds],dora_indicators=dora,config=cfg)
def rules(o): return OptionalRules(has_open_tanyao=o['kuitan'],has_aka_dora=o.get('red',False),has_double_yakuman=False,kiriage=False)
bad=collections.Counter();ex=[];n=0
for d in json.load(open('synth.json')):
    ids=d['hand']+[d['win']]+[i for m in d['melds'] for i in m['ids']]
    r=run(d,HandConfig(is_tsumo=d['tsumo'],is_riichi=bool(d['riichi']),player_wind=d['seat'],round_wind=d['round'],options=rules(d['opts'])),ids,d['melds'],d['win'],d['di'])
    n+=1
    if r.error or not r.cost: p=None
    else:
        c=r.cost; p=[c['main']] if not d['tsumo'] or d['seat']==27 else [c['main'],c['additional']]
    if p!=d['pts']:
        bad['x']+=1
        if len(ex)<12: ex.append((p,d['pts'],r.error,r.han,r.fu,[str(y) for y in (r.yaku or [])],d['han'],d['fu'],d['yaku'],sorted(i//4 for i in d['hand']),d['win']//4,[(m['k'],m['t']) for m in d['melds']]))
print('synthetic',n,'mismatch',bad['x']);[print(e) for e in ex]
b=0;k=0
for d in json.load(open('wins.json')):
    ids=d['hand']+[d['win']]+[i for m in d['melds'] for i in m['ids']];Y=d['yaku']
    cfg=HandConfig(is_tsumo=d['tsumo'],is_riichi=d['riichi']==1,is_daburu_riichi=d['riichi']==2,is_ippatsu='一発' in Y,is_rinshan='嶺上開花' in Y,is_chankan='槍槓' in Y,is_haitei='海底摸月' in Y,is_houtei='河底撈魚' in Y,player_wind=d['seat'],round_wind=d['round'],options=rules(d['opts']))
    r=run(d,cfg,ids,d['melds'],d['win'],d['dora']+(d['ura'] if d['riichi'] and d['opts']['ippatsu'] else []))
    k+=1
    if r.error: p=None
    else:
        c=r.cost;p=[c['main']] if not d['tsumo'] or d['dealer'] else [c['additional'],c['main']]
    q=[int(x) for x in re.findall(r'\d+',d['text'])]
    if p!=q:
        b+=1
        if b<8: print('GAME',p,q,r.error,r.han,r.fu,r.yaku,d['han'],d['fu'],Y,d['hand'],d['win'],d['melds'])
print('games',k,'mismatch',b)
