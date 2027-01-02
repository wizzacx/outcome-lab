import { describe, expect, it } from 'vitest';
import { readFileSync } from 'node:fs';
import { validate } from '../src/validation/validator';
const fixture=JSON.parse(readFileSync(process.env.RENTAL_JSON,'utf8'));
const schema=JSON.parse(readFileSync(process.env.GS1_JSON_SCHEMA,'utf8'));
const ev=fixture.epcisBody.eventList;
function leg(row){
 return {type:'object',required:['type','action','bizStep','epcList','readPoint','bizTransactionList','sourceList','destinationList'],
 properties:{type:{const:'ObjectEvent'},action:{const:'OBSERVE'},bizStep:{const:'accepting'},
 epcList:{const:row.epcList},readPoint:{const:row.readPoint},bizTransactionList:{const:row.bizTransactionList},
 sourceList:{const:row.sourceList},destinationList:{const:row.destinationList}}}
}
const profile={type:'object',required:['epcisBody'],properties:{epcisBody:{type:'object',required:['eventList'],properties:{eventList:{type:'array',minItems:2,maxItems:2,items:[leg(ev[0]),leg(ev[1])]}}}}};
describe('Rental paired fixture local extension',()=>{
 it('valid official GS1 2.0.1 and custody profile',()=>{expect(validate(fixture,schema).success).toBe(true);expect(validate(fixture,profile).success).toBe(true)});
 it('wrong party valid standard but rejected by agreement profile',()=>{const bad=structuredClone(fixture);bad.epcisBody.eventList[0].destinationList[0].destination='urn:epc:id:pgln:0614141.00003';expect(validate(bad,schema).success).toBe(true);expect(validate(bad,profile).success).toBe(false)});
 it('pickup only structurally valid but not full return profile',()=>{const partial=structuredClone(fixture);partial.epcisBody.eventList.pop();expect(validate(partial,schema).success).toBe(true);expect(validate(partial,profile).success).toBe(false)});
 it('malformed action invalid standard',()=>{const bad=structuredClone(fixture);bad.epcisBody.eventList[0].action='invalid';expect(validate(bad,schema).success).toBe(false)});
});
