// SPDX-License-Identifier: Apache-2.0
// Drop into pinned upstream Authelia OAuth2 provider root; use its actual parser,
// type handler, and assignment. No network OAuth flow or authentication claim.
package oauth2
import ("context";"encoding/json";"fmt";"testing";"strings")
func TestOutcomeRARProfile(t *testing.T){
  name:="https://example.invalid/outcome/commitment/v1";origin:="https://merchant.example.invalid"
  h:=&DefaultAuthorizationDetailsTypeHandler{Name:name,Locations:[]string{origin},Actions:[]string{"commit","execute"},Members:[]string{"terms_sha256","currency","max_minor"},Required:[]string{"identifier","actions","locations","terms_sha256","currency","max_minor"}}
  ctx:=context.Background()
  terms:=strings.Repeat("a",64)
  grant:=fmt.Sprintf(`[{"type":"%s","locations":["%s"],"actions":["commit","execute"],"identifier":"tx-alpha","terms_sha256":"%s","currency":"CAD","max_minor":200}]`,name,origin,terms)
  granted,err:=ParseAuthorizationDetails(grant);if err!=nil{t.Fatal(err)}
  if err=h.Validate(ctx,nil,granted[0]);err!=nil{t.Fatal(err)}
  valid:=strings.Replace(grant,`"commit","execute"`,`"execute"`,1)
  cases:=[]struct{tag,request string;want bool}{
   {"identical",grant,true},{"narrow_action",valid,true},
   {"expanded_action",strings.Replace(valid,`"execute"`,`"execute","refund"`,1),false},
   {"wrong_origin",strings.Replace(valid,origin,"https://other.example.invalid",1),false},
   {"wrong_transaction",strings.Replace(valid,"tx-alpha","tx-beta",1),false},
   {"changed_terms",strings.Replace(valid,terms,strings.Repeat("b",64),1),false},
   {"higher_bound",strings.Replace(valid,"200","201",1),false},
   {"lower_bound_is_domain_specific",strings.Replace(valid,"200","199",1),false},
   {"wrong_currency",strings.Replace(valid,"CAD","USD",1),false},
   {"duplicate_member",strings.Replace(valid,`"currency":"CAD"`,`"currency":"CAD","currency":"USD"`,1),false},
   {"missing_identifier",strings.Replace(valid,`"identifier":"tx-alpha",`,"",1),true},
  }
  rows:=[]map[string]any{}
  for _,c:=range cases{requested,err:=ParseAuthorizationDetails(c.request)
   var assigned AuthorizationDetails
   if err==nil {assigned,err=h.Assign(ctx,nil,granted,requested)}
   ok:=err==nil
   rows=append(rows,map[string]any{"case":c.tag,"expected":c.want,"accepted":ok,"request":c.request,"assigned":assigned})
   if ok!=c.want{t.Errorf("%s expected=%v observed=%v error=%v",c.tag,c.want,ok,err)}
  }
  b,_:=json.Marshal(rows);fmt.Println("OUTCOME_RAR_RESULTS "+string(b))
}
