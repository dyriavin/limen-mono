# Security policy

Signal Mono ships font files and a build script. Security issues we care about:

- a font file in a release that crashes or exploits a renderer, font parser or sanitizer (for example one that OTS or FreeType rejects or mishandles);
- the build fetching or running something it should not (the Iosevka tag and commit and the JetBrains Mono sha256 are pinned in `tools/toolchain.lock.json`);
- a compromised release asset or Homebrew cask (wrong sha256, unexpected URL).

## Reporting

Please report privately through GitHub: **Security > Report a vulnerability** on this repository
(https://github.com/dyriavin/signal-mono/security/advisories/new). Do not open a public issue.

Include the release version, the font file name, and steps or a file that reproduces it. You can expect a first reply within a week. Fixes go into a new release; the advisory is published once a fixed release is out.

## Supported versions

Only the latest release is supported.
