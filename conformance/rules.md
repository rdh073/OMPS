# OMPS Conformance Rule Registry

> Generated from `omps/rules.py` via `python -m omps.rules`. Do not edit by hand.

| Rule ID | Severity | Level | Section | Summary |
|---|---|---:|---|---|
| `R-ADV-ACTOR` | warning | 0 | SPEC §17 | provenance.created_by.type SHOULD be a recommended actor type |
| `R-ADV-SOURCE` | warning | 0 | SPEC §17 | provenance.source.type SHOULD be a recommended source type |
| `R-ENUM` | error | 0 | SPEC §11/§13/§14/§15/§18 | A field value is not an allowed enum member |
| `R-EXPIRES-ORDER` | error | 1 | SPEC §16 | retention.expires_at must be after provenance.created_at |
| `R-JSON` | error | 0 | SPEC §7 | Document must be a JSON object |
| `R-LIMITS` | error | 1 | SPEC §26.6 | Document exceeds safe resource limits |
| `R-MINLENGTH` | error | 0 | SPEC §8 | A string is shorter than the minimum length |
| `R-PATTERN` | error | 0 | SPEC §29 | A field does not match the required pattern |
| `R-RANGE` | error | 0 | SPEC §17 | A number is outside the allowed range |
| `R-REQUIRED` | error | 0 | SPEC §8/§9 | A required field is missing |
| `R-SCHEMA` | error | 0 | SPEC Appendix A | Structural schema violation |
| `R-TIMESTAMP` | error | 0 | SPEC §6 | A timestamp must be RFC 3339 in UTC |
| `R-TYPE` | error | 0 | SPEC §8 | A field has the wrong JSON type |
| `R-VERSION-UNSUPPORTED` | error | 1 | SPEC §29 | omps_version is not interpretable by this implementation |
