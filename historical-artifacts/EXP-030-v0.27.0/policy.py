def decide(prior, shipment, deadline, reports):
    hold=(False,False)
    if (prior is not True or type(shipment)!=str or not shipment or
        type(deadline)!=int or deadline<=0 or type(reports)!=list or not 1<=len(reports)<=3):
        return hold
    seen=set()
    yes=0
    for r in reports:
        if (type(r)!=dict or set(r)!={'id','shipment','elapsed'} or r['shipment']!=shipment
            or r['id'] not in ('A','B','C') or r['id'] in seen
            or type(r['elapsed'])!=int or r['elapsed']<=0):
            return hold
        seen.add(r['id'])
        yes+=r['elapsed']+250<=deadline
    return yes>=2,yes*2>len(reports)
