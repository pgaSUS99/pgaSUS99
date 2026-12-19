<!--
  pgaSUS99 — GitHub profile README
  Ink-wash direction: one blade cut (Berserk) on a paper ground (Vagabond).
  GitHub's README engine renders this: markdown, tables, linked SVG assets only.
  Both banner and emblem come in light/dark variants via <picture>.
-->

<p align="center">
  <a href="https://github.com/pgaSUS99">
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset="assets/banner-dark.svg">
      <source media="(prefers-color-scheme: light)" srcset="assets/banner-light.svg">
      <img src="assets/banner-light.svg" alt="pegaSUS — vulnerability researcher. A single diagonal blade cut over a paper horizon." width="100%">
    </picture>
  </a>
</p>

<h3 align="center">vulnerability researcher</h3>

<p align="center">
  <code>Maybe watching a random anime or learning some infosec shenanigan</code>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/open%20upstream-5%20PRs-b3312f?style=flat-square&labelColor=1a1613" alt="5 open upstream PRs">
</p>

---

## <samp>the way</samp>

> **"Struggle, squirm and fight. That is the only sword with which you can hold death at bay."**
> — Skull Knight, *Berserk*

I look for what the parser forgot: the sibling check that never got written, the same input
accepted by one port and rejected by the others, the arithmetic that wraps where nobody is
looking. Then I write the fix and send it upstream.

> **Invincible Under The Heavens.**
> — the vow of Takezō Shinmen and Matahachi Hon'iden, *Vagabond*

---

## <samp>open upstream</samp>

| project | pull request | what it does |
| --- | --- | --- |
| **nginx** | [#2170](https://github.com/nginx/nginx/pull/2170) · tests [#231](https://github.com/nginx/nginx-tests/pull/231) | QUIC: reject duplicate transport parameters and stream limits above 2^60 |
| **tink-cc** | [#45](https://github.com/tink-crypto/tink-cc/pull/45) | JSON keyset parsing made strict, matching the Go and Java ports |
| **tensorflow** | [#131481](https://github.com/tensorflow/tensorflow/pull/131481) | TFLite: block_shape, paddings and crops validation |
| **protobuf** | [#32312](https://github.com/protocolbuffers/protobuf/pull/32312) | python: float32 range checks on quoted and integer-literal JSON numbers |

---

## <samp>field notes</samp>

| | |
| --- | --- |
| **reading** | Vagabond · Berserk |
| **hunting** | QUIC transport-parameter validation · JSON parser differentials across ports · integer arithmetic in TFLite kernels |
| **toolbox** | `python` · `c` · `c++` · `go` · `javascript` · `java` |

---

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/emblem-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="assets/emblem-light.svg">
    <img src="assets/emblem-light.svg" alt="pegaSUS emblem" width="120" height="120">
  </picture>
</p>

<p align="center">
  <sub>the only way out is through</sub>
</p>
