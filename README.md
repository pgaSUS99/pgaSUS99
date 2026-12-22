<!--
  見つけた。 you read the raw markdown, so you get the flag:
  flag{1nk_p4p3r_4nd_0n3_r3d}

  the drawings and tables come from gen.py and cves.json.
  new CVE: add it to cves.json, run `python gen.py`, commit.
-->

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/banner-dark.dbed6220.svg">
    <source media="(prefers-color-scheme: light)" srcset="assets/banner-light.d4a37def.svg">
    <img src="assets/banner-light.d4a37def.svg" width="100%" alt="pegaSUS · 天馬">
  </picture>
</p>

I look for what the parser forgot:<br>
the sibling check that was never written,<br>
the input one port lets through<br>
and the others turn away,<br>
the number that wraps in the dark<br>
where nobody is looking.

Then I write the fix,<br>
and send it upstream.

When I'm not reading someone else's code, I'm probably in a CTF or watching a random anime.

<h3>
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/record-dark.0d448cf8.svg">
    <source media="(prefers-color-scheme: light)" srcset="assets/record-light.8eb20d9b.svg">
    <img src="assets/record-light.8eb20d9b.svg" width="340" alt="Record">
  </picture>
</h3>

<sub><i>senseki</i> · a tally of battles fought</sub>

<!-- pattern:start -->
Seven of these ten are the same cut: an access check that was missing or didn't hold. Four needed no login at all.
<!-- pattern:end -->

<!-- ledger:start -->
<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/timeline-dark.4eeee6ac.svg">
    <source media="(prefers-color-scheme: light)" srcset="assets/timeline-light.3513d27c.svg">
    <img src="assets/timeline-light.3513d27c.svg" width="100%" alt="Timeline of 10 CVEs, 2025-08 to 2026-11">
  </picture>
</p>

<sub>10 CVEs: 2 critical · 5 high · 3 medium. One drop per CVE, sized by score and numbered as below; red is critical. Highest score first. Each ID opens its cve.org record, the link under it the advisory.</sub>

