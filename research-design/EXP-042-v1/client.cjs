// Independent Node implementation of the JSON-RPC client, not a second A2A SDK.
const fs=require("fs"),crypto=require("crypto"),path=require("path");
const canonicalize=require(path.resolve(__dirname,"../EXP-040-v1/canonical/node_modules/canonicalize"));
const input=JSON.parse(fs.readFileSync(0,"utf8")), c=input.contract;
const hash=x=>crypto.createHash("sha256").update(x).digest("hex");
function checkReceipt(r){
  const [a,b,s]=r.split("."); const h=JSON.parse(Buffer.from(a,"base64url"));const v=JSON.parse(Buffer.from(b,"base64url"));
  const key=crypto.createPublicKey({key:Buffer.concat([Buffer.from("302a300506032b6570032100","hex"),Buffer.from(input.merchant_public,"hex")]),format:"der",type:"spki"});
  if(h.alg!=="EdDSA"||h.typ!=="oc-portable-commitment+jwt"||!crypto.verify(null,Buffer.from(a+"."+b),key,Buffer.from(s,"base64url")))throw Error("receipt signature");
  if(v.contract_sha256!==hash(canonicalize(c))||v.grant_sha256!==hash(input.grant)||v.transaction!==c.transaction||v.sub!==c.buyer||v.iss!=="https://merchant.example.invalid/commitment"||v.aud!=="https://merchant.example.invalid"||!(v.exp>Date.now()/1000))throw Error("receipt scope");
}
function payload(r=""){return {package:{profile:"oc-portable-v1",contract:c,grant:input.grant,receipt:r}}}
async function run(){
  const card=await fetch(input.origin+"/.well-known/agent-card.json").then(r=>r.json());
  const endpoint=card.supportedInterfaces[0].url; if(!endpoint.startsWith(input.origin+"/"))throw Error("unexpected interface");
  async function send(suffix,op,p,doc){
    const q={jsonrpc:"2.0",id:crypto.randomUUID(),method:"SendMessage",params:{message:{messageId:c.transaction+suffix,role:"ROLE_USER",parts:[{data:{op,payload:p,...(doc?{document:doc,mode:"valid"}:{})}}]},configuration:{acceptedOutputModes:["application/json"]}}};
    const r=await fetch(endpoint,{method:"POST",headers:{"Content-Type":"application/json","A2A-Version":card.supportedInterfaces[0].protocolVersion},body:JSON.stringify(q)}).then(r=>r.json());
    if(!r.result)throw Error(JSON.stringify(r.error));return {request:q,response:r,result:r.result.task.artifacts[0].parts[0].data};
  }
  const commit=await send("-node-commit","commit",payload());checkReceipt(commit.result.receipt);
  const exec=await send("-node-execute","execute",payload(commit.result.receipt),input.document);
  if(exec.result.state!=="done")throw Error("execution blocked");console.log(JSON.stringify({commit,exec,client:"Node independent JSON-RPC"}));
}
run().catch(e=>{console.error(e);process.exit(1)});
