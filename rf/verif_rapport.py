# independent check of claims made in words, from the raw S-parameters only
import numpy as np, skrf as rf
n=rf.Network("/home/nizar/Desktop/synth/rf/bfp420_2V_20mA.s2p");f=n.f;i=int(np.argmin(abs(f-2.4e9)));I=np.eye(2);W=2*np.pi*2.4e9;pol=lambda z:f"{abs(z):.3f}/{np.degrees(np.angle(z)):.1f}"
s2z=lambda S:50*np.linalg.solve(I-S,I+S);z2s=lambda Z:(Z/50-I)@np.linalg.inv(Z/50+I);Z=s2z(n.s[i])
# 1. "equivalent" oscillation conditions?
Z1,Zr=-27.8-79.5j,6.2+74.8j
for X in(74.8,79.5): zr=6.2+1j*X;g=(Z1-50)/(Z1+50)*(zr-50)/(zr+50);print("Xtot",round(X-79.5,1),"product",round(abs(g),2),"phase",round(np.degrees(np.angle(g)),1))
# 2. phase of the feedback voltage
h=-Z[1,0]/Z[1,1];print("1+h21",pol(1+h),"-> voltage on C2",round(np.degrees(np.angle(1+h))-90,0),"deg")
# 3. S12 of the transistor and of the oscillator
ze=1/(1/47+1j*W*1e-12);So=z2s(Z+ze);print("S12 alone",abs(n.s[i][0,1]).round(3),"oscillator",abs(So[0,1]).round(3))
# 4. inductance per mm of a 50 ohm track
print("nH per mm",50*np.sqrt(3.27)/299.792458)
# 5. detailed calculation for an appendix
z=Z.copy();z[0,0]+=10;S=z2s(z);a,b,c,d=S.ravel();D=a*d-b*c;K=(1-abs(a)**2-abs(d)**2+abs(D)**2)/2/abs(b*c);print("Z",np.round(z,2).tolist());print("S",[pol(x) for x in(a,b,c,d)],"D",pol(D),"K",K)
B1,C1=1+abs(a)**2-abs(d)**2-abs(D)**2,a-D*np.conj(d);B2,C2=1+abs(d)**2-abs(a)**2-abs(D)**2,d-D*np.conj(a);GS=(B1-np.sqrt(B1**2-4*abs(C1)**2))/2/C1;GL=(B2-np.sqrt(B2**2-4*abs(C2)**2))/2/C2;print("B1",B1,"C1",pol(C1),"GS",pol(GS),"| B2",B2,"C2",pol(C2),"GL",pol(GL))
for t,G in(("S",GS),("L",GL)): zz=(1+G)/(1-G);print("z"+t,np.round(zz,3),"y",np.round(1/zz,3))
g1=a+b*c*GL/(1-d*GL);g2=d+b*c*GS/(1-a*GS);print("check G1*",pol(np.conj(g1)),"G2*",pol(np.conj(g2)))
# 6. step in cents at the lowest notes
for m,f0 in(("A1",55),("E1",41.2)):print(m,"half step in cents",1200*np.log2(1+.122/f0))
# 7. gain circles / full gain with final parts Gamma
def GT(gs,gl):return 10*np.log10((1-abs(gs)**2)*abs(c)**2*(1-abs(gl)**2)/abs((1-a*gs)*(1-d*gl)-b*c*gs*gl)**2)
e=lambda m,q:m*np.exp(1j*np.radians(q));print("GT ideal",GT(GS,GL),"with standard values",GT(e(.336,-159),e(.196,58)),"50 ohm",GT(0,0))

# ---- second part: why -21 dB, and why the attenuator protects better
i=int(np.argmin(abs(n.f-2.4e9)));w=2*np.pi*2.4e9
dB=lambda x:round(20*np.log10(abs(x)),1)
A0=rf.network.s2a(n.s[i:i+1],50)[0]; Se=lambda z:np.array([[1,z],[0,1]],complex); Sh=lambda y:np.array([[1,0],[y,1]],complex)
def amp(cpl,loss,bias):
    c=lambda C:1/(1j*w*C); I=np.eye(2)
    L4=1j*w*1.2e-9+(.45 if loss else 0); L5=1j*w*1.8e-9+(.68 if loss else 0)
    M=[Se(c(10e-12)) if cpl else I,Sh(1j*w*1.3e-12),Se(L4),Se(10),Sh(1/6800) if bias else I,A0,Sh(1/(47+1j*w*22e-9)) if bias else I,Sh(1j*w*.2e-12),Se(L5),Se(c(10e-12)) if cpl else I]
    T=np.eye(2)
    for m in M:T=T@m
    return rf.network.a2s(T[None],50)[0]
for t,k in(("ideal parts, standard values",(0,0,0)),("+ coil losses",(0,1,0)),("+ bias network",(0,1,1)),("+ 10 pF coupling",(1,1,1)),("only coupling",(1,0,0)),("only bias",(0,0,1))):
    S=amp(*k);print(f"{t:32s} S21 {20*np.log10(abs(S[1,0])):.2f} S11 {dB(S[0,0])} S22 {dB(S[1,1])}")
G=lambda R:(R-50)/(R+50); d=G(200)-G(25)
print("dGL",round(d,3)); 
for t,a in(("ampli",13.9-22.8),("att",-14.5*2),("both",-.6-37.2)):print(t,"S12.S21",round(a,1),"dB ->",round(10**(a/20)*d,4))