| | CVE | target | finding | CVSS |
| :-: | :-- | :-- | :-- | :-- |
| 一 | [CVE-2025-52913](https://www.cve.org/CVERecord?id=CVE-2025-52913)<br><sub>2025-08-08 · [MISA](https://www.mitel.com/support/security-advisories/mitel-product-security-advisory-misa-2025-0007 "MISA-2025-0007") · [PoC](https://github.com/pgaSUS99/PoC-CVE-2025-52913)</sub> | **Mitel MiCollab**<br><sub>NuPoint Unified Messaging</sub> | Path traversal<br><sub>unauthenticated</sub> | <code>9.8&nbsp;━━━━━━━━━━</code><br><sub><b>critical</b> · v3.1 · NVD</sub> |
| 二 | [CVE-2026-40797](https://www.cve.org/CVERecord?id=CVE-2026-40797)<br><sub>2026-05-05 · [Patchstack](https://patchstack.com/database/wordpress/plugin/webinar-ignition/vulnerability/wordpress-webinarignition-plugin-4-06-08-sql-injection-vulnerability "Patchstack database")</sub> | **WebinarIgnition**<br><sub>WordPress plugin</sub> | Blind SQL injection<br><sub>unauthenticated</sub> | <code>9.3&nbsp;━━━━━━━━━╌</code><br><sub><b>critical</b> · v3.1</sub> |
| 七 | [CVE-2026-118513](https://www.cve.org/CVERecord?id=CVE-2026-118513)&nbsp;†<br><sub>2026-11-04 · [GHSA](https://github.com/symfony/symfony/security/advisories/GHSA-5w3m-mfwg-9f8r "GHSA-5w3m-mfwg-9f8r")</sub> | **Symfony**<br><sub>X509Authenticator</sub> | X.509 auth bypass<br><sub>DN injection · trusted-CA cert</sub> | <code>7.7&nbsp;━━━━━━━━╌╌</code><br><sub>high · v4.0</sub> |
| 四 | [CVE-2026-40767](https://www.cve.org/CVERecord?id=CVE-2026-40767)<br><sub>2026-06-15 · [Patchstack](https://patchstack.com/database/wordpress/plugin/wpforo/vulnerability/wordpress-wpforo-forum-plugin-3-0-2-broken-access-control-vulnerability "Patchstack database")</sub> | **wpForo Forum**<br><sub>WordPress plugin</sub> | Broken access control<br><sub>unauthenticated</sub> | <code>7.5&nbsp;━━━━━━━━╌╌</code><br><sub>high · v3.1</sub> |
| 三 | [CVE-2026-39533](https://www.cve.org/CVERecord?id=CVE-2026-39533)<br><sub>2026-06-15 · [Patchstack](https://patchstack.com/database/wordpress/plugin/another-wordpress-classifieds-plugin/vulnerability/wordpress-awp-classifieds-plugin-4-4-4-broken-access-control-vulnerability "Patchstack database")</sub> | **AWP Classifieds**<br><sub>WordPress plugin</sub> | Broken access control<br><sub>unauthenticated</sub> | <code>7.5&nbsp;━━━━━━━━╌╌</code><br><sub>high · v3.1</sub> |
| 八 | [CVE-2026-124314](https://www.cve.org/CVERecord?id=CVE-2026-124314)&nbsp;†<br><sub>2026-11-07 · [GHSA](https://github.com/frappe/erpnext/security/advisories/GHSA-w264-5p9f-hfwm "GHSA-w264-5p9f-hfwm")</sub> | **Frappe ERPNext**<br><sub>CRM · get_open_activities</sub> | Missing authorization<br><sub>any logged-in user</sub> | <code>7.1&nbsp;━━━━━━━╌╌╌</code><br><sub>high · v4.0</sub> |
| 五 | [CVE-2026-27535](https://www.cve.org/CVERecord?id=CVE-2026-27535)<br><sub>2026-08-13 · [Patchstack](https://patchstack.com/database/wordpress/plugin/solace-extra/vulnerability/wordpress-solace-extra-plugin-1-6-0-broken-access-control-vulnerability "Patchstack database")</sub> | **Solace Extra**<br><sub>WordPress plugin</sub> | Broken access control<br><sub>subscriber</sub> | <code>7.1&nbsp;━━━━━━━╌╌╌</code><br><sub>high · v3.1</sub> |
| 六 | [CVE-2026-62035](https://www.cve.org/CVERecord?id=CVE-2026-62035)<br><sub>2026-10-10 · [Patchstack](https://patchstack.com/database/wordpress/plugin/upcasted-s3-offload/vulnerability/wordpress-aws-s3-for-wordpress-plugin-upcasted-plugin-3-1-0-broken-access-control-vulnerability "Patchstack database")</sub> | **Upcasted AWS S3**<br><sub>WordPress plugin</sub> | Broken access control<br><sub>subscriber</sub> | <code>6.3&nbsp;━━━━━━╌╌╌╌</code><br><sub>medium · v3.1</sub> |
| 十 | [CVE-2026-134395](https://www.cve.org/CVERecord?id=CVE-2026-134395)<br><sub>2026-11-21 · [GHSA](https://github.com/frappe/erpnext/security/advisories/GHSA-qrv3-vxh2-xx3g "GHSA-qrv3-vxh2-xx3g")</sub> | **Frappe ERPNext**<br><sub>Accounts · bank transactions</sub> | Missing authorization<br><sub>logged-in, operational role</sub> | <code>5.3&nbsp;━━━━━╌╌╌╌╌</code><br><sub>medium · v4.0</sub> |
| 九 | [CVE-2026-134387](https://www.cve.org/CVERecord?id=CVE-2026-134387)<br><sub>2026-11-21 · [GHSA](https://github.com/frappe/erpnext/security/advisories/GHSA-6vch-gx2g-m2cv "GHSA-6vch-gx2g-m2cv")</sub> | **Frappe ERPNext**<br><sub>Accounts · dashboard chart</sub> | Missing authorization<br><sub>any logged-in user</sub> | <code>5.3&nbsp;━━━━━╌╌╌╌╌</code><br><sub>medium · v4.0</sub> |

<details>
<summary><sub>affected and fixed versions</sub></summary>

| CVE | affected | fixed in |
| :-- | :-- | :-- |
| CVE-2025-52913 | ≤ 9.8 SP2 (9.8.2.12) | 9.8 SP3 (9.8.3.1) · 10.0 (10.0.0.26) |
| CVE-2026-40797 | ≤ 4.08.253 | after 4.08.253 |
| CVE-2026-118513 | &lt; 5.4.56 · 6.x &lt; 6.4.50 · 7.x &lt; 7.4.23 · 8.x &lt; 8.1.11 | 5.4.56 · 6.4.50 · 7.4.23 · 8.1.11 |
| CVE-2026-40767 | &lt; 3.0.2 | 3.0.2 |
| CVE-2026-39533 | ≤ 4.4.4 | 4.4.5 |
| CVE-2026-124314 | &lt; 15.121.4 · 16.x &lt; 16.36.0 | 15.121.4 · 16.36.0 |
| CVE-2026-27535 | ≤ 1.6.0 | 1.6.1 |
| CVE-2026-62035 | ≤ 3.1.0 | none listed |
| CVE-2026-134395 | 13.0.0 – &lt; 15.122.0 · 16.x &lt; 16.50.0 | 15.122.0 · 16.50.0 |
| CVE-2026-134387 | 12.0.0 – &lt; 15.121.4 · 16.x &lt; 16.36.0 | 15.121.4 · 16.36.0 |

</details>

<sub>† shared credit: the record names other researchers as well. Scores are the CNA's own, in whichever CVSS version it published. CVE-2025-52913's record carries no score, so its 9.8 is NVD's.</sub>
<!-- ledger:end -->

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/scene-dark.f9980beb.svg">
    <source media="(prefers-color-scheme: light)" srcset="assets/scene-light.46cbc013.svg">
    <img src="assets/scene-light.46cbc013.svg" width="100%" alt="A sword planted on a hill among reeds">
  </picture>
</p>
<p align="center">
  <sub>ink, paper, one red · drawn by <a href="gen.py"><code>gen.py</code></a>, seed 1645 · no trackers, no widgets</sub><br>
  <sub>the wind in the reeds is not random · <code>sha256(flag) = 881116629b319bed2eb8a463b8dc32c92108de2eeea2d4af1b5fdd831c8ce870</code></sub>
</p>
