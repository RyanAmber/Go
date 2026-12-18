import random
optimal=[1,-2,3,-4,5]
start=[0,0,0,0,0]
winners=[[]]
while optimal not in winners:
    print(start)
    mod1=start.copy()
    index=random.randint(0,4)
    if random.randint(0,1)==0:
        mod1[index]=mod1[index]+1
    else:
        mod1[index]=mod1[index]-1
    mod2=start.copy()
    index=random.randint(0,4)
    if random.randint(0,1)==0:
        mod2[index]=mod2[index]+1
    else:
        mod2[index]=mod2[index]-1
    dif1=0
    dif2=0
    for i in range(0,4):
        dif1+=abs(optimal[i]-mod1[i])**2
        dif2+=abs(optimal[i]-mod2[i])**2
    if dif2<dif1:
        winners.append(mod2)
        start=mod2
    else:
        winners.append(mod1)
        start=mod1
print(winners)
print(len(winners))