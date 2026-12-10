# DOC02: exact evidence bytes
Recover the 2026-12-10 Beelink synthetic DOC02 comparison and its later byte-preserving check. The fixture contains extracted synthetic text, the tagged tree and the empty untagged control. The standard-library codec packages bytes as Base64, byte count and SHA-256; the fixture must reject changed indentation, missing final LF and CRLF.
Run: python3 -m unittest tests.test_doc02_evidence_bytes
Scope: fixture transport and integrity only. No PDFs or PDF-generation tools here, no live data, no production change and no physical screen-reader result or conformance claim. Independent confirmation of the exact corrected tree was not established by this regression.
