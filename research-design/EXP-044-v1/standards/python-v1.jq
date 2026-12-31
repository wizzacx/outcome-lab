if type=="object" and keys==["ccy","ends","equipment","operation","price_cents","starts"] and .operation=="hold" then
{resource:.equipment,start:.starts,end:.ends,currency:.ccy,minor:.price_cents,action:"reserve"}
else null end
