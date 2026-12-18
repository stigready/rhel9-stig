# Changelog

Format based on [Keep a Changelog](https://keepachangelog.com/).

## [0.3.58] - 2026-12-18

### Security
- **Boot risk in `/etc/fstab`, every earlier version.** The mount-option tasks rewrote the `/etc/fstab` entry of each mount they changed with the live device name (for example `/dev/nvme1n1p1`) in place of its `UUID=` or `LABEL=` spec, and replaced its options with the live ones, dropping `nofail`, `subvol=`, `_netdev` and `x-systemd.*`. After a device rename (a disk added or removed, another instance type, NVMe renumbering), or with an optional disk missing, the host can fail to boot or stop in emergency mode. This release keeps the entry's spec, type, options and fsck order and only adds the rule's option. If you applied an earlier version, before the next reboot: back up `/etc/fstab` (`cp -a /etc/fstab /etc/fstab.bak`); for each entry that names a `/dev/` device, find that mount's own spec with `findmnt -no UUID <mountpoint>` (or `lsblk -f`) and put back `UUID=` or `LABEL=`; put back any option that was dropped (compare with a backup or your launch image's `/etc/fstab`); then run `systemctl daemon-reload` and `findmnt --verify`.
- **Host name resolution, versions 0.3.51 and earlier.** The name-resolution task replaced the whole `hosts:` line of `/etc/nsswitch.conf`, which removed any other source (`sss`, `resolve`, `mymachines`). Versions 0.3.0 and earlier wrote `files myhostname`, which also removed `dns`, so the host stopped resolving names through DNS; 0.3.1 to 0.3.51 wrote `files dns myhostname`. This release adds `dns` to the existing line and keeps every other source, in authselect's `user-nsswitch.conf` too. If you applied an earlier version, check the `hosts:` line: make sure it has `dns` and put back any other source you used (on an authselect system, in `/etc/authselect/user-nsswitch.conf`, then `authselect apply-changes`).

### Changed
- StigForge export refresh for `rhel9_stig` at `0.3.58`.


### Provenance

- Factory commit: `04ca94bc680b63827fcfb30b7b7e0023713af4d8`

## [0.3.51] - 2026-10-27

### Changed
- StigForge export refresh for `rhel9_stig` at `0.3.51`.

### Provenance

- Factory commit: `8e25cfbe2f728d01f4a83e9ecd222c5f20fae225`

## [0.3.49] - 2026-10-23

### Changed
- StigForge export refresh for `rhel9_stig` at `0.3.49`.

### Provenance

- Factory commit: `1b21040a6c4c57e62c7228a850656c3be000cd70`

## [0.3.48] - 2026-10-22

### Changed
- StigForge export refresh for `rhel9_stig` at `0.3.48`.

### Provenance

- Factory commit: `055cf3a4a0bb0069f7b8dfc298fc7075514fb561`

## [0.3.47] - 2026-10-20

### Changed
- StigForge export refresh for `rhel9_stig` at `0.3.47`.

### Provenance

- Factory commit: `d6a710db55ff9317d77d7d2060ffc1d0b078ca90`

## [0.3.46] - 2026-10-20

### Changed
- StigForge export refresh for `rhel9_stig` at `0.3.46`.

### Provenance

- Factory commit: `495048ce8cefef4a6672d1d40ce103f97954fa84`

## [0.3.45] - 2026-10-19

### Changed
- StigForge export refresh for `rhel9_stig` at `0.3.45`.

### Provenance

- Factory commit: `6ed85ba2eedde29ff204b78c293555567bbcf3a1`

## [0.3.44] - 2026-10-19

### Changed
- StigForge export refresh for `rhel9_stig` at `0.3.44`.

### Provenance

- Factory commit: `689bf2483d4e4545d3bed37e9023c3dab5dd07c7`

## [0.3.43] - 2026-10-19

### Changed
- StigForge export refresh for `rhel9_stig` at `0.3.43`.

### Provenance

- Factory commit: `3f18dde5e20690a58eb3247818a0812104c450f6`

## [0.3.42] - 2026-10-19

### Changed
- StigForge export refresh for `rhel9_stig` at `0.3.42`.

### Provenance

- Factory commit: `e07f386623f1f6fbecefcc1435539bc9a175cfdd`

## [0.3.41] - 2026-10-19

### Changed
- StigForge export refresh for `rhel9_stig` at `0.3.41`.

### Provenance

- Factory commit: `3ede14df7f99034ff9192cf842fc93a92dab6f70`

## [0.3.40] - 2026-10-19

### Changed
- StigForge export refresh for `rhel9_stig` at `0.3.40`.

### Provenance

- Factory commit: `51eeb182c2a9b3c82478ee54ac1b1a650eeaff2b`

## [0.3.39] - 2026-10-18

### Changed
- StigForge export refresh for `rhel9_stig` at `0.3.39`.

### Provenance

- Factory commit: `1252d9950351844d2026a96735d145fcae7ee1ad`

## [0.3.38] - 2026-10-18

### Changed
- StigForge export refresh for `rhel9_stig` at `0.3.38`.

### Provenance

