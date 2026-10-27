# rhel9_stig — Ansible role (rhel9-stig)

**Ansible hardening role** for **RHEL 9**, generated from the DISA STIG for Red Hat Enterprise Linux 9 profile in ComplianceAsCode SSG 0.1.82. Suitable for playbooks, Packer/Ansible provisioners, and golden-image pipelines. Search keywords: `ansible`, `ansible-role`, `compliance`, `devsecops`, `disa`, `disa-stig`, `hardening`, `infrastructure`, `openscap`, `redhat`, `rhel`, `rhel9`, `security`, `stig`.

StigForge-exported Ansible role **`rhel9_stig`** · release **`0.3.51`**.
Matrix cell status: **`green`**.

## Before you run this role

Each default below changes how a running host behaves. Read them before you apply the role to a host you depend on.

### auditd halts the host when the audit log disk fills or fails

_Profiles: stig. Requirement: RHEL-09-653025 (disk_full_action), RHEL-09-653020 (disk_error_action), RHEL-09-653050 (admin_space_left_action)._

**What the role does.** Sets `disk_full_action = halt`, `disk_error_action = halt` and `admin_space_left_action = single` in /etc/audit/auditd.conf. A full or failing audit log disk shuts the host down, and free space below the admin_space_left threshold switches it to single-user mode, so that no audit record is lost.

**Who is affected.** Any host whose /var/log/audit can fill or fail. A halt shuts the host down, and its workloads with it. On EC2 the instance stops if its shutdown behaviour is stop (the default), and you can start it again. If its shutdown behaviour is terminate, or it is a Spot or Auto Scaling instance, it is terminated or replaced, and a root volume set to delete on termination is lost. Single-user mode stops sshd and the other services, so without a serial console you cannot reach the instance.

**How to change it.** Set `var_auditd_disk_full_action: syslog` and `var_auditd_disk_error_action: syslog` to log the problem and keep running. Set `var_auditd_admin_space_left_action` to change the admin_space_left action. The role writes the value you set.

**Effect on compliance.** The STIG check text for RHEL-09-653025 and RHEL-09-653020 accepts SYSLOG, SINGLE or HALT, and this profile's OpenSCAP check passes any of the three, so `syslog` keeps both rules compliant. The STIG check text for RHEL-09-653050 expects `single`, and the OpenSCAP check passes only `single`. ComplianceAsCode's rule description also lists suspend and halt, but a scan reports either of them as failing.

### The role removes nfs-utils, tuned and gssproxy

_Requirement: RHEL-09-215025 (package_nfs-utils_removed), RHEL-09-215055 (package_tuned_removed), RHEL-09-215045 (package_gssproxy_removed)._

**What the role does.** Removes the nfs-utils, tuned and gssproxy packages if they are installed.

**Who is affected.** A host that mounts NFS shares (NFS client mounts need nfs-utils), a host whose performance depends on a tuned profile (the profile stops applying and the kernel defaults return), and a host that uses Kerberos-secured NFS or other GSS-proxied services (gssproxy). NFS client mounts are affected by the gssproxy removal too: nfs-utils requires gssproxy, and the gssproxy removal (RHEL-09-215045) runs before the nfs-utils one.

**How to change it.** Before the first run, set `rhel9stig_package_nfs_utils_removed: false`, `rhel9stig_package_tuned_removed: false` or `rhel9stig_package_gssproxy_removed: false` to keep that package, or set the matching STIG id (`rhel9stig_RHEL_09_215025`, `rhel9stig_RHEL_09_215055`, `rhel9stig_RHEL_09_215045`) to false. nfs-utils requires gssproxy, so to keep nfs-utils also set `rhel9stig_package_gssproxy_removed: false` (or `rhel9stig_RHEL_09_215045: false`); both rules then report as failing. If the role has already run, reinstall the package with `dnf install`.

**Effect on compliance.** With a variable set to false, the role no longer remediates that STIG rule, and an OpenSCAP scan reports it as failing.

## Prefer a ready-made image?

StigReady Applied AMIs for AWS are built with a pinned release of this role, scored with OpenSCAP in the
build, and come with a per-version evidence bundle on request. See [https://stigready.com/applied/](https://stigready.com/applied/).

## Install

This repository root **is** the Ansible role (Galaxy-style layout). Release metadata and the
scoring helper live under `compliance/` and are not loaded when the role runs.

From **GitHub** (public):

```yaml
# requirements.yml
roles:
  - src: https://github.com/stigready/rhel9-stig
    scm: git
    version: v0.3.51   # or an immutable commit SHA
    name: rhel9_stig
```

```bash
ansible-galaxy role install -r requirements.yml -p ./roles
ansible-playbook -i inventory site.yml   # role: rhel9_stig
```

## Verification status (this release)

This release carries no per-role OpenSCAP score, and no OpenSCAP results ship with it. A container
cannot evaluate most hardening rules, so the role is not scored here. To score a host you hardened
with it, see *Score it yourself*. `compliance/releases/0.3.51/manifest.json` records this.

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

StigForge and StigReady are independent. They are not affiliated with, endorsed by or certified by the Center for Internet Security, Inc. (CIS), the Defense Information Systems Agency (DISA), the U.S. Department of Defense, NIST, Red Hat or the ComplianceAsCode project. "CIS" and "CIS Benchmarks" are trademarks of the Center for Internet Security, Inc. DISA STIGs are DISA publications. Red Hat and Red Hat Enterprise Linux are trademarks or registered trademarks of Red Hat, Inc. or its subsidiaries in the United States and other countries. Linux is the registered trademark of Linus Torvalds in the U.S. and other countries. All trademarks are the property of their respective owners. This role applies ComplianceAsCode (SSG 0.1.82) remediation from SSG's DISA STIG for Red Hat Enterprise Linux 9 profile. An OpenSCAP score is a measurement, not a certification.

**Login banner.** `dconf_login_banner_contents` and `login_banner_contents` in `defaults/main.yml` default to the DoD Notice and Consent Banner (a U.S. Government information system warning). If the system is not a U.S. Government system, override them with your organization's own text. Overriding the banner text makes the OpenSCAP banner rules fail unless the scan's `login_banner_text` value is tailored to match it or those rules are recorded as exceptions.

## License

Copyright (c) 2026 StigReady.

- **[LICENSE](LICENSE)** (MIT) — StigForge export packaging
- **[NOTICE](NOTICE)** — ComplianceAsCode / BSD-3-Clause task body attribution

## Catalog

- [https://stigready.com/#stigforge](https://stigready.com/#stigforge)

