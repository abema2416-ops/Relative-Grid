# One formula, one action: z -> c + (z-c)*exp(i*theta*s(|z-c|)). Checks: area kept, inverse exact, spokes stay whole.
import numpy as np
c=3+2j; r0,r1=4.0,5.0
s=lambda r: np.clip((r-r0)/(r1-r0),0,1)
sw=lambda z,th: c+(z-c)*np.exp(1j*th*s(abs(z-c)))
th=np.radians(30); rng=np.random.default_rng(0)
z=c+rng.uniform(-8,8,200000)+1j*rng.uniform(-8,8,200000); z=z[(abs(abs(z-c)-r0)>1e-3)&(abs(abs(z-c)-r1)>1e-3)]
h=1e-6; dx=(sw(z+h,th)-sw(z-h,th))/(2*h); dy=(sw(z+1j*h,th)-sw(z-1j*h,th))/(2*h)
J=(dx.conjugate()*dy).imag; print('площадь: множитель от',J.min().round(5),'до',J.max().round(5))
print('обратное действие, ошибка:',abs(sw(sw(z,th),-th)-z).max())
for n in (8,100):
    gap=0
    for k in range(n):
        t=np.linspace(0,8,8001); p=sw(c+t*np.exp(2j*np.pi*k/n),th); gap=max(gap,abs(np.diff(p)).max())
    print('лучей',n,'наибольший разрыв вдоль луча',round(gap,4),'(шаг был 0.001)')
hard=lambda z: np.where(abs(z-c)>r0, c+(z-c)*np.exp(1j*th), z)
t=np.linspace(0,8,8001); print('жёсткий поворот внешней части: разрыв луча',abs(np.diff(hard(c+t+0j))).max().round(3))
# plain rotation breaks doubling: square n x n, rotated by 45 degrees, distinct column lengths
for n in (5,11,21,41):
    R=n*0.75; X=np.arange(-n,n+1); co=set()
    for x in X:
        y=X; u=(x+y)/np.sqrt(2); v=(y-x)/np.sqrt(2); k=int(((abs(u)<=n/2)&(abs(v)<=n/2)).sum())
        if k: co.add(k)
    print(f'квадрат {n}x{n} (2 растяжения) + поворот 45°: разных высот',len(co),'предел удвоения за 3 действия: 4')
