# Review candidate, not posted
**Potential recipient: GS1 EPCIS existing issue #282, after Mayank approves.**

The 2.0.1 distributed SHACL shapes (SHA-256 7db2547a7a55e7d6e6f19c0ad472d1f0987ef19f3d04a43b195bca55c0cc7f42) and current source pinned to 6f71468231838e424bb5dfa836e006e8dc69615c cannot load in PySHACL 0.40.2 or Jena 6.4.0. Reproducer (shape-only control, no EPCIS data required):

~~~sh
curl -fsSL https://ref.gs1.org/standards/epcis/2.0.1/epcis-shacl.ttl -o shapes.ttl
sha256sum shapes.ttl
printf '' > empty.ttl
shacl validate --shapes shapes.ttl --data empty.ttl
python -c "from pyshacl import validate;from rdflib import Graph;validate(Graph(),shacl_graph='shapes.ttl')"
~~~

Jena reports an object of sh:node that is a property shape; PySHACL reports NodeShape with sh:path. A graph inventory finds 21 invalid type/path combinations, 58 references from sh:node to path-bearing shapes and one sh:property reference to a node shape without a path. The structural_repair.py script generates the 80-replacement candidate diff without vendoring the official file. Both validators then load candidate, accept paired pickup/return example and reject a missing-eventTime control. They agree on 47 public documents (21 conform, 26 fail). An official GS1 example still fails quantity datatype, so this is a **structural loader repair only**, not complete validation, and needs maintainers' semantic review. No generic new issue; existing #282 asks for improvements and controls.

**Potential recipient: OpenEPCIS test resources.** Two new self-authored files under matching Capture/Documents basenames, both official schema valid; actual ResourceFinder pair-match and Event Sentry test controls pass. Include fixtures/RentalCustodyPickupReturn.{json,xml} and regenerate the resource list using upstream script. No actual physical event claimed; no converter/whole Maven build assertion. See README. A standards-backed illustrative fixture may be useful even where comparison shows parity. Before submission, review contribution/DCO and target version; no external action authorized by this document.
