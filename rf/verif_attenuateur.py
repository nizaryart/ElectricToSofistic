# attenuator 75/130/75 by the course's own methods + source circle + full GT
import numpy as np, skrf as rf
Z1=Z2=75.;Z3=130.;S=Z1+Z2+Z3
Z=np.array([[Z1*(Z2+Z3)/S,Z1*Z2/S],[Z1*Z2/S,Z2*(Z1+Z3)/S]]);print("Z",Z.round(2).tolist(),"sum",S)
Y=np.linalg.inv(Z);print("Y mS",(Y*1e3).round(3).tolist())
Sh=lambda y:np.array([[1,0],[y,1]]);Se=lambda z:np.array([[1,z],[0,1]])
A=Sh(1/75)@Se(130)@Sh(1/75);print("ABCD",A.round(4).tolist(),"det",np.linalg.det(A).round(6))
a,b,c,d=A[0,0],A[0,1]/50,A[1,0]*50,A[1,1];D=a+b+c+d;print("reduced",a,b,c,d,"den",D,"S11",(a+b-c-d)/D,"S21",2/D,20*np.log10(2/D))
y=50/75;z=130/50;Sp=np.array([[-y/(y+2),2/(y+2)],[2/(y+2),-y/(y+2)]]);Ss=np.array([[z/(z+2),2/(z+2)],[2/(z+2),z/(z+2)]])
T=lambda s:np.array([[-(s[0,0]*s[1,1]-s[0,1]*s[1,0])/s[1,0],s[0,0]/s[1,0]],[-s[1,1]/s[1,0],1/s[1,0]]])
print("y",y,"z",z,"Sp",Sp.round(4).tolist(),"Ss",Ss.round(4).tolist());print("Tp",T(Sp).round(4).tolist(),"Ts",T(Ss).round(4).tolist())
P=T(Sp)@T(Ss);Q=P@T(Sp);print("Tp.Ts",P.round(4).tolist(),"T",Q.round(4).tolist());print("S",[(Q[0,1]/Q[1,1]).round(4),(np.linalg.det(Q)/Q[1,1]).round(4),(1/Q[1,1]).round(4),(-Q[1,0]/Q[1,1]).round(4)],"dB",20*np.log10(1/Q[1,1]))
n=rf.Network("/home/nizar/Desktop/synth/rf/bfp420_2V_20mA.s2p");i=int(np.argmin(abs(n.f-2.4e9)));I=np.eye(2);w=2*np.pi*2.4e9;pol=lambda z:f"{abs(z):.3f}/{np.degrees(np.angle(z)):.1f}"
Zt=50*np.linalg.solve(I-n.s[i],I+n.s[i])
Zo=Zt+1/(1/47+1j*w*1e-12);So=(Zo/50-I)@np.linalg.inv(Zo/50+I);p,q,r,s=So.ravel();De=p*s-q*r
print("osc S",[pol(x) for x in(p,q,r,s)],"D",pol(De));OL=np.conj(s-De*np.conj(p))/(abs(s)**2-abs(De)**2);OS=np.conj(p-De*np.conj(s))/(abs(p)**2-abs(De)**2)
print("load",pol(OL),abs(q*r)/abs(abs(s)**2-abs(De)**2),"source",pol(OS),abs(q*r)/abs(abs(p)**2-abs(De)**2),"|G2| at centre = S22",abs(s))
Za=Zt.copy();Za[0,0]+=10;a,b,c,d=((Za/50-I)@np.linalg.inv(Za/50+I)).ravel()
def GT(gs,gl):
    g1=a+b*c*gl/(1-d*gl);return[10*np.log10(x) for x in((1-abs(gs)**2)/abs(1-g1*gs)**2,abs(c)**2,(1-abs(gl)**2)/abs(1-d*gl)**2)]
e=lambda m,q:m*np.exp(1j*np.radians(q))
for t,x in(("50",(0,0)),("separate",(np.conj(a),np.conj(d))),("simult",(e(.344,-158.3),e(.199,56.8)))):v=GT(*x);print("GT",t,np.round(v,2),"=",round(sum(v),2))
