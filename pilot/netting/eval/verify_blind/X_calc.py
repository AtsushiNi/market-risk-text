import math
a=1.4;F=0.05
def mult(vc,addon):
    if addon==0: return 1
    return min(1, F+(1-F)*math.exp(vc/(2*(1-F)*addon)))
SD=lambda S,E:(math.exp(-0.05*S)-math.exp(-0.05*E))/0.05
sd1,sd2=SD(0,4),SD(0,7); print("SD",sd1,sd2)
mf3,mf4=math.sqrt(0.5),math.sqrt(0.75); mfm=1.5*math.sqrt(10/250); print("MF",mf3,mf4,mfm)
d1=-10000*sd1; d2=6000*sd2
fx3=5000; fx4=-3000
V=[120,-90,40,-20]
# Case A
ad=[abs(d1)*0.005, abs(d2)*0.005, fx3*mf3*0.04, abs(fx4)*mf4*0.04]
totA=0;totAL=0
for v,ao in zip(V,ad):
    m=mult(v,ao); e=a*(max(v,0)+m*ao); el=a*(max(v,0)+ao); totA+=e; totAL+=el
    print("A",v,round(ao,2),round(m,3),round(m*ao,2),round(e,2),round(el,2))
print("A tot",totA,totAL, totAL/totA)
def irEN(D2,D3): return math.sqrt(D2**2+D3**2+1.4*D2*D3)
def addon(mf_ir, mf3_, mf4_):
    ir=irEN(d1*mf_ir,d2*mf_ir)*0.005
    fx=abs(fx3*mf3_+fx4*mf4_)*0.04
    return ir,fx,ir+fx
irB,fxB,AB=addon(1,mf3,mf4); print("B EN",irEN(d1,d2),irB,fxB,AB, fx3*mf3+fx4*mf4)
EADB=a*(50+mult(50,AB)*AB); print("B EAD",EADB, EADB/totA)
print("same bucket IR addon", abs(d1+d2)*0.005)
print("gross addon", sum(ad), "IR",ad[0]+ad[1],"FX",ad[2]+ad[3])
irC,fxC,AC=addon(mfm,mfm,mfm); print("C addon",irC,fxC,AC)
RC=max(50-50,0+10-0,0); EADC=a*(RC+mult(0,AC)*AC); print("C EAD",EADC)
mD=mult(-100,AC); print("D mult",mD, mD*AC, a*(0+mD*AC))
print("E margined", a*(max(50,1010,0)+AC))
print("TH breakeven", EADB/a-AC-10)
print("C unmargined incl VM", a*(0+mult(0,AB)*AB))
# leverage
print("LR B",a*(50+AB),"LR C",a*(0+AC),"LR E",a*(50+AC))
for y in [-0.5,-1,-3,-5]: print(y, mult(y,1))
print("MF 10d unm",math.sqrt(10/250),"m",1.5*math.sqrt(10/250),"m20",1.5*math.sqrt(20/250))
print("ratios", a*(0+AC)/EADC, a*(0+AC)/(a*mD*AC), a*(50+AC)/EADB)
