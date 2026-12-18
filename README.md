# RHEL 9 hardening role (`rhel9_stig`)

**Ansible hardening role** for **RHEL 9**, generated from the DISA STIG for Red Hat Enterprise Linux 9 profile (V2R10) in ComplianceAsCode SSG 0.1.83. SSG 0.1.83 implements V2R10 of this STIG. The publisher may have released a newer version, and this role follows ComplianceAsCode, not the publisher's current release.

Part of StigForge, StigReady's public Ansible roles. Role **`rhel9_stig`** · release **`0.3.58`**.

## Before you run this role

Each default below changes how a running host behaves. Read them before you apply the role to a host you depend on.

### The role enables FIPS mode, and it takes effect only after a reboot

_Requirement: DISA RHEL-09-671010 (ComplianceAsCode rule `enable_fips_mode`), severity high (CAT I)._

**What the role does.** Runs `fips-mode-setup --enable` when FIPS mode is not already on. If /boot is a separate filesystem, it also adds `boot=UUID=<the /boot UUID>` to the kernel arguments of every boot entry with `grubby`, so the host can still find /boot with FIPS on. The role does not reboot the host.

**Who is affected.** Every host the role is applied to. FIPS mode starts only at the next reboot; until then the host is not in FIPS mode. After the reboot, software and keys that use algorithms FIPS does not allow stop working. Check them before you reboot.

**How to change it.** FIPS mode cannot be switched off with a variable, and the role offers no way to skip it. To undo it on a host, run `fips-mode-setup --disable` yourself and reboot.

**Effect on compliance.** The rule's requirement text says FIPS mode is enabled at installation time (the installer booted with `fips=1`) and that enabling it on an existing system is not supported. Running this role on a host installed without `fips=1` does not make the host meet the rule.

### auditd halts the host when the audit log disk fills or fails

_Profiles: stig. Requirement: RHEL-09-653025 (disk_full_action), RHEL-09-653020 (disk_error_action), RHEL-09-653050 (admin_space_left_action)._

**What the role does.** Sets `disk_full_action = halt`, `disk_error_action = halt` and `admin_space_left_action = single` in /etc/audit/auditd.conf. A full or failing audit log disk shuts the host down, and free space below the admin_space_left threshold switches it to single-user mode, so that no audit record is lost.

**Who is affected.** Any host whose /var/log/audit can fill or fail. A halt shuts the host down, and its workloads with it. On EC2 the instance stops if its shutdown behaviour is stop (the default), and you can start it again. If its shutdown behaviour is terminate, or it is a Spot or Auto Scaling instance, it is terminated or replaced, and a root volume set to delete on termination is lost. Single-user mode stops sshd and the other services, so without a serial console you cannot reach the instance.

**How to change it.** Set `rhel9stig_var_auditd_disk_full_action: syslog` and `rhel9stig_var_auditd_disk_error_action: syslog` to log the problem and keep running. Set `rhel9stig_var_auditd_admin_space_left_action` to change the admin_space_left action. The role writes the value you set.

**Effect on compliance.** The STIG check text for RHEL-09-653025 and RHEL-09-653020 accepts SYSLOG, SINGLE or HALT, and this profile's OpenSCAP check passes any of the three, so `syslog` keeps both rules compliant. The STIG check text for RHEL-09-653050 expects `single`, and the OpenSCAP check passes only `single`. ComplianceAsCode's rule description also lists suspend and halt, but a scan reports either of them as failing.

### The role removes nfs-utils, tuned and gssproxy

_Requirement: RHEL-09-215025 (package_nfs-utils_removed), RHEL-09-215055 (package_tuned_removed), RHEL-09-215045 (package_gssproxy_removed)._

**What the role does.** Removes the nfs-utils, tuned and gssproxy packages if they are installed.