- Factory commit: `a6d438f70c9b2c3784cf5ba0b6b8b277420c2082`

## [0.3.37] - 2026-10-18

### Changed
- StigForge export refresh for `rhel9_stig` at `0.3.37`.

### Provenance

- Factory commit: `b0492182116077a8a534b3a149002690d79264d8`

## [0.3.36] - 2026-10-17

### Changed
- StigForge export refresh for `rhel9_stig` at `0.3.36`.

### Provenance

- Factory commit: `a637196557195597f0b99a57d52d69a08d3c87ac`

## [0.3.35] - 2026-10-17

### Changed
- StigForge export refresh for `rhel9_stig` at `0.3.35`.

### Provenance

- Factory commit: `740f061c249b87ad1f7a249a92127dfa8a0ee215`

## [0.3.34] - 2026-10-16

### Changed
- StigForge export refresh for `rhel9_stig` at `0.3.34`.

### Provenance

- Factory commit: `88dbd81aaf2662b5edfe8276442bcac76d03cc18`

## [0.3.33] - 2026-10-16

### Changed
- StigForge export refresh for `rhel9_stig` at `0.3.33`.

### Provenance

- Factory commit: `6ac0366c316c968cd1edd620100e9fe2d9c923e2`

## [0.3.32] - 2026-10-16

### Changed
- StigForge export refresh for `rhel9_stig` at `0.3.32`.

### Provenance

- Factory commit: `7fec8dbf560df92bdd14766ed2e23cf1a033cbb7`

## [0.3.31] - 2026-10-15

### Changed
- StigForge export refresh for `rhel9_stig` at `0.3.31`.

### Provenance

- Factory commit: `9f8142b6fbbc52fee1d4f566a0102988e2a9aea5`

## [0.3.30] - 2026-10-15

### Changed
- StigForge export refresh for `rhel9_stig` at `0.3.30`.

### Provenance

- Factory commit: `47b95c40714610d3bc69e8bf49ad66de0eb18245`

## [0.3.29] - 2026-10-15

### Changed
- StigForge export refresh for `rhel9_stig` at `0.3.29`.

### Provenance

- Factory commit: `16242defcdcb4581bb827f25775d27d5946937bb`

## [0.3.28] - 2026-10-15

### Changed
- StigForge export refresh for `rhel9_stig` at `0.3.28`.

### Provenance

- Factory commit: `37ff3df3b4d8bcbce22867546d2f94eb80775bd2`

## [0.3.27] - 2026-10-15

### Changed
- StigForge export refresh for `rhel9_stig` at `0.3.27`.

### Provenance

- Factory commit: `38984168d9ce67295a959216743851f4b117e6a5`

## [0.3.26] - 2026-10-15

### Changed
- StigForge export refresh for `rhel9_stig` at `0.3.26`.

### Provenance

- Factory commit: `93f9af1e6dd1bba6aa73aec1f8658c10904f961a`

## [0.3.25] - 2026-10-15

### Changed
- StigForge export refresh for `rhel9_stig` at `0.3.25`.

### Provenance

- Factory commit: `602abed5e64d8014409b5fdc5627c95af86637bd`

## [0.3.24] - 2026-10-15

### Changed
- StigForge export refresh for `rhel9_stig` at `0.3.24`.

### Provenance

- Factory commit: `9c54ebbf544404253107593983b9f92ef00b448e`

## [0.3.22] - 2026-10-15

### Changed
- StigForge export refresh for `rhel9_stig` at `0.3.22`.

### Provenance

- Factory commit: `51aa3f6d1bffac9449b6fdac7c2cd827e4fed440`

## [0.3.21] - 2026-10-14

### Changed
- StigForge export refresh for `rhel9_stig` at `0.3.21`.

### Provenance

- Factory commit: `ee8e0ab796583fc3ac0805135db5addce78c534e`

## [0.3.20] - 2026-10-14

### Changed
- StigForge export refresh for `rhel9_stig` at `0.3.20`.

### Provenance

- Factory commit: `4bb1e9f6a3384721b787e728ab3cb4574b3b080e`

## [0.3.19] - 2026-10-14

### Changed
- StigForge export refresh for `rhel9_stig` at `0.3.19`.

### Provenance

- Factory commit: `131aa0c69f6288b05ca93ac905632f09d98f2a2e`

## [0.3.18] - 2026-10-14

### Changed
- StigForge export refresh for `rhel9_stig` at `0.3.18`.

### Provenance

- Factory commit: `711b991e8623a8d6b6d8497b68cb7e8cd7d39984`

## [0.3.17] - 2026-10-13

### Changed
- StigForge export refresh for `rhel9_stig` at `0.3.17`.

### Provenance

- Factory commit: `d32c173ff5542f28fab4c80fced650599ae23f3e`

## [0.3.16] - 2026-10-13

### Changed
- StigForge export refresh for `rhel9_stig` at `0.3.16`.

### Provenance

- Factory commit: `79d1c84643ba47f326f94b384ab92c554b782335`

## [0.3.15] - 2026-10-13

### Changed
- StigForge export refresh for `rhel9_stig` at `0.3.15`.

### Provenance

