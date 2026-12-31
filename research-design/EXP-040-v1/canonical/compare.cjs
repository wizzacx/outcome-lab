// SPDX-License-Identifier: Apache-2.0
const fs=require("node:fs"),canonicalize=require("canonicalize")
const x=JSON.parse(fs.readFileSync(0,"utf8"))
process.stdout.write(JSON.stringify(x.map(v=>Buffer.from(canonicalize(v),"utf8").toString("hex"))))
