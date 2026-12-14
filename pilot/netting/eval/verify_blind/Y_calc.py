import math
SD=lambda S,E:(math.exp(-0.05*S)-math.exp(-0.05*E))/0.05
dA=10000*SD(0,4); dB=8000*SD(0,3)
print("SD_A",SD(0,4),"dA",dA,"SD_B",SD(0,3),"dB",dB)
def mult(VC,addon,F=0.05):
    return min(1,F+(1-F)*math.exp(VC/(2*(1-F)*addon)))
def bucket(D1,D2,D3): return math.sqrt(D1**2+D2**2+D3**2+1.4*D1*D2+1.4*D2*D3+0.6*D1*D3)
# case1
aA=0.005*abs(bucket(0,dA,0)); eA=1.4*(250+aA)
aB=0.005*abs(bucket(0,-dB,0)); mB=mult(-150,aB); pB=mB*aB; eB=1.4*(0+pB)
print("case1 A addon",aA,"EAD",eA,"| B addon",aB,"mult",mB,"PFE",pB,"EAD",eB,"total",eA+eB,"PFEsum",aA+pB)
# case2
a2=0.005*bucket(0,dA-dB,0); e2=1.4*(100+a2); print("case2 EN",dA-dB,"addon",a2,"EAD",e2)
# case3
MFm=1.5*math.sqrt(10/250); a3=0.005*(dA-dB)*MFm; e3=1.4*(max(0,0)+mult(0,a3)*a3); print("MFm",MFm,"case3 addon",a3,"EAD",e3)
# case4
m4=mult(-50,a3); print("case4 mult",m4,"PFE",m4*a3,"EAD",1.4*m4*a3)
# case5
e5=1.4*(max(100,300,0)+a3); print("case5 EAD",e5,"ratio",e5/e2)
# MF crossover
print("crossover days", 250*MFm**2)
# 3' collateral
C=102*0.98; print("C",C,"RC",max(100-C,0),"EAD",1.4*(max(100-C,0)+a3))
print("lev 3'",1.4*(100+a3))