**Who is affected.** A host that mounts NFS shares (NFS client mounts need nfs-utils), a host whose performance depends on a tuned profile (the profile stops applying and the kernel defaults return), and a host that uses Kerberos-secured NFS or other GSS-proxied services (gssproxy). NFS client mounts are affected by the gssproxy removal too: nfs-utils requires gssproxy, and the gssproxy removal (RHEL-09-215045) runs before the nfs-utils one.

**How to change it.** Before the first run, set `rhel9stig_package_nfs_utils_removed: false`, `rhel9stig_package_tuned_removed: false` or `rhel9stig_package_gssproxy_removed: false` to keep that package, or set the matching STIG id (`rhel9stig_RHEL_09_215025`, `rhel9stig_RHEL_09_215055`, `rhel9stig_RHEL_09_215045`) to false. nfs-utils requires gssproxy, so to keep nfs-utils also set `rhel9stig_package_gssproxy_removed: false` (or `rhel9stig_RHEL_09_215045: false`); both rules then report as failing. If the role has already run, reinstall the package with `dnf install`.

**Effect on compliance.** With a variable set to false, the role no longer remediates that STIG rule, and an OpenSCAP scan reports it as failing.

### Passwords that root sets must meet the password quality rules

_Requirement: RHEL-09-611060 (ComplianceAsCode rule `accounts_password_pam_enforce_root`)._

**What the role does.** Adds `enforce_for_root` to /etc/security/pwquality.conf (creating the file if needed), where the libpwquality package is installed. pam_pwquality then rejects a password root sets (for root or for another user, with passwd) that fails the length and complexity rules, instead of only warning.

**Who is affected.** Administrators and provisioning scripts that set passwords as root through PAM (passwd): a password that does not meet the quality rules in /etc/security/pwquality.conf is now refused.

**How to change it.** Set `rhel9stig_accounts_password_pam_enforce_root: false` (or its STIG id, `rhel9stig_RHEL_09_611060: false`) before the first run. If the role has already run, delete the `enforce_for_root` line from /etc/security/pwquality.conf.

**Effect on compliance.** With `rhel9stig_accounts_password_pam_enforce_root` set to false, the role no longer remediates that STIG rule, and an OpenSCAP scan reports it as failing unless the host already meets it.

### rsyslog logs remote-access activity (auth, authpriv, daemon)

_Requirement: RHEL-09-652030 (ComplianceAsCode rule `rsyslog_remote_access_monitoring`)._

**What the role does.** Where rsyslog is installed, adds `auth.* /var/log/secure`, `authpriv.* /var/log/secure` and `daemon.* /var/log/messages` to /etc/rsyslog.conf if the line is not there. It checks /etc/rsyslog.conf and every *.conf file in /etc/rsyslog.d for a line for each facility, and adds the line when any one of them has none, so a facility already logged from another file can be logged twice. It also writes /etc/rsyslog.d/60-stigready-remote-access.conf with the line `auth.*;authpriv.*;daemon.* /var/log/secure`, and restarts rsyslog when that file changes.

**Who is affected.** Any host running rsyslog: authentication and daemon messages (logins, sudo, sshd) are also written to /var/log/secure and /var/log/messages, which grow faster, and a host that forwards those files sends more. Daemon messages go to /var/log/secure as well as /var/log/messages.

**How to change it.** Set `rhel9stig_rsyslog_remote_access_monitoring: false` (or its STIG id, `rhel9stig_RHEL_09_652030: false`) before the first run. If the role has already run, delete the three lines from /etc/rsyslog.conf, delete /etc/rsyslog.d/60-stigready-remote-access.conf, and restart rsyslog.

**Effect on compliance.** With `rhel9stig_rsyslog_remote_access_monitoring` set to false, the role no longer remediates that STIG rule, and an OpenSCAP scan reports it as failing unless the host already meets it.

### USBGuard allows only the USB devices present when the role runs

_Requirement: RHEL-09-291030 (ComplianceAsCode rule `usbguard_generate_policy`)._

