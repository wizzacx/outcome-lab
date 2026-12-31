if type=="object" and keys==["begin","denom","finish","intent","machine","quotedMinor"] and .intent=="book" then
{resource:.machine,start:.begin,end:.finish,currency:.denom,minor:.quotedMinor,action:"reserve"}
else null end
