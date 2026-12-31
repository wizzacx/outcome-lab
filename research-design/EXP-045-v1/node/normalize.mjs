// Independent exact-decimal ingress. Do not parse numeric tokens through
// IEEE-754 before establishing that their mathematical value is a safe integer.
import fs from "node:fs";

const MAX_BYTES=65536;
const MAX_DEPTH=64;
const MAX_EXPONENT=10000;
const MAX_SAFE=9007199254740991n;

function integerLexeme(token) {
  const parts=/^(-?)(0|[1-9]\d*)(?:\.(\d+))?(?:[eE]([+-]?)(\d+))?$/.exec(token);
  if(!parts)throw Error("number syntax");
  const [,negative,i,f="",es="",ed="0"]=parts;
  const magnitude=ed.replace(/^0+/,"")||"0";
  // Bound before Number conversion: no huge integer allocation or exponentiation.
  if(magnitude.length>5||Number(magnitude)>MAX_EXPONENT)throw Error("exponent limit");
  const exponent=(es==="-"?-1:1)*Number(magnitude);
  let digits=(i+f).replace(/^0+/,"");
  if(!digits)return "0";
  const scale=exponent-f.length;
  if(scale<0){
    const remove=-scale;
    if(remove>=digits.length||/[^0]/.test(digits.slice(-remove)))throw Error("fractional value");
    digits=digits.slice(0,-remove);
  }else{
    if(digits.length+scale>16)throw Error("unsafe integer");
    digits+="0".repeat(scale);
  }
  if(digits.length>16||BigInt(digits)>MAX_SAFE)throw Error("unsafe integer");
  return (negative?"-":"")+digits;
}

class Parser {
  constructor(s){this.s=s;this.p=0;}
  skip(){while(/[\x20\x09\x0a\x0d]/.test(this.s[this.p]||""))this.p++;}
  take(c){this.skip();if(this.s[this.p]!==c)throw Error("unexpected token");this.p++;}
  string(){
    this.skip();
    if(this.s[this.p]!=='"')throw Error("expected string");
    const start=this.p++;
    while(this.p<this.s.length){
      const c=this.s[this.p++];
      if(c==='"') {
        const value=JSON.parse(this.s.slice(start,this.p));
        // Reject ambiguous Unicode scalar escapes across runtimes.
        if(!value.isWellFormed())throw Error("unpaired surrogate");
        return value;
      }
      if(c==="\\")this.p++;
    }
    throw Error("unterminated string");
  }
  value(depth){
    this.skip();
    const current=this.s[this.p];
    if(current==="{"){
      if(depth>MAX_DEPTH)throw Error("depth limit");
      this.p++;
      const members=new Map();
      this.skip();
      if(this.s[this.p]==="}") {this.p++;return "{}";}
      while(true){
        const k=this.string();
        if(members.has(k))throw Error("duplicate field");
        this.take(":");
        members.set(k,this.value(depth+1));
        this.skip();
        if(this.s[this.p]==="}") {this.p++;break;}
        this.take(",");
      }
      // Explicit key order avoids JS property-enumeration special treatment of
      // numeric-looking names. UTF-16 code unit sorting, as in JCS.
      return "{"+[...members.keys()].sort().map(k=>JSON.stringify(k)+":"+members.get(k)).join(",")+"}";
    }
    if(current==="["){
      if(depth>MAX_DEPTH)throw Error("depth limit");
      this.p++;
      const elements=[];
      this.skip();
      if(this.s[this.p]==="]") {this.p++;return "[]";}
      while(true){
        elements.push(this.value(depth+1));
        this.skip();
        if(this.s[this.p]==="]") {this.p++;break;}
        this.take(",");
      }
      return "["+elements.join(",")+"]";
    }
    if(current==='"')return JSON.stringify(this.string());
    for(const literal of ["true","false","null"]){
      if(this.s.startsWith(literal,this.p)){this.p+=literal.length;return literal;}
    }
    const re=/-?(?:0|[1-9]\d*)(?:\.\d+)?(?:[eE][+-]?\d+)?/y;
    re.lastIndex=this.p;
    const m=re.exec(this.s);
    if(!m)throw Error("unexpected token");
    this.p=re.lastIndex;
    return integerLexeme(m[0]);
  }
  parse(){
    this.skip();
    if(this.s[this.p]!=="{")throw Error("root must be object");
    const out=this.value(1);
    this.skip();
    if(this.p!==this.s.length)throw Error("trailing text");
    return out;
  }
}

try {
  // Read at most MAX_BYTES+1. Avoid buffering unbounded input.
  const input=Buffer.alloc(MAX_BYTES+1);
  let n=0;
  while(n<input.length){
    const got=fs.readSync(0,input,n,input.length-n,null);
    if(!got)break;
    n+=got;
  }
  if(n>MAX_BYTES)throw Error("request limit");
  const s=new TextDecoder("utf-8",{fatal:true,ignoreBOM:true}).decode(input.subarray(0,n));
  process.stdout.write(new Parser(s).parse()+"\n");
}catch{
  process.stdout.write("null\n");
}