**What the role does.** If /etc/usbguard/rules.conf is missing or empty, runs `usbguard generate-policy` and writes its output there (mode 0600): a policy that allows the USB devices connected at that moment and blocks every other one. A non-empty policy is left as it is. It then enables and starts the usbguard service.

**Who is affected.** A host where USB devices are connected later (keyboards, storage, security keys, smart-card readers, USB passthrough on a virtual machine): while the usbguard service runs, such a device is blocked until it is allowed. A cloud instance with no USB devices at hardening blocks every USB device.

**How to change it.** Set `rhel9stig_usbguard_generate_policy: false` (or its STIG id, `rhel9stig_RHEL_09_291030: false`) before the first run. If the role has already run, allow a device with `usbguard allow-device <id> -p`, or regenerate the policy with the devices attached: `usbguard generate-policy > /etc/usbguard/rules.conf`, then restart usbguard.

**Effect on compliance.** With `rhel9stig_usbguard_generate_policy` set to false, the role no longer remediates that STIG rule, and an OpenSCAP scan reports it as failing unless the host already meets it.

### sudo asks for the password again on every command

_Requirement: RHEL-09-432015 (ComplianceAsCode rule `sudo_require_reauthentication`)._

**What the role does.** Writes `Defaults timestamp_timeout=0` to /etc/sudoers (the value of `rhel9stig_var_sudo_timestamp_timeout`), checking that edit with visudo, and deletes every `Defaults ... timestamp_timeout` line from the files in /etc/sudoers.d (those deletions are not checked with visudo). With 0, sudo never caches a password: every sudo command prompts for it.

**Who is affected.** Administrators, and scripts or automation, that run sudo with a password: they are prompted on every command. A timestamp_timeout someone set in /etc/sudoers.d is removed. Users whose sudoers entry is NOPASSWD are not prompted either way.

**How to change it.** Set `rhel9stig_var_sudo_timestamp_timeout` to the number of minutes sudo should cache a password; the role writes that value. To leave sudo's timeout alone, set `rhel9stig_sudo_require_reauthentication: false` (or its STIG id, `rhel9stig_RHEL_09_432015: false`) before the first run.

**Effect on compliance.** With `rhel9stig_sudo_require_reauthentication` set to false, the role no longer remediates that STIG rule, and an OpenSCAP scan reports it as failing unless the host already meets it. A `rhel9stig_var_sudo_timestamp_timeout` other than the profile's value is written as set; a scan checks the profile's value, so it reports the rule as failing unless the scan is tailored to the same value.

### Failed passwords lock root too, and a locked account stays locked until an administrator unlocks it

_Profiles: stig. Requirement: RHEL-09-411080 (ComplianceAsCode rule `accounts_passwords_pam_faillock_deny_root`), RHEL-09-411090 (`accounts_passwords_pam_faillock_unlock_time`)._

**What the role does.** Configures pam_faillock to lock an account after `rhel9stig_var_accounts_passwords_pam_faillock_deny` (3) failed password attempts within `rhel9stig_var_accounts_passwords_pam_faillock_fail_interval` (900) seconds, adds `even_deny_root` so that root is locked the same way, and sets `unlock_time = 0` (the value of `rhel9stig_var_accounts_passwords_pam_faillock_unlock_time`), so a locked account is never unlocked automatically.

**Who is affected.** Any host where someone can reach a password prompt: the console, a serial console, SSH with password authentication on, and sudo and su, which ask for a password through the same PAM stack. Three wrong passwords, by mistake or on purpose, lock that account, root included, until an administrator runs `faillock --user <name> --reset`. Anyone who can reach the prompt can lock every account whose name they know. Keep a way in that does not need a locked account, or set a non-zero unlock time.

