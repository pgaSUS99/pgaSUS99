<!--
  見つけた。 you read the raw markdown, so you get the flag:
  flag{1nk_p4p3r_4nd_0n3_r3d}

  banners, seal and the CVE ledger are drawn by gen.py from cves.json.
  new CVE: add it to cves.json, run `python gen.py`, commit.
-->

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/banner-dark.svg?v=138a6a50">
    <source media="(prefers-color-scheme: light)" srcset="assets/banner-light.svg?v=ac3dec42">
    <img src="assets/banner-light.svg?v=ac3dec42" width="100%" alt="Dahmani Toumi (pegaSUS)">
  </picture>
</p>

I look for what the parser forgot: the sibling check that never got written, the same input
accepted by one port and rejected by the others, the arithmetic that wraps where nobody is
looking. Then I write the fix and send it upstream.

When I'm not reading someone else's code, I'm probably in a CTF or watching a random anime.

## 壱　Record

<sub><b>戦績</b> · <i>senseki</i> · a tally of battles fought</sub>

<!-- ledger:start -->
<sub>10 CVEs: 2 critical · 5 high · 3 medium. Newest first; every ID opens its record on cve.org.</sub>

| | CVE | target | finding | CVSS |
| :-: | :-- | :-- | :-- | :-- |
| 十 | [CVE-2026-134395](https://www.cve.org/CVERecord?id=CVE-2026-134395)<br><sub>2026-11-21</sub> | **Frappe ERPNext**<br><sub>Accounts · bank transactions</sub> | Missing authorization<br><sub>logged-in, operational role</sub> | <code>5.3&nbsp;━━━━━╌╌╌╌╌</code><br><sub>medium · v4.0</sub> |
| 九 | [CVE-2026-134387](https://www.cve.org/CVERecord?id=CVE-2026-134387)<br><sub>2026-11-21</sub> | **Frappe ERPNext**<br><sub>Accounts · dashboard chart</sub> | Missing authorization<br><sub>any logged-in user</sub> | <code>5.3&nbsp;━━━━━╌╌╌╌╌</code><br><sub>medium · v4.0</sub> |
| 八 | [CVE-2026-124314](https://www.cve.org/CVERecord?id=CVE-2026-124314)&nbsp;†<br><sub>2026-11-07</sub> | **Frappe ERPNext**<br><sub>CRM · get_open_activities</sub> | Missing authorization<br><sub>any logged-in user</sub> | <code>7.1&nbsp;━━━━━━━╌╌╌</code><br><sub>high · v4.0</sub> |
| 七 | [CVE-2026-118513](https://www.cve.org/CVERecord?id=CVE-2026-118513)&nbsp;†<br><sub>2026-11-04</sub> | **Symfony**<br><sub>X509Authenticator</sub> | X.509 auth bypass<br><sub>DN injection · trusted-CA cert</sub> | <code>7.7&nbsp;━━━━━━━━╌╌</code><br><sub>high · v4.0</sub> |
| 六 | [CVE-2026-62035](https://www.cve.org/CVERecord?id=CVE-2026-62035)<br><sub>2026-10-10</sub> | **Upcasted AWS S3**<br><sub>WordPress plugin</sub> | Broken access control<br><sub>subscriber</sub> | <code>6.3&nbsp;━━━━━━╌╌╌╌</code><br><sub>medium · v3.1</sub> |
| 五 | [CVE-2026-27535](https://www.cve.org/CVERecord?id=CVE-2026-27535)<br><sub>2026-08-13</sub> | **Solace Extra**<br><sub>WordPress plugin</sub> | Broken access control<br><sub>subscriber</sub> | <code>7.1&nbsp;━━━━━━━╌╌╌</code><br><sub>high · v3.1</sub> |
| 四 | [CVE-2026-40767](https://www.cve.org/CVERecord?id=CVE-2026-40767)<br><sub>2026-06-15</sub> | **wpForo Forum**<br><sub>WordPress plugin</sub> | Broken access control<br><sub>unauthenticated</sub> | <code>7.5&nbsp;━━━━━━━━╌╌</code><br><sub>high · v3.1</sub> |
| 三 | [CVE-2026-39533](https://www.cve.org/CVERecord?id=CVE-2026-39533)<br><sub>2026-06-15</sub> | **AWP Classifieds**<br><sub>WordPress plugin</sub> | Broken access control<br><sub>unauthenticated</sub> | <code>7.5&nbsp;━━━━━━━━╌╌</code><br><sub>high · v3.1</sub> |
| 二 | [CVE-2026-40797](https://www.cve.org/CVERecord?id=CVE-2026-40797)<br><sub>2026-05-05</sub> | **WebinarIgnition**<br><sub>WordPress plugin</sub> | Blind SQL injection<br><sub>unauthenticated</sub> | <code>9.3&nbsp;━━━━━━━━━╌</code><br><sub><b>critical</b> · v3.1</sub> |
| 一 | [CVE-2025-52913](https://www.cve.org/CVERecord?id=CVE-2025-52913)<br><sub>2025-08-08 · [PoC](https://github.com/pgaSUS99/PoC-CVE-2025-52913)</sub> | **Mitel MiCollab**<br><sub>NuPoint Unified Messaging</sub> | Path traversal<br><sub>unauthenticated</sub> | <code>9.8&nbsp;━━━━━━━━━━</code><br><sub><b>critical</b> · v3.1 · NVD</sub> |

<details>
<summary><sub>affected and fixed versions</sub></summary>

| CVE | affected | fixed in |
| :-- | :-- | :-- |
| CVE-2026-134395 | 13.0.0 – &lt; 15.122.0 · 16.x &lt; 16.50.0 | 15.122.0 · 16.50.0 |
| CVE-2026-134387 | 12.0.0 – &lt; 15.121.4 · 16.x &lt; 16.36.0 | 15.121.4 · 16.36.0 |
| CVE-2026-124314 | &lt; 15.121.4 · 16.x &lt; 16.36.0 | 15.121.4 · 16.36.0 |
| CVE-2026-118513 | &lt; 5.4.56 · 6.x &lt; 6.4.50 · 7.x &lt; 7.4.23 · 8.x &lt; 8.1.11 | 5.4.56 · 6.4.50 · 7.4.23 · 8.1.11 |
| CVE-2026-62035 | ≤ 3.1.0 | none listed |
| CVE-2026-27535 | ≤ 1.6.0 | 1.6.1 |
| CVE-2026-40767 | &lt; 3.0.2 | 3.0.2 |
| CVE-2026-39533 | ≤ 4.4.4 | 4.4.5 |
| CVE-2026-40797 | ≤ 4.08.253 | after 4.08.253 |
| CVE-2025-52913 | ≤ 9.8 SP2 (9.8.2.12) | 9.8 SP3 (9.8.3.1) · 10.0 (10.0.0.26) |

</details>

<sub>† shared credit: the record names other researchers as well. Scores are the CNA's own, in whichever CVSS version it published. CVE-2025-52913's record carries no score, so its 9.8 is NVD's.</sub>
<!-- ledger:end -->

## 弐　Upstream

<sub><b>修繕</b> · <i>shūzen</i> · mending what you found</sub>

| project | pull request | the cut |
| :-- | :-- | :-- |
| **nginx** | [#2170](https://github.com/nginx/nginx/pull/2170) · tests [#231](https://github.com/nginx/nginx-tests/pull/231) | QUIC: reject duplicate transport parameters and stream limits above 2<sup>60</sup> |
| **tink-cc** | [#45](https://github.com/tink-crypto/tink-cc/pull/45) | strict, spec-conformant JSON keyset parsing, matching the Go and Java ports |
| **tensorflow** | [#131481](https://github.com/tensorflow/tensorflow/pull/131481) | TFLite: validate block_shape, paddings and crops arithmetic in SpaceToBatchND and BatchToSpaceND |
| **protobuf** | [#32312](https://github.com/protocolbuffers/protobuf/pull/32312) | python: float32 range checks on quoted and integer-literal JSON numbers |

## 参　Precepts

<sub><b>心得</b> · <i>kokoroe</i> · what you keep in mind</sub>

> 一　Read the code, not the docs.<br>
> 二　No PoC, no bug.<br>
> 三　Impact is proven, never implied.<br>
> 四　Report quietly. Let the patch land first.<br>
> 五　Rest is part of the training.

<sub>After Musashi's <i>Dokkōdō</i> (独行道), the way of walking alone. He wrote twenty-one, a week before he died. I'm at five.</sub>

## 肆　Off the clock

<sub><b>余暇</b> · <i>yoka</i> · the time left over</sub>

<dl>
  <dt>CTFs</dt>
  <dd>Sparring. Same muscles, no disclosure timeline.</dd>
  <dt>Reading</dt>
  <dd>Vagabond and Berserk. Hence the ink, and the one red.</dd>
  <dt>Hunting lately</dt>
  <dd>QUIC transport-parameter validation · JSON parser differentials across ports · integer arithmetic in TFLite kernels</dd>
  <dt>Usually writing</dt>
  <dd>Python · C · C++ · Go · JavaScript · Java</dd>
</dl>

<br>

<p align="center">
  <img src="assets/seal.svg?v=b9fc9d30" width="30" alt="天馬">
</p>
<p align="center">
  <sub>ink, paper, one red · drawn by <a href="gen.py"><code>gen.py</code></a>, seed 1645 · no trackers, no widgets</sub>
</p>
