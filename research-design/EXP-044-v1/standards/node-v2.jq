if type=="object" and keys==["activity","amount","currencyCode","unit","windowEnd","windowStart"] and .activity=="reserve-time" then
{resource:.unit,start:.windowStart,end:.windowEnd,currency:.currencyCode,minor:.amount,action:"reserve"}
else null end
