// SPDX-License-Identifier: Apache-2.0
// Audit actual operation histories against an explicit sequential service model.
// This is a retrospective external implementation check of EXP-038, not a new
// independent execution or proof of distributed-system correctness.
package main
import ("encoding/json";"flag";"fmt";"os";"path/filepath";"time";"crypto/sha256";"encoding/hex";"strings";"github.com/anishathalye/porcupine")
type Invocation struct {Path string `json:"path"`;Status int `json:"status"`;Request struct {Grant json.RawMessage `json:"grant"`} `json:"request"`;Call int64 `json:"invoke_ns"`;Return int64 `json:"return_ns"`}
type Case struct {Case string `json:"case"`; Tx string `json:"tx"`; Wire []Invocation `json:"wire"`}
type Group struct {Domain string `json:"domain"`; Policy string `json:"policy"`; Repeat int `json:"repeat"`; Cases []Case `json:"cases"`}
type Trace struct {Groups []Group `json:"groups"`}
type Input struct {Kind,Grant string}
type State struct {Chosen,Effect string}
type Result struct {Policy string `json:"policy"`; Domain string `json:"domain"`; Repeat int `json:"repeat"`; Tx string `json:"tx"`; Result string `json:"result"`}
func fp(b []byte)string{v:=sha256.Sum256(b);return hex.EncodeToString(v[:])}
var model=porcupine.Model{
 Init:func()interface{}{return State{}},
 Step:func(s,i,o interface{})(bool,interface{}){ st:=s.(State);in:=i.(Input);status:=o.(int);switch in.Kind{
 case "/commit":
  expected:=200;if st.Chosen!="" && st.Chosen!=in.Grant{expected=409}
  if status!=expected{return false,st}
  if status==200{st.Chosen=in.Grant}
 case "/perform":
  expected:=403;if st.Chosen==in.Grant && st.Chosen!=""{expected=200}
  if status!=expected{return false,st}
  if status==200{if st.Effect!="" && st.Effect!=in.Grant{return false,st};st.Effect=in.Grant}
 default:return false,st
 };return true,st},
 DescribeOperation:func(i,o interface{})string{v:=i.(Input);return fmt.Sprintf("%s grant=%s → %d",v.Kind,v.Grant[:12],o.(int))},
 DescribeState:func(s interface{})string{v:=s.(State);return fmt.Sprintf("committed=%s, effect=%s",v.Chosen,v.Effect)},
}
func main(){
 input:=flag.String("trace","","kernel trace JSON");out:=flag.String("out","","output directory");flag.Parse()
 if *input==""||*out==""{panic("trace and out required")}
 b,err:=os.ReadFile(*input);if err!=nil{panic(err)}
 var t Trace;if err=json.Unmarshal(b,&t);err!=nil{panic(err)};if err=os.Mkdir(*out,0755);err!=nil{panic(err)}
 rows:=[]Result{};visual:=map[string]bool{}
 for _,g:=range t.Groups{for _,c:=range g.Cases{if !strings.HasPrefix(c.Case,"race-"){continue};if len(c.Wire)!=4{panic("expected four operations per race")};ops:=[]porcupine.Operation{}
 grants:=map[string]int{}
 for _,w:=range c.Wire{grant:=fp(w.Request.Grant);id,ok:=grants[grant];if !ok{id=len(grants);grants[grant]=id}
 ops=append(ops,porcupine.Operation{ClientId:id,Input:Input{w.Path,grant},Call:w.Call,Output:w.Status,Return:w.Return})}
 if len(grants)!=2{panic("not two grants")}
 result,info:=porcupine.CheckOperationsVerbose(model,ops,2*time.Second);r:=Result{g.Policy,g.Domain,g.Repeat,c.Tx,string(result)};rows=append(rows,r)
 if !visual[g.Policy]{visual[g.Policy]=true;if err=porcupine.VisualizePath(model,info,filepath.Join(*out,g.Policy+".html"));err!=nil{panic(err)}}
 }}
 file,err:=os.Create(filepath.Join(*out,"history-results.json"));if err!=nil{panic(err)};defer file.Close()
 enc:=json.NewEncoder(file);enc.SetIndent("","  ");if err=enc.Encode(rows);err!=nil{panic(err)}
 for _,p:=range []string{"legacy-fixture","closed-kernel"}{counts:=map[string]int{};for _,r:=range rows{if r.Policy==p{counts[r.Result]++}};fmt.Println(p,counts)}
}
