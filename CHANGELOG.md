# Changelog

All notable changes to this project are documented in this file.

The project follows [Semantic Versioning](https://semver.org/spec/v2.0.0.html).
Versions cover the Arduino firmware and the `atfprog` CLI together; both always
ship with the same version.

## [Unreleased]

- Add experimental ATF1508AS support via external JTAG, including a WinCUPL
  PLCC-84 fixture, GUI fuse regions, CLI and matching Leonardo firmware.
- Expand serial frames for 326-bit words. Update host and firmware together
  to v0.4.0. The framing and command syntax remain protocol version 2.
- Fix the automatic bootloader reset during firmware installation on Windows.
  If the bootloader still does not appear, the application asks for a press of
  the reset button and keeps waiting. Installation errors are clearer.

## [0.3.0] - 2026-10-15

### Added

- ATF150x Programmer, a Qt 6 desktop application for Windows with automatic
  Arduino Leonardo detection, firmware version checking and installation of
  the bundled firmware through AVRDUDE, identify, program, verify and erase
  with progress reporting, and GitHub release notifications.
- A fuse map that draws every physical Flash cell of a JEDEC file, colored by
  function using Project Bureau's fuse database, with per-cell descriptions
  and usage statistics.
- A Windows installer and portable package built and smoke-tested in CI and
  attached to releases.

### Changed

- The erase, program, verify and activation flow moved from the CLI into a
  shared library used by both `atfprog` and the GUI. CLI behavior is
  unchanged apart from a separate "Blank checking" progress line.

## [0.2.0] - 2026-09-25

### Added

- Matched ATF1502AS and ATF1504AS PLCC-44 WinCUPL logic-test sources and
  generated JEDEC files for device-support validation.
- ATF1504AS identification, JEDEC parsing, complete fuse mapping, erase, blank
  check, programming, activation, and verification across all 216 physical
  words.
- Bidirectional physical ATF1504AS cross-validation: this project verified an
  image written by an official ATDH1150USB programmer, and that programmer
  verified an image written by this project.

## [0.1.0] - 2026-09-25

### Added

- Arduino Leonardo firmware for driving an ATF1502AS over JTAG.
- Native C++ command-line flasher for Windows and Linux.
- Direct parsing and validation of ATF1502AS JEDEC files without vendor tools.
- Device identification, erase, blank check, program and readback verification.
- Safe staged programming that verifies the image before enabling CPLD outputs.
- CRC-protected and sequence-checked USB serial protocol with bounded buffers
  and session timeouts.
- Automated parser, TAP, firmware-protocol and serial-integration tests.
- GitHub Actions builds for firmware and downloadable Windows/Linux CLI
  artifacts.
- Doxygen API documentation and Google-style formatting checks.
- Physical validation using an Arduino Leonardo and ATF1502AS, including
  verification after a power cycle.

[Unreleased]: https://github.com/ifilot/atf150x-programmer/compare/v0.3.0...HEAD
[0.3.0]: https://github.com/ifilot/atf150x-programmer/compare/v0.2.0...v0.3.0
[0.2.0]: https://github.com/ifilot/atf150x-programmer/compare/v0.1.0...v0.2.0
[0.1.0]: https://github.com/ifilot/atf150x-programmer/releases/tag/v0.1.0
