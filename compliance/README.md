# Scoring this role

This repository ships **no OpenSCAP results**. A container cannot evaluate most hardening rules, so the role
is not scored here. `compliance/releases/<version>/manifest.json` records this for each release.

## Score a host you hardened

Apply the role to a host. In `compliance/verify.json`, select the profile key you applied, such as
`stig`. Run OpenSCAP with its `xccdf_profile_id` and the SCAP Security Guide (SSG) release named
in `ssg_version`. The `ssg_datastream` names the role's target distribution. A datastream used on another
distribution needs the same `xccdf_benchmark_id` and `xccdf_profile_id`.

```bash
sudo oscap xccdf eval --profile <xccdf_profile_id> --results results.xml <ssg-datastream.xml>
```

Score the results with this role's exception list (`compliance/exempt-rules.txt`). Use the same profile key
you selected above. The scorer checks the XCCDF benchmark and profile recorded in the result. The score reflects the
role exception list. StigReady AMI evidence uses the image's own scoring inputs.

```bash
make score-results RESULTS=results.xml PROFILE=stig
# or
python3 scripts/score-results.py --results results.xml --profile stig --verify-json compliance/verify.json
```

`score-results.py` parses the results with `defusedxml` when it is installed (`pip install defusedxml`) and falls
back to the standard library XML parser otherwise.

## Files

- `compliance/verify.json`: profiles, XCCDF ids, datastream names, SSG version, floor score
- `compliance/exempt-rules.txt`: rules excluded from the score, each explained in the README's *Exceptions* table
- `compliance/releases/<version>/manifest.json`: what each release contains