- Factory commit: `827d01573e162bbf9a498c3007cd4ba08c849d6d`

## [0.3.14] - 2026-10-13

### Changed
- StigForge export refresh for `rhel9_stig` at `0.3.14`.

### Provenance

- Factory commit: `446f7d0b2d50b200921700ca9191e254191e3069`

## [0.3.13] - 2026-10-13

### Changed
- StigForge export refresh for `rhel9_stig` at `0.3.13`.

### Provenance

- Factory commit: `b61d04a67489d7e305ed8a0b0b183128ee041e3e`

## [0.3.12] - 2026-10-13

### Changed
- StigForge export refresh for `rhel9_stig` at `0.3.12`.

### Provenance

- Factory commit: `af7d4cd7669ca9ebe91fb9424b61627e2e0124ba`

## [0.3.11] - 2026-10-13

### Changed
- StigForge export refresh for `rhel9_stig` at `0.3.11`.

### Provenance

- Factory commit: `134611244795e36326aa98d3539f14d86547acbb`

## [0.3.10] - 2026-10-13

### Changed
- StigForge export refresh for `rhel9_stig` at `0.3.10`.

### Provenance

- Factory commit: `65f73fb8a434bb844eeaf703184400d293b1abcd`

## [0.3.9] - 2026-10-13

### Changed
- StigForge export refresh for `rhel9_stig` at `0.3.9`.

### Provenance

- Factory commit: `7ffc7420f5d1b44cfad0f733a926ec1a6bfc7ee8`

## [0.3.8] - 2026-10-13

### Changed
- StigForge export refresh for `rhel9_stig` at `0.3.8`.

### Provenance

- Factory commit: `3a1573b60d84fd4d272a44a7dc42fc9150586dfb`

## [0.3.7] - 2026-10-13

### Changed
- StigForge export refresh for `rhel9_stig` at `0.3.7`.

### Provenance

- Factory commit: `c2e22025f5e6a2a6a6568426bc2f8d7e028c2e08`

## [0.3.6] - 2026-10-13

### Changed
- StigForge export refresh for `rhel9_stig` at `0.3.6`.

### Provenance

- Factory commit: `02902407784d466753ecdaf97fa5db4040c623b5`

## [0.3.5] - 2026-10-12

### Changed
- StigForge export refresh for `rhel9_stig` at `0.3.5`.

### Provenance

- Factory commit: `336dce42410a74ebf84c3ffdfeeaa46ec14a7108`

## [0.3.4] - 2026-10-12

### Changed
- StigForge export refresh for `rhel9_stig` at `0.3.4`.

### Provenance

- Factory commit: `36862dbb274fcb2b459ffd56ffde7f6d357ac644`

## [0.3.3] - 2026-10-11

### Changed
- StigForge export refresh for `rhel9_stig` at `0.3.3`.

### Provenance

- Factory commit: `01b17bb3b1afea0172a458e4b6939a28a8d5948d`

## [0.3.2] - 2026-10-06

### Changed
- StigForge export refresh for `rhel9_stig` at `0.3.2`.

### Provenance

- Factory commit: `ca7184140d15b42d7648291c4a61d617876f2d5c`

## [0.3.1] - 2026-09-20

### Changed
- StigForge export refresh for `rhel9_stig` at `0.3.1`.

### Provenance

- Factory commit: `9a161e04bbdab156d492c2cb0f6afb2ab43beb30`

## [0.3.0] - 2026-09-12

### Changed
- StigForge export refresh for `rhel9_stig` at `0.3.0`.

### Provenance

- Factory commit: `562a1f7c1a8e19235ee26e972174d1be6c88998c`

## [0.2.4] - 2026-07-30

### Changed
- StigForge export refresh for `rhel9_stig` at `0.2.4`.

### Provenance

- Factory commit: `7f7cafc85a392bf2a7eb04f1b979185dbcdf5530`

## [0.2.4-private-review] - 2026-07-29

### Changed
- StigForge export refresh for `rhel9_stig` at `0.2.4-private-review`.

### Provenance

- Factory commit: `c481b47d629f5bc2357a86a933aa6f94f5245fce`

## [0.2.3-private-review] - 2026-07-29

### Changed
- StigForge export refresh for `rhel9_stig` at `0.2.3-private-review`.

### Provenance

- Factory commit: `e8e323a3af3258bee63ebc1a873ba26c0cc12049`

## [0.2.2-private-review] - 2026-07-28

### Added

### Changed
- All CIS/STIG profiles apply SSG remediation via `stigforge_profile` task includes.

### Fixed
- CIS/STIG roles no longer point at empty `rules.yml` scaffold (remediation runs in verify).

### Provenance

- Factory commit: `5601d6c388051bf9f7636b086d93888a709b8b31`

## [0.2.1-private-review] - 2026-07-28

### Changed
- Galaxy-style layout: Ansible role at repository root; evidence under `compliance/`.
- Private review tag `v0.2.1-private-review` (supersedes nested `roles/<role>/` export).

## [0.2.0-private-review] - 2026-07-26

### Added
- First private StigForge export to `stigready/*` (factory review; nested role path).