**How to change it.** Set `rhel9stig_var_accounts_passwords_pam_faillock_unlock_time` to a number of seconds (for example `900`) to unlock accounts automatically after that time; the role writes the value you set. To leave root out of the lockout, set `rhel9stig_accounts_passwords_pam_faillock_deny_root: false` (or its STIG id, `rhel9stig_RHEL_09_411080: false`) before the first run. To leave unlock_time alone, set `rhel9stig_accounts_passwords_pam_faillock_unlock_time: false`. On this role that variable also skips the `deny` and `fail_interval` lines, which the same task writes. If an account is already locked, unlock it with `faillock --user <name> --reset`.

**Effect on compliance.** The STIG check text for RHEL-09-411090 requires `unlock_time = 0`, so another value is a finding against the STIG. The OpenSCAP check of this profile accepts 0 or any larger value, so a scan still reports that rule as passing. With either variable set to false, the role no longer remediates that rule, and an OpenSCAP scan reports it as failing unless the host already meets it.

## Variables

- Per-rule toggles (not every task has one; `defaults/main.yml` lists those that do): `rhel9stig_<rule_id>: true|false`, with each `-` in the rule id written as `_`, e.g. `rhel9stig_firewalld_backend` for rule `firewalld-backend`; or by STIG id with `-` as `_`, e.g. `rhel9stig_<STIG_ID>: false`; global `stigforge_rules_enabled`
- Settings (the ComplianceAsCode `var_*` values): `rhel9stig_var_<name>`, listed in `defaults/main.yml`. The old unprefixed `var_<name>` is deprecated; it is still read when the prefixed variable is not set. `rhel9stig__ssg_default_var_<name>` holds the ComplianceAsCode value the setting falls back to; set the setting, not that key
- Errors: a rule task that raises an error is skipped and the run goes on to the next rule. Every such rule is recorded in `stigforge_failed_rules`, counted in `stigforge_failed_rule_count`, and reported at the end of the run by a task that shows CHANGED with a message starting `WARNING: N STIG/CIS rule(s) failed and were NOT applied:` followed by the list. By default (`stigforge_strict: false`) the play still succeeds, so check that task's result. Set `stigforge_strict: true` to fail the play when any rule failed; use it in CI and image builds so a rule that was not applied fails the build. Gathering package and service facts is not a rule: if it fails, the run stops, because no rule can be applied without them

## Prefer a ready-made image?

