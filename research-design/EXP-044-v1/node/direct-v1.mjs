// Independently maintained local-business schema v1 mapping.
export function mapV1(r, closed) {
  if (!closed(r, ["machine", "begin", "finish", "quotedMinor", "denom", "intent"]) || r.intent !== "book") return null;
  return {action:"reserve",resource:r.machine,start:r.begin,end:r.finish,currency:r.denom,minor:r.quotedMinor};
}
