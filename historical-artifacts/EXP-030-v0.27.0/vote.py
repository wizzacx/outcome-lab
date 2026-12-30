def vote(prior, shipment, deadline, reports):
    if (prior is not True or type(shipment)!=str or not shipment or
        type(deadline)!=int or deadline<=0 or type(reports)!=list or len(reports)!=3):
        return False,False
    seen=set()
    count=0
    for r in reports:
        if (type(r)!=dict or set(r)!={'id','shipment','elapsed'} or r['shipment']!=shipment
            or r['id'] not in ('A','B','C') or r['id'] in seen
            or type(r['elapsed'])!=int or r['elapsed']<=0):
            return False,False
        seen.add(r['id'])
        count+=r['elapsed']+250<=deadline
    return count>=2,count==3
