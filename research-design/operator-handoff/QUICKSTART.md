# Try the two-operator handoff

**This is a no-cost, synthetic, private-network rehearsal kit.** It is not a payment system, a production API or a claim of real independent firms. The aim is to make the next independent trial executable, not merely describe it. No external participant has been contacted or enrolled.

Two people or organizations each install the same pinned release on a machine they administer. The buyer and merchant generate their private keys locally; a reviewer needs only public evidence. Nobody shares a private key, database, bearer token or account. Use data that both participants consent to publish (the example is completely synthetic). Do not expose this development server on the open internet.

## 1. Set up once on each machine

From the checked-out repository root (Python 3.12):

```sh
python -m venv .venv
. .venv/bin/activate
python -m pip install -r infrastructure/contract-requirements.txt lxml==6.1.1
curl -fL https://docs.oasis-open.org/ubl/os-UBL-2.5/UBL-2.5.zip -o /tmp/ubl-25.zip
echo '5c90bbd9380cb9a3acf7aa357722c13fc61c1fff63cbf3f3b9649b91bef53f5d  /tmp/ubl-25.zip' | sha256sum -c -
mkdir -p /tmp/ubl-25
unzip -q /tmp/ubl-25.zip 'os-UBL-2.5/xsd/*' -d /tmp/ubl-25
SCHEMAS=/tmp/ubl-25/os-UBL-2.5/xsd/maindoc
```

On macOS use `shasum -a 256 -c -` instead of `sha256sum -c -`.

Buyer:

```sh
python infrastructure/operator_handoff.py init --role buyer --host localhost --private buyer-private --public buyer-public
```

Merchant, replacing `merchant.private.example` with the actual merchant's **private-network** DNS name. For a private local tunnel whose endpoint on the buyer is localhost, use `localhost` instead; the connecting hostname must match the certificate.

```sh
python infrastructure/operator_handoff.py init --role merchant --host merchant.private.example --private merchant-private --public merchant-public
```

Each command prints a public identity fingerprint. Exchange only the two `*-public` directories and confirm the exact fingerprints over a known independent channel (for example, an existing verified voice call). Save the other person's confirmed fingerprint as `BUYER_PIN` or `MERCHANT_PIN` in your shell. **Do not copy a pin from an unverified message that also supplies the key.** Private directories hold the role signing/TLS keys. They never leave their owner's machine. The buyer's owner and observer keys are distinct but both belong to the buyer; that is not third-party witness independence.

## 2. Agree first, then the merchant accepts

Buyer creates `contract.json`, replacing the order identifier with a fresh agreed one:

```json
{"order":"trial-001","domain":"digital-normalization","state":"due","input":[" Pear ","APPLE","Banana"]}
```

Agree on the meaning: deliver sorted, trimmed, lower-case strings. The buyer signs a contract-linked in-toto layout and creates an actual UBL order:

```sh
python infrastructure/operator_handoff.py request --private buyer-private --peer merchant-public --pin "$MERCHANT_PIN" --schemas "$SCHEMAS" --contract contract.json --out request
```

Send only the `request` directory to merchant through an agreed channel. Review the exact order before acceptance, then the merchant runs:

```sh
python infrastructure/operator_handoff.py accept --private merchant-private --peer buyer-public --pin "$BUYER_PIN" --schemas "$SCHEMAS" --request request --out response --delivery delivery
```

The merchant has generated the service artifact, signed the exact agreement/order response and digest. Send only `response` to the buyer; keep `delivery` on the merchant's machine. Use a fresh directory for each transaction. This fixture executes only supported synthetic predicates. It does not authorize money, legal commitments or physical activity. Change meaningful terms only by creating a new order and getting explicit acceptance.

## 3. Obtain evidence over a private authenticated connection

The operator can use a private network they already control or a mutually authorized private tunnel; do not expose a development server on a public address. If testing locally, keep the default loopback binding:

```sh
python infrastructure/operator_handoff.py serve --private merchant-private --peer buyer-public --pin "$BUYER_PIN" --delivery delivery --order trial-001 --port 8443
```

On a controlled private interface only, merchant may add `--bind <PRIVATE_IP> --private-network` and limit network access to the agreed peer; the TLS identity must match the URL hostname. Neither this CLI nor the researcher configures your firewall/tunnel or grants network access. This demo is not hardened against malicious traffic, flooding, key compromise or production certificate lifecycle failures.

Buyer retrieves the independently hosted artifact using mutual TLS (both clients present pinned certs). Replace the example origin with your verified private HTTPS origin; no redirects and no URLs supplied by untrusted contract data.

```sh
python infrastructure/operator_handoff.py observe --private buyer-private --peer merchant-public --pin "$MERCHANT_PIN" --schemas "$SCHEMAS" --request request --response response --out observed --url https://merchant.private.example:8443
```

For a local tunnel use `https://localhost:8443`. A successful request records real TLS version, peer cert fingerprint, HTTP status, observed bytes and signed receipt. A missing artifact (actual 404) produces an observed absence at that request, not proof of non-delivery forever. An unauthenticated or wrong certificate connection is refused; there is no successful observation to export. Stop the private server with Ctrl-C after trial.

## 4. Verify without private keys or network access

Give the reviewer only `buyer-public`, `merchant-public`, `request`, `response`, and optionally `observed`, along with the independently confirmed identity pins. The reviewer can reproduce actual signature and agreement checks offline while the agreed layout is current:

```sh
python infrastructure/operator_handoff.py verify --buyer buyer-public --merchant merchant-public --buyer-pin "$BUYER_PIN" --merchant-pin "$MERCHANT_PIN" --schemas "$SCHEMAS" --request request --response response --observed observed
```

The result is `confirmed`, `invalid`, `not-observed`, or `unknown`; omit `--observed` to see why a merchant's signed completion alone remains unknown. A nonzero CLI exit means trust/transport/setup refusal; a successful verification command does **not** imply the outcome was confirmed. The verifier does not execute arbitrary layout inspection commands: it compares the signed policy to the locally reproduced allowlisted layout first. The reviewer verifies signed witness assertions and data bytes, not a cryptographic proof that a real-world act happened. Once the layout expires, use a fresh trial for current authorization or inspect archived signatures with explicit historical limitations.

## 5. Measure onboarding, not just code execution

For the second synthetic service, use domain `local-custody-token` and a human-chosen synthetic token (replace `input` with `"token":"example-token"`). A digital token is not physical equipment custody. Treat this as a preparation exercise. A real independent service requires a separately agreed domain predicate and independently controlled evidence source.

For a blinded human comparison, each operator gets a domain/vocabulary change and records their own elapsed and active work in [trial-record-template.json](trial-record-template.json). The existing UBL/in-toto direct manual policy (`request --policy manual`) and compiled profile (`--policy compiled`) both use the same strong evidence and TLS gates. Randomize which path each participant tries first, have the reviewer withhold adverse-case labels, and preserve failures and assists. Running the prebuilt commands is not the integration-effort experiment; measure work to integrate and revise a separately defined real vocabulary/domain. Leave unmeasured fields null. See the [independent trial design](../durable-revocation-workflow/OPERATOR-TRIAL-PLAN.md) and consent requirements.

No private data or credentials should be published. Ask each participant for consent before sharing any identifying record or real service evidence. The lab makes no claim of real businesses, user consent, settlement, physical handover or production security from a same-host rehearsal.

The [held-out vocabulary revision design](HELD-OUT-TASK-DESIGN.md) specifies the next comparative task. The extension bench must be ready before measuring operator work.
