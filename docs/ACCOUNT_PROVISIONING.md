# Assessment access

No BDM account provisioning is needed. Leave any existing accounts unchanged. Use [the local demo command](../README.md) to enable the profile selector.

The configured assessment database already has one manager. On an empty authorized installation only, after applying migration 0004 with separate approval, run `python -m scripts.auth_admin manager` in a private terminal. The helper accepts a username and hidden password, stores the Argon2id hash and refuses another manager. Choose a unique strong password. Never publish credentials. The previous bulk BDM provisioning command is obsolete for this assessment.
