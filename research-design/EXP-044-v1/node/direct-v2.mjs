// New local-business schema v2; no compatibility guess or alias.
export function mapV2(r, closed) {
  if (!closed(r, ["unit", "windowStart", "windowEnd", "amount", "currencyCode", "activity"]) || r.activity !== "reserve-time") return null;
  return {action:"reserve",resource:r.unit,start:r.windowStart,end:r.windowEnd,currency:r.currencyCode,minor:r.amount};
}
