import numpy as np
from scipy.optimize import linprog


def linear_lab(resource=100):
    # Max 40x + 30y; 2x+y <= resource; x+2y <= 80.
    A=np.array([[2.,1.],[1.,2.]])
    b=np.array([float(resource),80.]); profit=np.array([40.,30.])
    solution=linprog(-profit,A_ub=A,b_ub=b,bounds=(0,None),method='highs-ds')
    vertices=[]
    lines=[(np.array([1.,0.]),0.),(np.array([0.,1.]),0.),(A[0],b[0]),(A[1],b[1])]
    for i,(u,c) in enumerate(lines):
        for v,d in lines[i+1:]:
            if abs(np.linalg.det(np.array([u,v])))<1e-8: continue
            p=np.linalg.solve(np.array([u,v]),[c,d])
            if np.all(p>=-1e-8) and np.all(A@p<=b+1e-8): vertices.append(p.tolist())
    center=np.mean(vertices,axis=0); vertices.sort(key=lambda p:np.arctan2(p[1]-center[1],p[0]-center[0]))
    table=np.array([[2.,1.,1.,0.,b[0]],[1.,2.,0.,1.,80.],[-40.,-30.,0.,0.,0.]])
    basis=['s₁','s₂']; labels=['x','y','s₁','s₂']; steps=[]
    for _ in range(8):
        step=dict(tableau=table.round(6).tolist(),basis=basis.copy())
        if min(table[-1,:-1])>=-1e-9: step['explanation']='Tous les coûts réduits sont positifs ou nuls : optimum atteint.'; steps.append(step); break
        col=int(np.argmin(table[-1,:-1])); ratios=[table[i,-1]/table[i,col] if table[i,col]>1e-9 else float('inf') for i in range(2)]; row=int(np.argmin(ratios))
        step['explanation']=f'{labels[col]} entre, {basis[row]} sort ; test du rapport minimal.'; step.update(pivot_row=row,pivot_col=col); steps.append(step)
        table[row]/=table[row,col]
        for i in range(3):
            if i!=row: table[i]-=table[i,col]*table[row]
        basis[row]=labels[col]
    return dict(resource=resource,vertices=vertices,solution=solution.x.tolist(),objective=float(-solution.fun),dual=(-solution.ineqlin.marginals).tolist(),steps=steps)
