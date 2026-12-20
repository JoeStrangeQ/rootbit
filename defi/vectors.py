"""Independent Python integer oracle, sequential traces, and signed net token flows.
Positive flows enter the venue. Columns are group, action, scale, op, x,y,z,
four words before, four after, flow A/B, and an invalid x or y (both supplied).
"""
def step(name,idx,x,y,z,after,flow,bad):
    global state
    print(group,name,k,idx,x,y,z,*state,*after,*flow,*bad,sep=',')
    state=after
for k in (1,2,3):
    group='amm'
    state=(100000*k,180000*k,0,0)
    for i,n in enumerate([3000*k,1500*k]):
        r=list(state)
        out=r[1-i]*n*9970//(r[i]*10000+n*9970)
        r[1-i]-=out
        r[i]+=n
        r[i+2]+=n*30//10000
        assert r[0]*r[1]>=state[0]*state[1]
        step(['swap_a','swap_b'][i],i,n,out-1,0,tuple(r),(n,-out) if i==0 else (-out,n),(n,out+1))
    group='staking'
    state=(0,0,1,50000)
    step('stake',0,5000*k,0,10,(5000*k,0,10,50000),(5000*k,0),(0,0))
    step('claim',2,50*k,0,30,(5000*k,50*k,30,50000-50*k),(0,-50*k),(101*k,0))
    step('unstake',1,2000*k,0,40,(3000*k,100*k,40,50000-50*k),(-2000*k,0),(5001*k,0))
    group='lending'
    state=(0,20000*k,0,100000)
    step('deposit',0,10000*k,0,0,(10000*k,10000*k,0,100000),(10000*k,0),(20001*k,0))
    step('borrow',1,4000*k,0,0,(10000*k,10000*k,4000*k,100000-4000*k),(0,-4000*k),(5001*k,0))
    step('repay',2,2000*k,0,0,(10000*k,10000*k,2000*k,100000-2000*k),(0,2000*k),(4001*k,0))
    step('withdraw',3,6000*k,0,0,(4000*k,16000*k,2000*k,100000-2000*k),(-6000*k,0),(6001*k,0))
    group='book'
    state=(0,0,0,0)
    step('place',0,100*k,10,0,(10,100*k,0,0),(100*k,0),(100,0))
    step('second',1,200*k,12,0,(10,100*k,12,200*k),(200*k,0),(200,9))
    step('partial',2,25*k,11,0,(10,75*k,12,200*k),(-25*k,250*k),(25,9))
    step('cancel',4,200*k,12,0,(10,75*k,0,0),(-200*k,0),(200*k,11))
    step('replace',1,75*k,13,0,(10,75*k,13,75*k),(75*k,0),(75,9))
    step('fill',3,75*k,10,0,(13,75*k,0,0),(-75*k,750*k),(75*k,9))
