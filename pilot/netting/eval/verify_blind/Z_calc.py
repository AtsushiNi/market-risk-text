import math
r=0.05
SD=lambda S,E:(math.exp(-r*S)-math.exp(-r*E))/r
F=0.05
def mult(V,C,A):
    if A==0: return 1
    return min(1,F+(1-F)*math.exp((V-C)/(2*(1-F)*A)))
trades={'T1':dict(ac='IR',N=10000,M=7,delta=-1,V=250),
        'T2':dict(ac='IR',N=8000,M=3,delta=+1,V=-180),
        'T3':dict(ac='FX',N=5000,M=1,delta=+1,V=90),
        'T4':dict(ac='FX',N=3000,M=0.5,delta=-1,V=-40)}
def d(t):
    return t['N']*SD(0,t['M']) if t['ac']=='IR' else t['N']
def MFu(t): return math.sqrt(min(max(t['M'],10/250),1))
for k,t in trades.items():
    print(k, 'SD', t['ac']=='IR' and round(SD(0,t['M']),4), 'd',round(d(t),1),'MF',round(MFu(t),4),'D',round(d(t)*t['delta']*MFu(t),1))
def bucket(M): return 1 if M<=1 else (2 if M<=5 else 3)
def addon(ts,MF):
    D={1:0,2:0,3:0}; fx=0
    for t in ts:
        e=d(t)*t['delta']*MF(t)
        if t['ac']=='IR': D[bucket(t['M'])]+=e
        else: fx+=e
    en=math.sqrt(max(0,D[1]**2+D[2]**2+D[3]**2+1.4*D[1]*D[2]+1.4*D[2]*D[3]+0.6*D[1]*D[3]))
    return 0.005*en+0.04*abs(fx), en, fx
A,en,fx=addon(trades.values(),MFu)
print('netted IR EN',round(en,1),'IR addon',round(0.005*en,2),'FX EN',round(fx,1),'FX addon',round(0.04*abs(fx),2),'agg',round(A,2))
V=sum(t['V'] for t in trades.values())
EADnet=1.4*(max(V,0)+mult(V,0,A)*A); print('V',V,'EAD net',round(EADnet,2))
tot_rc=tot_a=tot_pfe=tot_ead=tot_lev=0
for k,t in trades.items():
    a,_,_=addon([t],MFu); m=mult(t['V'],0,a); rc=max(t['V'],0)
    ead=1.4*(rc+m*a); lev=1.4*(rc+a)
    print(k,'RC',rc,'addon',round(a,2),'mult',round(m,3),'PFE',round(m*a,2),'EAD',round(ead,2),'LEV',round(lev,2))
    tot_rc+=rc;tot_a+=a;tot_pfe+=m*a;tot_ead+=ead;tot_lev+=lev
print('sum RC',tot_rc,'addon',round(tot_a,2),'PFE',round(tot_pfe,2),'EAD',round(tot_ead,2),'LEV',round(tot_lev,2),'ratio',round(EADnet/tot_ead,4))
MFm=lambda t,mpor=10: 1.5*math.sqrt(mpor/250)
Am,_,_=addon(trades.values(),MFm); print('MF m',MFm(None),'margined addon',round(Am,2))
def margined(V,C,TH,MTA,NICA,A):
    rc=max(V-C,TH+MTA-NICA,0); m=mult(V,C,A); return rc,m,m*A,1.4*(rc+m*A)
print('3a',[round(x,3) for x in margined(120,120,0,10,0,Am)])
print('3b',[round(x,3) for x in margined(120,320,0,10,200,Am)])
for h in [0.02]:
    C=120*(1-h)
    print('3c C',C,[round(x,3) for x in margined(120,C,0,10,0,Am)])
A20,_,_=addon(trades.values(),lambda t:MFm(t,20)); print('MPOR20 MF',round(MFm(None,20),4),'addon',round(A20,2),'3a EAD',round(margined(120,120,0,10,0,A20)[3],2))
# unmargined-basis cap with VM included
for TH in [0,100,200,300,500]:
    vm=max(120-TH,0)
    rc,m,p,e=margined(120,vm,TH,10,0,Am)
    cap=1.4*(max(120-vm,0)+mult(120,vm,A)*A)
    cap_novm=EADnet
    print('TH',TH,'VM',vm,'RC',rc,'pre',round(e,2),'cap(VM incl)',round(cap,2),'cap(no VM)',round(cap_novm,2),'EAD',round(min(e,cap),2))
print('TH breakeven', EADnet/1.4-10-Am)
# leverage
print('lev 3a',round(1.4*(0+Am),2),'3c',round(1.4*(120+Am),2),'3d',round(1.4*(120+Am),2),'3d unmargMF',round(1.4*(120+A),2))
# 3c capital with haircut: C=117.6 -> V-C=2.4 <TH+MTA 10
# T3 separate
rest=[trades[k] for k in ['T1','T2','T4']]
Ar,_,_=addon(rest,MFu); Vr=sum(t['V'] for t in rest)
e_rest=1.4*(max(Vr,0)+mult(Vr,0,Ar)*Ar)
print('rest V',Vr,'addon',round(Ar,2),'EAD',round(e_rest,2),'+T3 406 ->',round(e_rest+406.0,2))