StigReady Applied AMIs for AWS are built with a pinned release of this role, scored with OpenSCAP in the
build, and come with a per-version evidence bundle on request. See [https://stigready.com/applied/](https://stigready.com/applied/).

## Requirements

- ansible-core 2.16 or later on the control node, and root on the target (`become: true`).
- These collections, which the role's tasks call. StigForge syntax-checks the role against these versions:

```bash
ansible-galaxy collection install ansible.posix:1.6.2 community.general:10.7.0
```

Example playbook:

```yaml
- hosts: hardened
  become: true
  roles:
    - rhel9_stig
```

The role has no rollback. Take a snapshot of the host first, and run the play with `--check` before you apply it.

## Install

This repository root **is** the Ansible role (Galaxy-style layout). Release metadata and the
scoring helper live under `compliance/` and are not loaded when the role runs.

From **GitHub** (public):

```yaml
# requirements.yml
roles:
  - src: https://github.com/stigready/rhel9-stig
    scm: git
    version: v0.3.58   # or an immutable commit SHA
    name: rhel9_stig
```

```bash
ansible-galaxy role install -r requirements.yml -p ./roles
ansible-playbook -i inventory site.yml   # role: rhel9_stig
```

## Verification status (this release)

This release carries no per-role OpenSCAP score, and no OpenSCAP results ship with it. A container
cannot evaluate most hardening rules, so the role is not scored here. To score a host you hardened
with it, see *Score it yourself*. `compliance/releases/0.3.58/manifest.json` records this.

## Exceptions (excluded from the score gate)

These rules are excluded from the OpenSCAP score gate. Most depend on the network or organization the AMI is deployed into, so the role leaves them to the AMI owner; where the role does enforce a control and only the scanner cannot confirm it, the table says so. Each is tracked in the StigForge policy for this role and listed in the image's POA&M. The shared cloud policy strips a further documented set (for example the bootloader password and smartcard rules).

| Rule | Requirement | What this role does | What the AMI owner does |
|---|---|---|---|
| `network_configure_name_resolution` | RHEL-09-252035 | Keeps `dns` in the `hosts:` line of /etc/nsswitch.conf and leaves /etc/resolv.conf as the build network provided it. It never empties the file and never writes a resolver address. | Configure at least two nameservers for your network after launch (a DHCP option set with two DNS servers, or NetworkManager / resolv.conf settings), as RHEL-09-252035 requires. |
| `selinux_context_elevation_for_sudo` | RHEL-09-431016 | Adds no sudoers line. SSG ships no Ansible remediation for this rule, so the role has nothing to strip; it deliberately does not write the line from the STIG fix text. | Map the administrator login to `sysadm_u` (`semanage login -a -s sysadm_u -r s0-s0:c0.c1023 %wheel`), allow SSH logins for it (`setsebool -P ssh_sysadm_login on`), then add the sudoers line from the STIG. |
| `sysctl_user_max_user_namespaces_no_remediation` | RHEL-09-213105 | Leaves `user.max_user_namespaces` at the system default; it does not set it to 0. Container tooling and browser sandboxes keep working. | If the host runs no containers or sandboxes, set `user.max_user_namespaces = 0` in a file under /etc/sysctl.d/ (and `sysctl -w user.max_user_namespaces=0` for the running system), as RHEL-09-213105 requires. |

## Reports & review

- **[reports/index.html](reports/index.html)** — HTML report index
- **[CHANGELOG.md](CHANGELOG.md)** — release notes

## Score it yourself

This repository ships no OpenSCAP results (see *Verification status*). To score a host you
hardened with this role, run `oscap xccdf eval` on it and score the `results.xml` with this role's
exception list: see **[compliance/README.md](compliance/README.md)**.

## Notices

StigForge and StigReady are independent. They are not affiliated with, endorsed by or certified by the Center for Internet Security, Inc. (CIS), the Defense Information Systems Agency (DISA), the U.S. Department of Defense, NIST, Red Hat or the ComplianceAsCode project. "CIS" and "CIS Benchmarks" are trademarks of the Center for Internet Security, Inc. DISA STIGs are DISA publications. Red Hat and Red Hat Enterprise Linux are trademarks or registered trademarks of Red Hat, Inc. or its subsidiaries in the United States and other countries. Linux is the registered trademark of Linus Torvalds in the U.S. and other countries. All trademarks are the property of their respective owners. This role applies ComplianceAsCode (SSG 0.1.83) remediation from SSG's DISA STIG for Red Hat Enterprise Linux 9 profile. An OpenSCAP score is a measurement, not a certification.

**Login banner.** `dconf_login_banner_contents` and `login_banner_contents` in `defaults/main.yml` default to the DoD Notice and Consent Banner (a U.S. Government information system warning). If the system is not a U.S. Government system, override them with your organization's own text. Overriding the banner text makes the OpenSCAP banner rules fail unless the scan's `login_banner_text` value is tailored to match it or those rules are recorded as exceptions.

## License

Copyright (c) 2026 StigReady.

SPDX licence expression: `MIT AND BSD-3-Clause`.

- **[LICENSE](LICENSE)** — the full text of both licences: MIT for StigReady's role packaging, and
  BSD-3-Clause for the task files derived from [ComplianceAsCode/content](https://github.com/ComplianceAsCode/content)
  (Copyright (c) 2012-2017, Red Hat, Inc.).
- **[NOTICE](NOTICE)** — which files carry the BSD-3-Clause terms, and third-party attribution

## Catalog

- [https://stigready.com/#stigforge](https://stigready.com/#stigforge)

