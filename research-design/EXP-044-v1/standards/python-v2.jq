if type=="object" and keys==["asset","currency","from","price_minor","to","verb"] and .verb=="reserve-slot" then
{resource:.asset,start:.from,end:.to,currency:.currency,minor:.price_minor,action:"reserve"}
else null end
